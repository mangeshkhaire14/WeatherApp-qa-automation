# UI automation framework (Playwright, TypeScript)

Shared code lives here. Ticket-specific specs live under `tests/<TICKET>/` in this folder.

- `playwright.config.ts`: discovers `tests/**/*.spec.ts`, Chrome channel, demo keys.
- `pages/`: page objects shared across tickets. Locators by role, label or `data-testid`.
- `utils/`: helpers shared across tickets (for example, demo-mode checks, request helpers).
- `fixtures/`: Playwright fixtures shared across tickets.
- Import shared code from specs with `@framework/pages/...` (alias defined in `tsconfig.json`).

Install and run from this folder: `npm install`, then `npx playwright test`. Not run by the pipeline yet.
