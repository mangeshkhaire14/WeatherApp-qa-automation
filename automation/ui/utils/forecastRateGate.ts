/**
 * Shared pacing for forecast requests (demo mode, one client address).
 *
 * The SUT allows 10 forecast requests per minute per client (src/weather_app/app.py L111,
 * limiter.limit("10 per minute")). The user decided that runs are paced to stay under that limit.
 * At most FORECAST_LIMIT requests are allowed in any FORECAST_WINDOW_MS window.
 *
 * Timestamps are kept in a file so that pacing holds across runs and with the pytest API run (same client address).
 * The file is shared with automation/api/forecast_rate.py (same path, same format):
 *
 *     {"unit": "ms", "version": 1, "stamps": [<epoch milliseconds>, ...]}
 *
 * Both runners write milliseconds. A file without the unit and version marker, or with another unit, raises
 * PacingStateError (fail closed); it is never read as if it were in milliseconds.
 * Each read-modify-write runs under an exclusive lock file (created with 'wx', removed in finally). The lock is taken
 * with a bounded retry and raises when it cannot be taken in time. A read error or a corrupt state file raises
 * PacingStateError; the window is never reset to empty silently. Waiting is computed from the oldest timestamp still
 * in the window.
 *
 * The slot is taken in the page's route handler just before each forecast request is continued to the server
 * (gatePageForecastRequests), so the window counts the forecast request itself, not the earlier /weather round trip.
 */
import * as fs from 'fs';
import * as os from 'os';
import * as path from 'path';
import type { Page, Route } from '@playwright/test';

export const FORECAST_LIMIT = 10;
export const FORECAST_WINDOW_MS = 60_000;
/** Safety margin so the server-side window has always expired. It covers the gap between taking the slot and the send. */
export const FORECAST_MARGIN_MS = 1_000;
const LOCK_POLL_MS = 25; // bounded retry interval while another process holds the lock
const LOCK_TIMEOUT_MS = 10_000; // the lock is held for one read and one write only

const LOG_PATH = path.join(os.tmpdir(), 'weatherapp-forecast-rate.json');
const LOCK_PATH = path.join(os.tmpdir(), 'weatherapp-forecast-rate.lock');

export class PacingStateError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'PacingStateError';
  }
}

const UNIT = 'ms';
const FORMAT_VERSION = 1;

function readStamps(now: number): number[] {
  let raw: string;
  try {
    raw = fs.readFileSync(LOG_PATH, 'utf-8');
  } catch (err) {
    if ((err as NodeJS.ErrnoException).code === 'ENOENT') {
      return []; // first run: no window yet
    }
    throw new PacingStateError(`cannot read pacing state ${LOG_PATH}: ${(err as Error).message}`);
  }
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch (err) {
    throw new PacingStateError(`pacing state ${LOG_PATH} is corrupt: ${(err as Error).message}`);
  }
  if (Array.isArray(parsed)) {
    throw new PacingStateError(
      `pacing state ${LOG_PATH} has no unit marker (old format); expected a JSON object with "unit": "${UNIT}". ` +
        'If no test run is active, delete this file.',
    );
  }
  if (typeof parsed !== 'object' || parsed === null) {
    throw new PacingStateError(`pacing state ${LOG_PATH} is not a JSON object`);
  }
  const doc = parsed as { unit?: unknown; version?: unknown; stamps?: unknown };
  if (doc.unit !== UNIT) {
    throw new PacingStateError(
      `pacing state ${LOG_PATH} is in unit ${JSON.stringify(doc.unit)}, expected "${UNIT}"; refusing to read it. ` +
        'If no test run is active, delete this file.',
    );
  }
  if (doc.version !== FORMAT_VERSION) {
    throw new PacingStateError(
      `pacing state ${LOG_PATH} has version ${JSON.stringify(doc.version)}, expected ${FORMAT_VERSION}; refusing to read it.`,
    );
  }
  const stamps = doc.stamps;
  if (!Array.isArray(stamps) || !stamps.every((t) => typeof t === 'number' && Number.isFinite(t))) {
    throw new PacingStateError(`pacing state ${LOG_PATH} does not hold a list of timestamps`);
  }
  return (stamps as number[]).filter((t) => t > now - FORECAST_WINDOW_MS).sort((a, b) => a - b);
}

function writeStamps(stamps: number[]): void {
  const tmp = `${LOG_PATH}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify({ unit: UNIT, version: FORMAT_VERSION, stamps }), 'utf-8');
  fs.renameSync(tmp, LOG_PATH);
}

/** Create the lock file exclusively. Bounded retry; throws when the lock cannot be taken in time. */
async function takeLock(): Promise<void> {
  const deadline = Date.now() + LOCK_TIMEOUT_MS;
  for (;;) {
    try {
      fs.closeSync(fs.openSync(LOCK_PATH, 'wx'));
      return;
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code !== 'EEXIST') {
        throw err;
      }
      if (Date.now() >= deadline) {
        throw new PacingStateError(
          `pacing lock ${LOCK_PATH} is held and was not released in ${LOCK_TIMEOUT_MS} ms; ` +
            'if no test run is active, delete this file',
        );
      }
      await new Promise<void>((resolve) => setTimeout(resolve, LOCK_POLL_MS));
    }
  }
}

type Attempt = { granted: number } | { waitMs: number };

/** One locked read-modify-write. Grants a slot, or reports how long to wait for the oldest one to expire. */
async function attemptOnce(): Promise<Attempt> {
  await takeLock();
  try {
    const now = Date.now();
    const stamps = readStamps(now);
    if (stamps.length < FORECAST_LIMIT) {
      stamps.push(now);
      writeStamps(stamps);
      return { granted: now };
    }
    return { waitMs: Math.max(0, stamps[0] + FORECAST_WINDOW_MS + FORECAST_MARGIN_MS - now) };
  } finally {
    fs.unlinkSync(LOCK_PATH);
  }
}

/** Resolves when one more forecast request fits in the window. Returns the time recorded for it. */
export async function acquireForecastSlot(): Promise<number> {
  for (;;) {
    const attempt = await attemptOnce();
    if ('granted' in attempt) {
      return attempt.granted;
    }
    // The lock is released while waiting, so other runs can use the window. The wait is computed, not fixed.
    await new Promise<void>((resolve) => setTimeout(resolve, attempt.waitMs));
  }
}

/**
 * Gate every forecast request the page sends. The slot is taken just before the request is continued to the server.
 * If the pacing state cannot be read, the request is aborted and the error is raised, so nothing is sent.
 */
export async function gatePageForecastRequests(page: Page): Promise<void> {
  await page.route('**/api/forecast/**', async (route: Route) => {
    try {
      await acquireForecastSlot();
    } catch (err) {
      await route.abort('failed');
      throw err;
    }
    await route.continue();
  });
}
