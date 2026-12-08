/**
 * Forecast card checks on the WeatherApp page (demo mode). Covers EPMCDMETST-60427 TC-007, TC-019, TC-020,
 * TC-022 and TC-023.
 *
 * TC-007 is tagged both api and ui. The layer is chosen by its steps: the six-field record check is an API
 * check and the icon check is a page check. Both parts run here, because a case tagged ui must live in a
 * Playwright spec. The API part uses the Playwright request fixture against the same endpoint.
 *
 * Forecast requests made by the page are paced by the route gate in WeatherPage.open(); the API part of TC-007 is
 * paced by an explicit acquireForecastSlot() call because the request fixture does not go through the page.
 */
import { expect, test } from '@playwright/test';
import { WeatherPage } from '@framework/pages/weather.page';
import { acquireForecastSlot } from '@framework/utils/forecastRateGate';
import { ICON_BASE, LONDON_CONDITIONS, LONDON_ICONS } from '@framework/utils/demoData';

const DAY_FIELDS = ['condition', 'date', 'day', 'high', 'icon', 'low'];

test.describe('forecast cards', () => {
  test('EPMCDMETST-60427-TC-007 each day record has six fields and each card shows its icon URL', async ({
    page,
    request,
  }) => {
    // API part: GET /api/forecast/London, six fields per day record.
    await acquireForecastSlot();
    const api = await request.get('/api/forecast/London');
    expect(api.status()).toBe(200);
    const body = await api.json();
    expect(body.forecast).toHaveLength(5);
    for (const day of body.forecast) {
      expect(Object.keys(day).sort()).toEqual(DAY_FIELDS);
      expect(day.date).toMatch(/^\d{4}-\d{2}-\d{2}$/);
      expect(day.day).toMatch(/^[A-Za-z]+$/);
      expect(String(day.icon).trim().length).toBeGreaterThan(0);
    }

    // UI part: each of the five cards shows the icon for that day, in order.
    const weather = new WeatherPage(page);
    await weather.open();
    await weather.search('London');
    await expect(weather.forecastCards).toHaveCount(5);
    for (let i = 0; i < 5; i++) {
      await expect(weather.forecastCards.nth(i).getByRole('img')).toHaveAttribute(
        'src',
        `${ICON_BASE}${LONDON_ICONS[i]}@2x.png`,
      );
    }
  });

  test('EPMCDMETST-60427-TC-019 forecast card icon alt text equals the condition text', async ({ page }) => {
    const weather = new WeatherPage(page);
    await weather.open();
    await weather.search('London');
    await expect(weather.forecastCards).toHaveCount(5);

    const first = weather.forecastCards.nth(0);
    await expect(first.getByText(LONDON_CONDITIONS[0], { exact: true })).toBeVisible();
    await expect(first.getByRole('img')).toHaveAttribute('alt', LONDON_CONDITIONS[0]);
    await expect(first.getByRole('img')).toHaveAttribute('src', `${ICON_BASE}${LONDON_ICONS[0]}@2x.png`);
  });

  test('EPMCDMETST-60427-TC-020 icon alt text matches the condition on all five forecast cards', async ({ page }) => {
    const weather = new WeatherPage(page);
    await weather.open();
    await weather.search('London');
    await expect(weather.forecastCards).toHaveCount(5);

    for (let i = 0; i < 5; i++) {
      const card = weather.forecastCards.nth(i);
      const condition = LONDON_CONDITIONS[i];
      await expect(card.getByText(condition, { exact: true })).toBeVisible();
      await expect(card.getByRole('img')).toHaveAttribute('alt', condition);
    }
  });

  test('EPMCDMETST-60427-TC-022 forecast section shows five day cards below current weather', async ({ page }) => {
    const weather = new WeatherPage(page);
    await weather.open();
    await weather.search('London');
    await expect(weather.weatherHeading(/London/)).toBeVisible();
    await expect(weather.weatherCard).toBeVisible();
    await expect(weather.forecastCards).toHaveCount(5);
    await expect(weather.forecastSection).toBeVisible();

    // Compare the forecast section with the whole current weather card (#weatherResult), once the scroll has settled.
    const [card, section] = await weather.settledBoxes(weather.weatherCard, weather.forecastSection);
    expect(section.y).toBeGreaterThanOrEqual(card.y + card.height);
  });

  test('EPMCDMETST-60427-TC-023 forecast section stays hidden before any city search', async ({ page }) => {
    const weather = new WeatherPage(page);
    await weather.open();
    // The section must exist and carry the 'hidden' class. toBeHidden alone also passes when the section is absent.
    await expect(weather.forecastSection).toHaveCount(1);
    await expect(weather.forecastSection).toHaveClass(/(^|\s)hidden(\s|$)/);
    await expect(weather.forecastSection).toBeHidden();
    await expect(weather.forecastCards).toHaveCount(0);
  });
});
