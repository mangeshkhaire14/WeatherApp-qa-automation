/**
 * Page object for the WeatherApp page (templates/index.html). Locators use role and accessible name where the page
 * provides them. The current weather card has no role or data-testid, so it is located by its element id
 * (#weatherResult, templates/index.html L34). The city input has no label, aria-label or data-testid in the SUT, so it
 * is located by its placeholder text (templates/index.html L20); see decisions_needed DN-T in the Phase 4 manifest.
 */
import { expect, type Locator, type Page } from '@playwright/test';
import { routeExternalHosts } from '../utils/externalHosts';
import { gatePageForecastRequests } from '../utils/forecastRateGate';

export const INVALID_CITY_CHARS_MESSAGE =
  'City name contains invalid characters. Only letters, spaces, hyphens, apostrophes, and dots are allowed.';

type Box = { x: number; y: number; width: number; height: number };

export class WeatherPage {
  readonly page: Page;
  readonly cityInput: Locator;
  readonly searchButton: Locator;
  readonly weatherCard: Locator;
  readonly forecastSection: Locator;
  readonly forecastCards: Locator;

  constructor(page: Page) {
    this.page = page;
    this.cityInput = page.getByPlaceholder('Enter city name (e.g., Mumbai, London, New York)');
    this.searchButton = page.getByRole('button', { name: 'Get Weather' });
    this.weatherCard = page.locator('#weatherResult');
    this.forecastSection = page.locator('#forecastSection');
    this.forecastCards = this.forecastSection.getByRole('article');
  }

  /**
   * Open the page. Before navigation: external icon hosts are routed to a local stub (no live call) and every
   * forecast request is paced through the shared gate. Waits for the search box, not for every external request.
   */
  async open(): Promise<void> {
    await routeExternalHosts(this.page);
    await gatePageForecastRequests(this.page);
    await this.page.goto('/', { waitUntil: 'domcontentloaded' });
    await expect(this.cityInput).toBeVisible();
  }

  async search(city: string): Promise<void> {
    await this.cityInput.fill(city);
    await this.searchButton.click();
  }

  /** Current weather heading (h2 with 'City, Country'). */
  weatherHeading(name: RegExp): Locator {
    return this.page.getByRole('heading', { level: 2, name });
  }

  /** Error box message text. */
  errorText(message: string): Locator {
    return this.page.getByText(message, { exact: true });
  }

  /**
   * Bounding boxes of two locators once they have stopped moving. The page starts a smooth scroll after a search
   * (SUT static/script.js L195), so the boxes are polled until two consecutive reads are equal. No fixed wait.
   */
  async settledBoxes(first: Locator, second: Locator): Promise<[Box, Box]> {
    const read = async (): Promise<[Box, Box] | null> => {
      const a = await first.boundingBox();
      const b = await second.boundingBox();
      return a && b ? [a, b] : null;
    };
    let previous: string | undefined;
    await expect
      .poll(async () => {
        const boxes = await read();
        const key = boxes ? JSON.stringify(boxes) : undefined;
        const stable = key !== undefined && key === previous;
        previous = key;
        return stable;
      })
      .toBe(true);
    const settled = await read();
    if (!settled) {
      throw new Error('settledBoxes: a locator has no bounding box after the layout settled');
    }
    return settled;
  }
}
