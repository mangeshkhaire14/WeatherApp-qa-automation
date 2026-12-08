/**
 * Shared demo data for the WeatherApp UI specs (demo mode, SUT services/_demo_data.py).
 * The icon base is the image host the page uses for card icons (SUT static/script.js L104).
 */
export const ICON_HOST = 'openweathermap.org';
export const ICON_BASE = `https://${ICON_HOST}/img/wn/`;

/** London five-day conditions and icon codes, in day order (TC-001 data, TC-007, TC-019, TC-020, TC-029). */
export const LONDON_CONDITIONS = ['Rainy', 'Cloudy', 'Clear', 'Clear', 'Cloudy'];
export const LONDON_ICONS = ['10d', '02d', '01d', '01d', '02d'];

/** Mumbai five-day conditions and icon codes, in day order (TC-001 data, TC-028, TC-029). */
export const MUMBAI_CONDITIONS = ['Thunderstorm', 'Rain', 'Cloudy', 'Partly Cloudy', 'Clear'];
export const MUMBAI_ICONS = ['11d', '09d', '04d', '02d', '01d'];
