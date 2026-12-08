/**
 * Forecast search checks on the WeatherApp page (demo mode). Covers EPMCDMETST-60427 TC-024 to TC-030.
 *
 * Every forecast request the page sends is paced by the route gate set in WeatherPage.open(), at the moment the
 * request is sent. Request order and status come from the recorded network events (utils/networkLog.ts).
 */
import { expect, test } from '@playwright/test';
import { WeatherPage, INVALID_CITY_CHARS_MESSAGE } from '@framework/pages/weather.page';
import {
  ICON_BASE,
  LONDON_CONDITIONS,
  MUMBAI_CONDITIONS,
  MUMBAI_ICONS,
} from '@framework/utils/demoData';
import {
  forecastRequests,
  isUpstreamApiHost,
  recordNetwork,
  weatherOkIndex,
} from '@framework/utils/networkLog';

test.describe('forecast search', () => {
  test('EPMCDMETST-60427-TC-024 invalid city search hides the forecast and shows the validation message', async ({
    page,
  }) => {
    const weather = new WeatherPage(page);
    await weather.open();
    await weather.search('London%');

    await expect(weather.weatherHeading(/London%/)).toBeVisible();
    await expect(weather.errorText(INVALID_CITY_CHARS_MESSAGE)).toBeVisible();
    await expect(weather.forecastSection).toBeHidden();
    await expect(weather.forecastCards).toHaveCount(0);
  });

  test('EPMCDMETST-60427-TC-025 successful London search requests the forecast for London once', async ({ page }) => {
    const events = recordNetwork(page);
    const weather = new WeatherPage(page);
    await weather.open();
    await weather.search('London');
    await expect(weather.forecastCards).toHaveCount(5);

    const requests = forecastRequests(events);
    expect(requests.map((e) => e.url.pathname)).toEqual(['/api/forecast/London']);
    // The forecast request is sent after the current-weather search succeeded.
    const eventIndex = events.indexOf(requests[0]);
    const weatherIndex = weatherOkIndex(events);
    expect(weatherIndex).not.toBe(-1);
    expect(weatherIndex).toBeLessThan(eventIndex);
  });

  test('EPMCDMETST-60427-TC-026 searching for a city makes no request to the OpenWeatherMap API host', async ({
    page,
  }) => {
    const events = recordNetwork(page);
    const weather = new WeatherPage(page);
    await weather.open();
    await weather.search('London');
    await expect(weather.forecastCards).toHaveCount(5);

    // The icon host itself is excluded by isUpstreamApiHost; any other openweathermap.org host is a live call.
    // Such requests are aborted by the route in WeatherPage.open(), and they are still recorded here.
    const upstream = events.filter((e) => e.kind === 'request' && isUpstreamApiHost(e.url));
    expect(upstream.map((e) => e.url.hostname)).toEqual([]);
  });

  test('EPMCDMETST-60427-TC-027 invalid city search sends one forecast request that returns 400', async ({ page }) => {
    const events = recordNetwork(page);
    const weather = new WeatherPage(page);
    await weather.open();
    await weather.search('London%');
    await expect(weather.errorText(INVALID_CITY_CHARS_MESSAGE)).toBeVisible();

    const requests = forecastRequests(events);
    expect(requests.map((e) => e.url.pathname)).toEqual(['/api/forecast/London%25']);
    const responses = events.filter((e) => e.kind === 'response' && e.url.pathname.startsWith('/api/forecast/'));
    expect(responses.map((e) => e.status)).toEqual([400]);
    // The forecast request follows a successful (200) current-weather response. A missing 200 fails the test.
    const weatherIndex = weatherOkIndex(events);
    expect(weatherIndex).not.toBe(-1);
    expect(weatherIndex).toBeLessThan(events.indexOf(requests[0]));
  });

  test('EPMCDMETST-60427-TC-028 changing the city replaces the forecast with the new city cards', async ({ page }) => {
    const events = recordNetwork(page);
    const weather = new WeatherPage(page);
    await weather.open();
    await weather.search('London');
    await expect(weather.forecastCards).toHaveCount(5);

    await weather.search('Mumbai');
    // Wait for Mumbai's first card: London's first card is also a Thursday, so the Mumbai icon is the anchor.
    const first = weather.forecastCards.nth(0);
    await expect(first.getByRole('img')).toHaveAttribute('alt', MUMBAI_CONDITIONS[0]);
    await expect(first.getByRole('img')).toHaveAttribute('src', `${ICON_BASE}${MUMBAI_ICONS[0]}@2x.png`);
    await expect(weather.forecastCards).toHaveCount(5);
    await expect(first.getByRole('heading', { level: 3, name: 'Thursday' })).toBeVisible();
    // The card date shows month and day only (SUT static/script.js L133-139), for 2026-08-06.
    await expect(first.getByText('Aug 6', { exact: true })).toBeVisible();
    // Temperature element: high, degree sign, then low in Celsius (SUT static/script.js L107).
    await expect(first.getByText('30° / 26°C', { exact: true })).toBeVisible();
    await expect(weather.forecastSection.getByText('Rainy', { exact: true })).toHaveCount(0);

    const paths = forecastRequests(events).map((e) => e.url.pathname);
    expect(paths).toEqual(['/api/forecast/London', '/api/forecast/Mumbai']);
  });

  test('EPMCDMETST-60427-TC-029 previous city forecast cards are removed after a city change', async ({ page }) => {
    const weather = new WeatherPage(page);
    await weather.open();
    await weather.search('London');
    await expect(weather.forecastCards.nth(0).getByRole('img')).toHaveAttribute('alt', LONDON_CONDITIONS[0]);
    await expect(weather.forecastCards).toHaveCount(5);

    await weather.search('Mumbai');
    // Wait for Mumbai's first card, then check that exactly five Mumbai cards are shown and no London card is left.
    await expect(weather.forecastCards.nth(0).getByRole('img')).toHaveAttribute('alt', MUMBAI_CONDITIONS[0]);
    await expect(weather.forecastCards).toHaveCount(5);
    for (let i = 0; i < 5; i++) {
      await expect(weather.forecastCards.nth(i).getByRole('img')).toHaveAttribute('alt', MUMBAI_CONDITIONS[i]);
      await expect(weather.forecastCards.nth(i).getByRole('img')).toHaveAttribute(
        'src',
        `${ICON_BASE}${MUMBAI_ICONS[i]}@2x.png`,
      );
    }
    await expect(weather.forecastSection.getByRole('img', { name: 'Rainy', exact: true })).toHaveCount(0);
  });

  test('EPMCDMETST-60427-TC-030 switching to an invalid city does not show a different city forecast', async ({
    page,
  }) => {
    const weather = new WeatherPage(page);
    await weather.open();
    await weather.search('London');
    await expect(weather.forecastCards).toHaveCount(5);

    await weather.search('London%');
    await expect(weather.errorText(INVALID_CITY_CHARS_MESSAGE)).toBeVisible();
    await expect(weather.forecastSection).toBeHidden();
    await expect(weather.forecastCards).toHaveCount(0);
  });
});
