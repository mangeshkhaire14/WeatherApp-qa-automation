/**
 * Records page requests and responses in order, so specs can check what the page sent and in which sequence.
 */
import type { Page, Request, Response } from '@playwright/test';

export type NetEvent = {
  kind: 'request' | 'response';
  method: string;
  url: URL;
  status?: number;
};

/** Start recording. Call before page.goto so that every request of the run is captured. */
export function recordNetwork(page: Page): NetEvent[] {
  const events: NetEvent[] = [];
  page.on('request', (req: Request) => {
    events.push({ kind: 'request', method: req.method(), url: new URL(req.url()) });
  });
  page.on('response', (res: Response) => {
    events.push({
      kind: 'response',
      method: res.request().method(),
      url: new URL(res.url()),
      status: res.status(),
    });
  });
  return events;
}

/** Requests from the page to the forecast endpoint (path under /api/forecast/). */
export function forecastRequests(events: NetEvent[]): NetEvent[] {
  return events.filter((e) => e.kind === 'request' && e.url.pathname.startsWith('/api/forecast/'));
}

/** Index of the first successful (200) current-weather response, or -1. */
export function weatherOkIndex(events: NetEvent[]): number {
  return events.findIndex((e) => e.kind === 'response' && e.url.pathname === '/weather' && e.status === 200);
}

/**
 * True for any subdomain of openweathermap.org. The bare host (the forecast icon host, script.js L104) is not
 * included. This covers the upstream API host named in SUT forecast_service.py L20. The check only observes
 * requests; it makes no call of its own.
 */
export function isUpstreamApiHost(url: URL): boolean {
  return url.hostname.endsWith('.openweathermap.org');
}
