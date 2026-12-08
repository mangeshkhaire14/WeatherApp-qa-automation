"""Shared latency assertion for the forecast latency cases (TC-034 to TC-036). Demo mode only.

All three cases use the same target (2 seconds, AC10) and the same helper, so unskipping a test only needs the
measurement method decided here. The method is open (decision DN-A in the Phase 4 manifest). No server-side timing
source is invented: measure_elapsed fails closed until a method is chosen.
"""

from __future__ import annotations

from collections.abc import Callable

import requests

LATENCY_TARGET_S = 2.0
# DN-A: set to the decided method name and implement it in measure_elapsed. None means undecided.
MEASUREMENT_METHOD: str | None = None


def measure_elapsed(send: Callable[[], requests.Response]) -> tuple[requests.Response, float]:
    """Run send() once and return (response, elapsed seconds) using the decided measurement method."""
    if MEASUREMENT_METHOD is None:
        raise NotImplementedError(
            "Latency measurement method is undecided (DN-A). The latency tests must stay skipped until it is chosen."
        )
    raise NotImplementedError(f"Unknown latency measurement method: {MEASUREMENT_METHOD!r}")


def assert_within_target(send: Callable[[], requests.Response], expected_status: int | None) -> None:
    """Check the response status (when the case gives one) and that the elapsed time is within the target."""
    response, elapsed = measure_elapsed(send)
    if expected_status is not None:
        assert response.status_code == expected_status, f"expected HTTP {expected_status}, got {response.status_code}"
    assert elapsed <= LATENCY_TARGET_S, f"elapsed {elapsed:.3f} s is above the {LATENCY_TARGET_S} s target"
