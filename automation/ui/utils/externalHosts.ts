/**
 * Keeps the browser off the live OpenWeatherMap hosts (demo mode, no live call).
 *
 * - The icon host (bare openweathermap.org, SUT static/script.js L104) is answered by a local stub: a 1x1 PNG.
 * - Any other openweathermap.org host is aborted. The abort still emits a request event, so the TC-026 observation
 *   check (utils/networkLog.ts) records it and fails the test. Nothing is sent to the live host.
 *
 * Call before page.goto so that every request of the run is routed.
 */
import type { Page, Route } from '@playwright/test';
import { ICON_HOST } from './demoData';

// A 1x1 transparent PNG, used as the local stub for every icon request.
const STUB_PNG = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=',
  'base64',
);

function isOpenWeatherHost(hostname: string): boolean {
  return hostname === ICON_HOST || hostname.endsWith(`.${ICON_HOST}`);
}

export async function routeExternalHosts(page: Page): Promise<void> {
  await page.route(
    (url) => isOpenWeatherHost(url.hostname),
    async (route: Route) => {
      const url = new URL(route.request().url());
      if (url.hostname === ICON_HOST && url.pathname.startsWith('/img/')) {
        await route.fulfill({ status: 200, contentType: 'image/png', body: STUB_PNG });
        return;
      }
      await route.abort('blockedbyclient');
    },
  );
}
