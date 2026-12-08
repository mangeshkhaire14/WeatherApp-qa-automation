"""Shared pacing for forecast requests: at most LIMIT requests in any WINDOW_MS window.

The SUT allows 10 forecast requests per minute per client (src/weather_app/app.py L111,
limiter.limit("10 per minute")). The user decided that runs are paced to stay under that limit.

Timestamps are kept in a file so that pacing holds across processes and across runs, because pytest and the
Playwright run share the same client address. The file is shared with the TypeScript gate
(automation/ui/utils/forecastRateGate.ts), which uses the same path and the same format:

    {"unit": "ms", "version": 1, "stamps": [<epoch milliseconds>, ...]}

Both runners write milliseconds (Python: time.time() * 1000, TypeScript: Date.now()). A file without the unit and
version marker, or with another unit, is rejected with PacingStateError (fail closed); it is never read as if it were
in milliseconds.

Each read-modify-write runs under an exclusive lock file (created with O_EXCL, removed in finally). The lock is taken
with a bounded retry; if it cannot be taken in LOCK_TIMEOUT_S the call raises. A read error or a corrupt state file
also raises: the window is never reset to empty silently. Waiting is computed from the oldest timestamp still in the
window; there are no fixed waits.
"""

from __future__ import annotations

import json
import math
import os
import tempfile
import threading
import time
from pathlib import Path

UNIT = "ms"
FORMAT_VERSION = 1
LIMIT = 10
WINDOW_MS = 60_000.0
MARGIN_MS = 1_000.0  # safety margin so the server-side window has always expired (clock and latency jitter)
LOCK_POLL_S = 0.025  # bounded retry interval while another process holds the lock
LOCK_TIMEOUT_S = 10.0  # the lock is held only for one read and one write; longer means a stale lock
STATE_DIR = Path(tempfile.gettempdir())
LOG_PATH = STATE_DIR / "weatherapp-forecast-rate.json"
LOCK_PATH = STATE_DIR / "weatherapp-forecast-rate.lock"

_computed_wait = threading.Event()  # never set; used only as a timed wait on a computed deadline or bounded retry


class PacingStateError(RuntimeError):
    """The shared pacing state cannot be read, is corrupt, has the wrong unit, or the lock cannot be taken.

    Never reset silently.
    """


def _now_ms() -> float:
    return time.time() * 1000.0


def _read_stamps(now_ms: float) -> list[float]:
    try:
        raw = LOG_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []  # first run: no window yet
    except OSError as exc:
        raise PacingStateError(f"cannot read pacing state {LOG_PATH}: {exc}") from exc
    try:
        doc = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise PacingStateError(f"pacing state {LOG_PATH} is corrupt: {exc}") from exc
    if isinstance(doc, list):
        raise PacingStateError(
            f"pacing state {LOG_PATH} has no unit marker (old format); expected a JSON object with "
            f'"unit": "{UNIT}". If no test run is active, delete this file.'
        )
    if not isinstance(doc, dict):
        raise PacingStateError(f"pacing state {LOG_PATH} is not a JSON object")
    unit = doc.get("unit")
    if unit != UNIT:
        raise PacingStateError(
            f"pacing state {LOG_PATH} is in unit {unit!r}, expected {UNIT!r}; refusing to read it. "
            "If no test run is active, delete this file."
        )
    if doc.get("version") != FORMAT_VERSION:
        raise PacingStateError(
            f"pacing state {LOG_PATH} has version {doc.get('version')!r}, expected {FORMAT_VERSION}; refusing to read it."
        )
    stamps = doc.get("stamps")
    if not isinstance(stamps, list) or not all(
        isinstance(t, (int, float)) and not isinstance(t, bool) and math.isfinite(t) for t in stamps
    ):
        raise PacingStateError(f"pacing state {LOG_PATH} does not hold a list of timestamps")
    return sorted(float(t) for t in stamps if t > now_ms - WINDOW_MS)


def _write_stamps(stamps: list[float]) -> None:
    doc = {"unit": UNIT, "version": FORMAT_VERSION, "stamps": stamps}
    tmp = STATE_DIR / (LOG_PATH.name + ".tmp")
    tmp.write_text(json.dumps(doc), encoding="utf-8")
    os.replace(tmp, LOG_PATH)


def _take_lock() -> None:
    """Create the lock file exclusively. Bounded retry; raises when the lock cannot be taken in time."""
    deadline = time.monotonic() + LOCK_TIMEOUT_S
    while True:
        try:
            fd = os.open(LOCK_PATH, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise PacingStateError(
                    f"pacing lock {LOCK_PATH} is held and was not released in {LOCK_TIMEOUT_S} s; "
                    "if no test run is active, delete this file"
                ) from None
            _computed_wait.wait(LOCK_POLL_S)
            continue
        os.close(fd)
        return


def _release_lock() -> None:
    os.remove(LOCK_PATH)


def _try_once() -> tuple[float, float | None]:
    """One locked read-modify-write.

    Returns (granted_ms, None) when a slot is taken, or (0.0, wait_ms) when the window is full.
    """
    _take_lock()
    try:
        now = _now_ms()
        stamps = _read_stamps(now)
        if len(stamps) < LIMIT:
            stamps.append(now)
            _write_stamps(stamps)
            return now, None
        # The window is full: wait until the oldest request leaves it, plus the safety margin.
        return 0.0, max(0.0, stamps[0] + WINDOW_MS + MARGIN_MS - now)
    finally:
        _release_lock()


def acquire() -> float:
    """Block until one more forecast request fits in the window, record its time (epoch ms) and return it."""
    while True:
        granted, wait_ms = _try_once()
        if wait_ms is None:
            return granted
        # The lock is released while waiting, so other processes can use the window.
        _computed_wait.wait(wait_ms / 1000.0)
