# FolioCraft automated test pack

Re-run these after every fix (regression) and against staging before release. Never point them at production.

| Script | What it covers | Cases |
|---|---|---|
| `test_foliocraft_api.py` | Auth, sessions, brute force, IDOR (two users), CSRF, XSS, URL schemes, uploads, validation, concurrency, export | 70 |
| `test_ui.py` | Login/register flows, 13 pages × 3 viewports, console errors, overflow, axe-core WCAG 2.1 AA, focus, offline save | 57 |
| `perf_smoke.py` | 20-user load on key pages/APIs, login cost | 6 scenarios |

The project's own `tests/e2e.sh` (85 checks) remains the base regression suite.

## Setup

```bash
pip install requests playwright
python -m playwright install chromium firefox webkit
npm i axe-core            # for test_ui.py
npm run build && npm start   # app on http://localhost:3000 with a test database + seeded demo account
```

## Run

```bash
python automation/test_foliocraft_api.py --base http://localhost:3000 --out results --evidence evidence --fixtures tests/fixtures
python automation/test_ui.py --base http://localhost:3000 --axe node_modules/axe-core/axe.min.js --out results --evidence evidence
python automation/perf_smoke.py --base http://localhost:3000 --out performance
```

Each script prints PASS/FAIL per case and writes JSON results plus per-case evidence files.

Notes
- The API suite creates throw-away `qa-xxxxxx@example.test` accounts.
- `test_ui.py` signs in with the seeded demo account (`demo@foliocraft.app`).
- To test other browsers, change `p.chromium` to `p.firefox` or `p.webkit` in `test_ui.py`.
- TC-VIEW-001 needs a database query to confirm the result (see `evidence/db_integrity_checks.json`). Without that query it reports NOT TESTED.
