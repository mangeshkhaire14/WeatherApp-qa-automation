# EPMCDMETST-60427: Add 5-Day Weather Forecast with Daily Min/Max and Conditions

- Source: jira-mcp
- Issue type: Story
- Priority: High
- Status: Open
- Labels: AI-Generated, AI/Run, Backend, Frontend, WeatherApp
- Browse: https://jiraeu.epam.com/browse/EPMCDMETST-60427

## Summary
As a user, I want to see a 5-day weather forecast so that I can plan activities and travel ahead of time.

## General description
The Weather App must expand beyond current weather to provide users with a 5-day weather forecast. The forecast should display daily min/max temperatures, weather conditions, and icons. This feature requires integration with OpenWeatherMap's forecast API endpoint and should support both live and demo modes. The forecast should respect the user's units preference and be cached similarly to current weather data.

## Preconditions
- User has successfully fetched current weather for a city
- Application has access to OpenWeatherMap Forecast API (or equivalent endpoint)
- User is viewing current weather results on the page

## Scenarios of use

**Scenario 1: Fetch and Display Forecast (Live Mode)**
Given the user has searched for "London" and current weather is displayed
When the forecast section loads
Then the application should call OpenWeatherMap 5-day forecast API
And display 5 days of forecast data
And each day should show: date, min/max temperature, weather condition, icon

**Scenario 2: Forecast in Demo Mode**
Given the application is running in demo mode (no API key)
When the user searches for "Mumbai", "London", or "New York"
Then demo forecast data should be displayed for that city
When the user searches for other cities
Then a generic demo forecast should be shown

**Scenario 3: Forecast with Units Preference**
Given the user has selected Fahrenheit units
When forecast data is loaded for "Tokyo"
Then min/max temperatures should display in °F
And the forecast API call should include imperial units parameter

**Scenario 4: Forecast Error Handling**
Given the OpenWeatherMap forecast API is unavailable or returns an error
When the forecast section attempts to load
Then an error message should display: "Forecast currently unavailable"
And current weather should still be visible and functional

**Scenario 5: Forecast Caching**
Given the user has fetched forecast for "Paris" within the last 5 minutes
When the user searches for "Paris" again
Then the forecast should be served from cache
And the API should not be called again

**Scenario 6: Forecast Updates on City Change**
Given forecast is displayed for "Berlin"
When the user searches for "Rome"
Then the forecast section should update to show Rome's 5-day forecast

## Affected Areas
- src/weather_app/app.py (new /forecast endpoint, forecast API integration, caching)
- src/weather_app/templates/index.html (forecast UI section with 5-day card layout)
- src/weather_app/static/script.js (forecast fetch logic, display rendering)
- DEMO*DATA constants (add DEMO*FORECAST_DATA for demo mode)
- tests/test_comprehensive.py (forecast endpoint tests, parsing tests, error handling)
- src/weather_app/static/styles.css (forecast card styling)

## Acceptance Criteria
- AC1: New endpoint created: POST /forecast or integrated into /weather response
- AC2: Forecast returns daily data for 5 days including: date, min temp, max temp, condition description, weather icon URL
- AC3: UI displays forecast section below current weather with 5 distinct day cards
- AC4: Forecast respects units preference (metric/imperial)
- AC5: Demo mode provides demo forecast data when API key is absent
- AC6: Forecast caching uses same TTL as current weather (5 minutes) with cache key including city and units
- AC7: Error handling displays user-friendly message on API failure without breaking current weather display
- AC8: Backend tests cover forecast API parsing, error scenarios, and cache behavior
- AC9: Forecast icons are displayed correctly for each day
- AC10 (Non-functional): Forecast loads within 2 seconds in live mode
