---
name: automation-generate
description: Phase 4 procedure (template stlc-automation-generate). API cases become pytest files under automation/api/tests/<TICKET>/; UI cases become Playwright TypeScript specs under automation/ui/tests/<TICKET>/. Writes a manifest with hashes. Used by ph04-automation-author.
---

# Automation generate (Phase 4)

## Stacks

- API tests (tag `api`): pytest with `requests`, against `GET /api/forecast/<city>` in demo mode. Files: `automation/api/tests/<TICKET>/test_<feature>.py`.
- UI tests (tag `ui`): Playwright with TypeScript (`@playwright/test`), Chrome channel, demo mode. Ticket specs under `automation/ui/tests/<TICKET>/`; shared framework under `automation/ui/`.

## Layout

API:
- `automation/api/conftest.py` (shared, outside tickets): demo-mode environment (`WEATHER_API_KEY` and `OPENWEATHER_API_KEY` set to `DEMO_MODE`), base URL fixture.
- `automation/api/tests/<TICKET>/test_<feature>.py`: one function per case, with the case ID in a comment, for example `def test_tc_001_valid_city():  # <TICKET>-TC-001`.

UI framework (shared, outside tickets, under `automation/ui/`):
- `automation/ui/package.json`: `@playwright/test`, `@types/node`, `typescript`. `"private": true`. Never edit per ticket.
- `automation/ui/playwright.config.ts`: `testDir` and `testMatch` discover ticket specs; Chrome channel; demo keys; `trace: 'on-first-retry'`.
- `automation/ui/pages/<name>.page.ts`: shared page objects. Locators by role, label or `data-testid`.
- `automation/ui/fixtures/`: shared Playwright fixtures.
- `automation/ui/utils/`: shared helpers.
- Add a shared file only when no existing one covers the need. Record it in the manifest with `case_ids: []`.

UI tests (ticket only, `automation/ui/tests/<TICKET>/`):
- `<feature>.spec.ts`: one file per feature, with `test.describe('<feature>', ...)` and one `test(...)` per case. Title starts with the case ID, for example `test('<TICKET>-TC-004 invalid city shows error', ...)`.
- Import shared code with `@framework/pages/...`, `@framework/fixtures/...` or `@framework/utils/...` (alias in `automation/ui/tsconfig.json`).
- Only spec files go here. No `pages/`, `utils/`, `fixtures/`, `package.json` or config files inside the ticket folder.

## Per case

1. Map `steps[].action` and `data` to requests or UI actions, in order.
2. Map `expected` to explicit assertions (status code, JSON fields, visible text, element state).
3. Use `expect(locator)` auto-waiting for UI. No `waitForTimeout`, no `time.sleep`.
4. Skip `not_tested_demo_mode` and `blocked_decision` cases entirely.
5. Reuse existing fixtures and helpers in `tests/` before writing new ones.

## Manifest

Write `ph4_automation_manifest.json` with `ticket`, `generated_at`, `framework` (for example `pytest; playwright-ts`), `files` (path, sha256, case_ids) and `decisions_needed`. Build each entry with `qa_pipeline.automation.file_entry` so the hash matches the bytes. Paths are relative to the repo root.

## Check

`py -m scripts.check_automation --cases <ph2_test_cases.json> --manifest <manifest> --repo-root .` must print `valid: true` before you return.
