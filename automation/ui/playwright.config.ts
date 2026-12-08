import { defineConfig, devices } from '@playwright/test';

// Demo mode only: no live OpenWeatherMap calls. Both keys are forced to the documented demo value, as in
// automation/api/conftest.py. An existing value from the environment is replaced, never kept.
process.env.WEATHER_API_KEY = 'DEMO_MODE';
process.env.OPENWEATHER_API_KEY = 'DEMO_MODE';

export default defineConfig({
  // Ticket specs live under tests/<TICKET>/ in this folder. Shared code (pages, fixtures, utils) sits beside them.
  testDir: '.',
  testMatch: 'tests/**/*.spec.ts',
  fullyParallel: true,
  // One worker: forecast pacing (utils/forecastRateGate.ts) keeps one shared window per client address.
  workers: 1,
  // A paced test can wait up to one forecast window per forecast request it sends.
  timeout: 180_000,
  // A forecast request is paced inside the page (route gate), so a rendered forecast can take up to one window
  // plus the margin to appear. The default 5 s would fail those assertions while the page is still waiting.
  expect: { timeout: 75_000 },
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: [['list'], ['html', { open: 'never' }], ['json', { outputFile: 'test-results/results.json' }]],
  use: {
    baseURL: process.env.WEATHERAPP_BASE_URL ?? 'http://127.0.0.1:5000',
    // The page formats card dates with toLocaleDateString (SUT static/script.js L133-139). Pinning the locale keeps
    // the expected 'Aug 6' text deterministic.
    locale: 'en-US',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    {
      name: 'chrome',
      use: { ...devices['Desktop Chrome'], channel: 'chrome' },
    },
  ],
});
