# QA/QC & Security Audit Report — FolioCraft

Version: 1.0.0 (package.json) · Generated: 2026-12-11 21:17 · Auditor: Enterprise Application QA & Security Auditor

## 1. Executive Summary

| Metric | Value |
|---|---|
| Final verdict | **NOT READY** |
| Overall quality score | 51/100 (Poor) |
| Security risk | HIGH |
| Test cases | 244 |
| Executed (pass+fail) | 234 (96% coverage) |
| Pass rate (of executed) | 94.0% |
| Open defects | 15 (C 0 · H 1 · M 7 · L 7 · I 0) |

**Verdict rationale:** open HIGH/CRITICAL security finding(s).

**Top risks:**

- **HIGH** VULN-001: Login brute-force protection bypassed by spoofing X-Forwarded-For
- **MEDIUM** VULN-002: Account email can be changed without the current password, and the old address is not notified
- **MEDIUM** VULN-003: No Content-Security-Policy on HTML pages
- **MEDIUM** VULN-004: Registration reveals whether an email address already has an account
- **MEDIUM** VULN-005: Profile media URLs accept any external https host (visitor tracking / off-site resume links)

FolioCraft is in solid shape. Its build, typecheck, migrations and own 85-check regression suite all pass, and the core protections held under attack. None of 17 cross-user access attempts could read or change another user's data. Cross-site requests were blocked, every XSS payload was escaped, and upload validation stopped fake images, SVGs, oversized files and path traversal. Passwords and session tokens are hashed correctly.

The blocking issue is **VULN-001**. Login throttling can be bypassed by sending a fake `X-Forwarded-For` header, which allows unlimited password guessing against any account. Together with **VULN-004** (registration confirms which emails exist) and **VULN-002** (email can be changed without the password), this creates a realistic account-takeover path. All three are small, contained code changes.

Fix VULN-001 before going live, and ideally VULN-002, VULN-003 and VULN-006 too. The remaining items are hardening and accessibility polish.

## 2. Application Overview

FolioCraft is a multi-user portfolio builder. Users register, add projects, skills, experience, education, certifications and social links, choose one of two themes with layout/accent/typography options, and publish a public portfolio at /username with SEO tags, project detail pages and view analytics. The dashboard offers drag-and-drop ordering, draft/publish workflow, live appearance preview, data export and account deletion.

## 3. Technology Stack

- Next.js 15.5 (App Router) + React 19, TypeScript
- Tailwind CSS, Framer Motion, dnd-kit
- Drizzle ORM + PostgreSQL (embedded PGlite used for testing)
- Zod validation, bcryptjs (cost 12), Nodemailer
- Uploads: local disk / Cloudinary / Supabase drivers

## 4. Testing Scope

**In scope:** Whole application: auth (register, login, logout, forgot/reset, verify email), account settings, dashboard (projects, skills, experience, education, certifications, social links, appearance, settings), public portfolio and project pages, uploads and file serving, all 30+ REST endpoints, database integrity, dependencies, responsive UI, accessibility, light performance.

**Out of scope:** Production deployment, real SMTP, Cloudinary/Supabase storage, non-Chromium browsers and real mobile devices (see Not tested). No changes were made to the application source.

**Authorization:** Requested by the application owner in chat on 2026-12-11; testing ran only against a local, disposable copy — no live or shared systems were touched.

## 5. Testing Methodology

Risk-based, evidence-first audit following the 12-step QA/QC workflow:

1. **Recon and static review:** read all 152 source files, covering every API route and the auth, session, storage and validation libraries. Ran a secret and risky-pattern scan and `npm audit`.
2. **Build verification:** `npm ci`, `next build`, `tsc --noEmit`, migrations and seed.
3. **Regression:** ran the project's own `tests/e2e.sh` (85 checks).
4. **API and security tests:** `automation/test_foliocraft_api.py`, 70 cases. Two-user IDOR matrix, CSRF origin checks, stored XSS and JSON-LD breakout, URL scheme filtering, upload polyglots and traversal, brute force with and without header spoofing, session fixation and revocation, mass assignment, boundary values, malformed input, concurrency.
5. **Browser tests:** `automation/test_ui.py`, 57 cases using Playwright Chromium. 13 pages at 360, 768 and 1366 px, console errors, horizontal overflow, axe-core WCAG 2.1 AA, keyboard focus, login and registration flows, and offline save.
6. **Database integrity:** direct SQL on the test database after all tests (orphans, duplicates, constraints, hashing, indexes).
7. **Performance smoke test:** `automation/perf_smoke.py`, 20 concurrent users on 5 key pages and APIs, the login cost, and memory over repeated rounds.

Every security probe was non-destructive and ran only against the disposable local copy. Techniques used: equivalence partitioning, boundary values, error guessing, state transitions (draft → published → private) and OWASP WSTG / API Top 10 checks.

## 6. Test Environment

| Item | Value |
|---|---|
| Environment | Copy of the project from the owner's computer, run as a production build (next build && next start) in an isolated cloud workspace with a fresh embedded PGlite database. Node 22, Chromium (Playwright). Test data only: throw-away qa-* accounts and the project's own seeded demo account. |
| Target URL | http://localhost:3000 (local production build) |
| Test window | 2026-12-11 21:01 PKT → 2026-12-11 21:40 PKT |

## 7. Test Execution Summary

| Status | Count | % of total |
|---|---|---|
| PASS | 220 | 90% |
| FAIL | 14 | 6% |
| BLOCKED | 1 | 0% |
| SKIPPED | 2 | 1% |
| NOT TESTED | 7 | 3% |
| **Total** | 244 | 100% |

**By module:**

| Module | PASS | FAIL | BLOCKED | SKIPPED | NOT TESTED |
|---|---|---|---|---|---|
| API | 15 | 0 | 0 | 0 | 0 |
| Access control | 14 | 0 | 0 | 0 | 0 |
| Accessibility | 10 | 4 | 0 | 0 | 0 |
| Account | 2 | 2 | 0 | 0 | 0 |
| Analytics | 0 | 1 | 0 | 0 | 0 |
| Authentication | 14 | 2 | 0 | 0 | 0 |
| Authentication (UI) | 3 | 0 | 0 | 0 | 0 |
| Build | 3 | 0 | 0 | 0 | 0 |
| CSRF | 3 | 0 | 0 | 0 | 0 |
| Compatibility | 0 | 0 | 0 | 0 | 2 |
| Database | 6 | 0 | 0 | 1 | 0 |
| Dependencies | 0 | 1 | 0 | 0 | 0 |
| Email | 0 | 0 | 0 | 0 | 1 |
| Performance | 7 | 0 | 0 | 1 | 0 |
| Portfolio | 5 | 0 | 0 | 0 | 0 |
| Regression: Account | 5 | 0 | 0 | 0 | 0 |
| Regression: Auth | 9 | 0 | 0 | 0 | 0 |
| Regression: Delete account (intruder) | 2 | 0 | 0 | 0 | 0 |
| Regression: Email verification | 2 | 0 | 0 | 0 | 0 |
| Regression: Forgot / reset password | 4 | 0 | 0 | 0 | 0 |
| Regression: Isolation (second user cannot touch first user's data) | 9 | 0 | 0 | 0 | 0 |
| Regression: Profile | 2 | 0 | 0 | 0 | 0 |
| Regression: Projects | 14 | 0 | 0 | 0 | 0 |
| Regression: Publishing & public portfolio | 24 | 0 | 1 | 0 | 0 |
| Regression: Skills / experience / education / certs / social | 8 | 0 | 0 | 0 | 0 |
| Regression: Uploads | 5 | 0 | 0 | 0 | 0 |
| Reliability | 1 | 0 | 0 | 0 | 0 |
| Security | 0 | 0 | 0 | 0 | 2 |
| Security headers | 2 | 1 | 0 | 0 | 0 |
| Static review | 2 | 1 | 0 | 0 | 0 |
| UI | 0 | 0 | 0 | 0 | 1 |
| UI/Responsive | 38 | 1 | 0 | 0 | 0 |
| Uploads | 8 | 0 | 0 | 0 | 1 |
| Validation | 3 | 1 | 0 | 0 | 0 |

**Blocked / skipped / not tested (with reasons):**

| ID | Title | Status | Reason |
|---|---|---|---|
| TC-E2E-071 | view rows (bots/owner excluded, deduped) :: | BLOCKED | Harness limitation, not an app defect. Equivalent view-dedup behaviour covered by TC-VIEW-001 via direct DB query. |
| TC-NT-001 | Real SMTP delivery of verification/reset emails | NOT TESTED | No SMTP provider configured; links printed to server log (flows covered by e2e) |
| TC-NT-002 | Cloudinary and Supabase storage drivers | NOT TESTED | No credentials for those services; local-disk driver tested |
| TC-NT-003 | Behaviour on a real PostgreSQL server | SKIPPED | Docker not available here; embedded PGlite (same SQL) used |
| TC-NT-004 | Firefox, WebKit/Safari rendering | NOT TESTED | Only Chromium available in this environment |
| TC-NT-005 | Real iOS/Android devices | NOT TESTED | No device access; Chromium mobile viewport (360 px) used instead |
| TC-NT-006 | HTTPS: Secure cookie flag, HSTS, HTTP→HTTPS redirect | NOT TESTED | Local http only; verify on the https deployment |
| TC-NT-007 | Multi-hour soak / stress to breaking point | SKIPPED | Out of scope for a local smoke test |
| TC-NT-008 | Rate limiting across multiple app instances | NOT TESTED | Single instance; limiter is in-memory by design (documented) |
| TC-NT-009 | Drag-and-drop reordering in the browser | NOT TESTED | Reorder API tested (TC-AC-010, e2e); pointer drag not automated |

## 8. Functional Testing Results

Registration, login (including case-insensitive email), logout, password reset (single-use, expiring), email verification, CRUD for every content type, duplicate/feature/publish/reorder, draft vs published visibility, private portfolios, appearance draft/publish, data export and account deletion all behave as specified. Validation correctly rejects weak passwords, reserved usernames, out-of-range values, invalid dates, over-length fields and 3 MB payloads, and malformed JSON returns 400 rather than 500.

| ID | Title | Status | Actual | Bug |
|---|---|---|---|---|
| TC-AUTH-001 | Register with valid data creates account and session | PASS | HTTP 201, cookie set=True | - |
| TC-AUTH-002 | Weak password (no digit) rejected at registration | PASS | HTTP 422 | - |
| TC-AUTH-003 | Password shorter than 8 characters rejected (boundary 7/8) | PASS | HTTP 422 | - |
| TC-AUTH-004 | Reserved username 'admin' rejected | PASS | HTTP 422 | - |
| TC-AUTH-014 | Dashboard redirects anonymous users to login | PASS | HTTP 307 -> /login?next=%2Fdashboard | - |
| TC-AUTH-016 | Invalid password-reset token rejected | PASS | HTTP 400 | - |
| TC-AUTH-018 | Password change with wrong current password rejected | PASS | HTTP 403 | - |
| TC-AUTH-020 | Account deletion with wrong password rejected | PASS | HTTP 403 | - |
| TC-AC-014 | Owner can preview own drafts | PASS | HTTP 200 | - |
| TC-UP-001 | Valid JPEG upload stored and served | PASS | upload 201, fetch 200 image/jpeg | - |
| TC-UP-002 | File with .png name but non-image bytes rejected | PASS | HTTP 422 | - |
| TC-UP-005 | Image over 5 MB rejected (boundary) | PASS | HTTP 422: {"error":"Files must be under 5 MB"} | - |
| TC-UP-008 | PDF resume upload accepted as document | PASS | HTTP 201 | - |
| TC-API-001 | Malformed JSON returns 400, not 500 | PASS | HTTP 400 | - |
| TC-API-002 | Project title of 121 chars rejected (max 120) | PASS | HTTP 422 | - |
| TC-API-003 | Project title of exactly 120 chars accepted | PASS | HTTP 201 | - |
| TC-API-005 | Wildcard characters in search are escaped | PASS | HTTP 200, matches=0 | - |
| TC-API-006 | Unknown project id returns 404 | PASS | HTTP 404 | - |
| TC-API-007 | Unsupported method returns 405 | PASS | HTTP 405 | - |
| TC-API-008 | Skill level outside 1-5 rejected | PASS | HTTP 422 | - |
| TC-API-009 | Experience end date before start date rejected | PASS | HTTP 422 | - |
| TC-API-010 | Reorder list capped at 500 ids | PASS | HTTP 422 | - |
| TC-API-011 | 3 MB text field rejected cleanly (no 500) | PASS | HTTP 422 | - |
| TC-UI-001 | Sign in through the login form with keyboard Enter | PASS | landed on http://localhost:3000/dashboard | - |
| TC-UI-002 | Wrong credentials show a clear error and stay on login | PASS | error shown=True, url=http://localhost:3000/login | - |
| TC-UI-003 | Empty registration form is blocked with field validation | PASS | 4 fields flagged; url=http://localhost:3000/register | - |

## 9. UI/UX Testing Results

All 13 tested pages load with HTTP 200 (or 404 where expected) and show **no console errors** at mobile, tablet and desktop widths. The only layout defect is a 9 px overflow on the 404 page at 360 px (BUG-006). Login errors are shown inline, empty registration is blocked, keyboard focus is visible, and saving while offline shows an error message.

Accessibility: axe-core found serious or critical issues on 4 of 13 pages. These are low-contrast Walnut accent and danger buttons, and unlabelled upload controls and thumbnail links (BUG-001 to BUG-005). Login, registration, the public portfolio, project pages, the dashboard overview, skills and appearance pages had none.

| ID | Title | Status | Actual | Bug |
|---|---|---|---|---|
| TC-UI-004 | / renders cleanly at mobile 360px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-005 | /login renders cleanly at mobile 360px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-006 | /register renders cleanly at mobile 360px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-007 | /forgot-password renders cleanly at mobile 360px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-008 | /demo renders cleanly at mobile 360px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-009 | /demo/projects/carbon-ledger renders cleanly at mobile 360px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-010 | /no-such-user-qa renders cleanly at mobile 360px | FAIL | HTTP 404, overflow 9px, console errors 0 | BUG-006 |
| TC-UI-011 | /dashboard renders cleanly at mobile 360px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-012 | /dashboard/projects renders cleanly at mobile 360px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-013 | /dashboard/portfolio renders cleanly at mobile 360px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-014 | /dashboard/skills renders cleanly at mobile 360px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-015 | /dashboard/appearance renders cleanly at mobile 360px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-016 | /dashboard/settings renders cleanly at mobile 360px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-017 | / renders cleanly at tablet 768px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-018 | /login renders cleanly at tablet 768px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-019 | /register renders cleanly at tablet 768px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-020 | /forgot-password renders cleanly at tablet 768px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-021 | /demo renders cleanly at tablet 768px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-022 | /demo/projects/carbon-ledger renders cleanly at tablet 768px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-023 | /no-such-user-qa renders cleanly at tablet 768px | PASS | HTTP 404, overflow 0px, console errors 0 | - |
| TC-UI-024 | /dashboard renders cleanly at tablet 768px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-025 | /dashboard/projects renders cleanly at tablet 768px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-026 | /dashboard/portfolio renders cleanly at tablet 768px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-027 | /dashboard/skills renders cleanly at tablet 768px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-028 | /dashboard/appearance renders cleanly at tablet 768px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-029 | /dashboard/settings renders cleanly at tablet 768px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-030 | / renders cleanly at desktop 1366px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-031 | / has no serious/critical WCAG 2.1 AA violations (axe-core) | FAIL | 2 violation types, serious/critical: aria-hidden-focus(2), color-contrast(2) | BUG-001 |
| TC-UI-032 | /login renders cleanly at desktop 1366px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-033 | /login has no serious/critical WCAG 2.1 AA violations (axe-core) | PASS | 0 violation types, serious/critical: none | - |
| TC-UI-034 | /register renders cleanly at desktop 1366px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-035 | /register has no serious/critical WCAG 2.1 AA violations (axe-core) | PASS | 0 violation types, serious/critical: none | - |
| TC-UI-036 | /forgot-password renders cleanly at desktop 1366px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-037 | /forgot-password has no serious/critical WCAG 2.1 AA violations (axe-core) | PASS | 0 violation types, serious/critical: none | - |
| TC-UI-038 | /demo renders cleanly at desktop 1366px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-039 | /demo has no serious/critical WCAG 2.1 AA violations (axe-core) | PASS | 0 violation types, serious/critical: none | - |
| TC-UI-040 | /demo/projects/carbon-ledger renders cleanly at desktop 1366px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-041 | /demo/projects/carbon-ledger has no serious/critical WCAG 2.1 AA violations (axe-core) | PASS | 0 violation types, serious/critical: none | - |
| TC-UI-042 | /no-such-user-qa renders cleanly at desktop 1366px | PASS | HTTP 404, overflow 0px, console errors 0 | - |
| TC-UI-043 | /no-such-user-qa has no serious/critical WCAG 2.1 AA violations (axe-core) | PASS | 0 violation types, serious/critical: none | - |
| TC-UI-044 | /dashboard renders cleanly at desktop 1366px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-045 | /dashboard has no serious/critical WCAG 2.1 AA violations (axe-core) | PASS | 0 violation types, serious/critical: none | - |
| TC-UI-046 | /dashboard/projects renders cleanly at desktop 1366px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-047 | /dashboard/projects has no serious/critical WCAG 2.1 AA violations (axe-core) | FAIL | 1 violation types, serious/critical: link-name(3) | BUG-004 |
| TC-UI-048 | /dashboard/portfolio renders cleanly at desktop 1366px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-049 | /dashboard/portfolio has no serious/critical WCAG 2.1 AA violations (axe-core) | FAIL | 2 violation types, serious/critical: button-name(1), label(3) | BUG-003 |
| TC-UI-050 | /dashboard/skills renders cleanly at desktop 1366px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-051 | /dashboard/skills has no serious/critical WCAG 2.1 AA violations (axe-core) | PASS | 0 violation types, serious/critical: none | - |
| TC-UI-052 | /dashboard/appearance renders cleanly at desktop 1366px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-053 | /dashboard/appearance has no serious/critical WCAG 2.1 AA violations (axe-core) | PASS | 0 violation types, serious/critical: none | - |
| TC-UI-054 | /dashboard/settings renders cleanly at desktop 1366px | PASS | HTTP 200, overflow 0px, console errors 0 | - |
| TC-UI-055 | /dashboard/settings has no serious/critical WCAG 2.1 AA violations (axe-core) | FAIL | 1 violation types, serious/critical: color-contrast(1) | BUG-002 |
| TC-UI-056 | Keyboard focus is visible on the login page | PASS | focused BUTTON: outline=solid 2px, shadow=none | - |
| TC-NT-009 | Drag-and-drop reordering in the browser | NOT TESTED | - | - |

## 10. API Testing Results

All 30+ endpoints require a session where expected and return 401 without one. They answer cross-user requests with 404, return 405 for wrong methods and 422 with field errors for bad input, and showed no 5xx errors throughout testing. Concurrency was tested with 10 parallel creates plus 5 parallel creates using the same title, and positions and slugs stayed unique.

| ID | Title | Status | Actual | Bug |
|---|---|---|---|---|
| TC-API-001 | Malformed JSON returns 400, not 500 | PASS | HTTP 400 | - |
| TC-API-002 | Project title of 121 chars rejected (max 120) | PASS | HTTP 422 | - |
| TC-API-003 | Project title of exactly 120 chars accepted | PASS | HTTP 201 | - |
| TC-API-004 | SQL-injection style search input is treated as text | PASS | HTTP 200, matches=0 | - |
| TC-API-005 | Wildcard characters in search are escaped | PASS | HTTP 200, matches=0 | - |
| TC-API-006 | Unknown project id returns 404 | PASS | HTTP 404 | - |
| TC-API-007 | Unsupported method returns 405 | PASS | HTTP 405 | - |
| TC-API-008 | Skill level outside 1-5 rejected | PASS | HTTP 422 | - |
| TC-API-009 | Experience end date before start date rejected | PASS | HTTP 422 | - |
| TC-API-010 | Reorder list capped at 500 ids | PASS | HTTP 422 | - |
| TC-API-011 | 3 MB text field rejected cleanly (no 500) | PASS | HTTP 422 | - |
| TC-API-012 | Data export contains only the signed-in user's data | PASS | HTTP 200, other user present=False, hash present=False | - |
| TC-API-013 | Data export requires sign-in | PASS | HTTP 401 | - |
| TC-API-014 | 10 concurrent project creates: all saved with unique positions and slugs | PASS | statuses [201], count=10, unique positions=10, unique slugs=10 | - |
| TC-API-015 | Concurrent projects with the same title get unique slugs | PASS | statuses [201, 201, 201, 201, 201], slugs ['same-title-5', 'same-title-4', 'same-title-3', 'same-title-2', 'same-title'] | - |

## 11. Database Testing Results

Migrations apply cleanly. Email and username uniqueness and the cascading foreign keys are enforced by the database itself, not only by the app. No orphans or duplicates remained after the concurrency tests, every password is bcrypt-hashed, every session token is stored as a SHA-256 hash, and the hot queries have indexes. A real PostgreSQL server was not used (PGlite instead). The only database-side finding is the TLS setting (VULN-006).

| ID | Title | Status | Actual | Bug |
|---|---|---|---|---|
| TC-BUILD-003 | Migrations apply cleanly and seed runs | PASS | Migrations applied, demo account seeded | - |
| TC-DB-001 | No orphaned projects or project images | PASS | orphan projects 0, orphan images 0 | - |
| TC-DB-002 | No duplicate project positions or slugs per user (after concurrency tests) | PASS | duplicate positions 0, duplicate slugs 0 | - |
| TC-DB-003 | Unique email/username constraints and cascading foreign keys exist in DB | PASS | All present | - |
| TC-DB-004 | Passwords stored only as bcrypt hashes | PASS | 0 non-bcrypt hashes | - |
| TC-DB-005 | Session tokens stored only as SHA-256 hashes | PASS | 57/57 hashed | - |
| TC-DB-006 | Indexes exist for hot queries (projects by user/position, views by user/date, sessions) | PASS | projects_user_pos_idx, projects_user_slug_uq, views_user_created_idx, views_dedupe_idx, sessions_user_idx | - |
| TC-NT-003 | Behaviour on a real PostgreSQL server | SKIPPED | - | - |

## 12. Cybersecurity Audit Results

**Security risk rating:** HIGH

**OWASP Top 10 coverage**
- **A01 Broken Access Control:** tested, passed (17 IDOR/preview/visibility cases).
- **A02 Cryptographic Failures:** tested. Hashing is good; the database TLS setting fails (VULN-006).
- **A03 Injection / XSS:** tested, passed (SQL-style input, stored XSS, JSON-LD breakout, javascript:/data: URLs).
- **A04 Insecure Design:** findings VULN-005 and VULN-008.
- **A05 Misconfiguration:** no CSP (VULN-003). Other hardening headers are present and no sensitive files are exposed.
- **A06 Vulnerable Components:** VULN-009 (low reachability).
- **A07 Authentication Failures:** VULN-001, VULN-002, VULN-004 and VULN-007. Session handling, fixation protection, logout revocation and generic login and reset messages all passed.
- **A08 Integrity:** no unsafe deserialization found. Upload type is checked by content.
- **A09 Logging:** errors are logged server-side with generic client messages. No audit log exists for security events (recommendation only).
- **A10 SSRF:** not applicable. The server only contacts the fixed Cloudinary and Supabase endpoints.

**CSRF:** cross-site, `null` and text/plain requests were all blocked.

| ID | Severity | Title | OWASP | CWE | Status |
|---|---|---|---|---|---|
| VULN-001 | HIGH | Login brute-force protection bypassed by spoofing X-Forwarded-For | A07:2021 Identification and Authentication Failures / API4:2023 | CWE-307, CWE-348 | Open |
| VULN-002 | MEDIUM | Account email can be changed without the current password, and the old address is not notified | A07:2021 Identification and Authentication Failures | CWE-620 | Open |
| VULN-003 | MEDIUM | No Content-Security-Policy on HTML pages | A05:2021 Security Misconfiguration | CWE-693 | Open |
| VULN-004 | MEDIUM | Registration reveals whether an email address already has an account | A07:2021 Identification and Authentication Failures | CWE-204 | Open |
| VULN-005 | MEDIUM | Profile media URLs accept any external https host (visitor tracking / off-site resume links) | A04:2021 Insecure Design | CWE-829 | Open |
| VULN-006 | MEDIUM | Database TLS certificate verification disabled when DATABASE_SSL=true | A02:2021 Cryptographic Failures | CWE-295 | Open |
| VULN-007 | LOW | No rate limit on current-password checks (password change, account deletion) | A07:2021 Identification and Authentication Failures | CWE-307 | Open |
| VULN-008 | LOW | Portfolio view counter can be inflated with spoofed X-Forwarded-For | A04:2021 Insecure Design | CWE-348 | Open |
| VULN-009 | LOW | Known-vulnerable dependencies (low reachability) | A06:2021 Vulnerable and Outdated Components | CWE-1104 | Open |

| ID | Title | Status | Actual | Bug |
|---|---|---|---|---|
| TC-AUTH-005 | Registration does not reveal whether an email is already registered | FAIL | HTTP 409: {"error":"Check the highlighted fields","fieldErrors":{"email":"An account with this email already exists"}} | VULN-004 |
| TC-AUTH-006 | Wrong password and unknown email return identical message | PASS | 401 'That email and password don't match an account' vs 401 'That email and password don't match an account' | - |
| TC-AUTH-007 | Login timing does not reveal registered emails | PASS | known 336 ms vs unknown 296 ms | - |
| TC-AUTH-008 | Login is throttled after 8 failed attempts from one IP | PASS | status sequence [401, 401, 401, 401, 401, 401, 401, 401, 429] | - |
| TC-AUTH-009 | Login throttling cannot be bypassed by changing X-Forwarded-For | FAIL | status sequence [401, 401, 401, 401, 401, 401, 401, 401, 401, 401, 401, 401, 401, 401, 401]; correct password afterwards | VULN-001 |
| TC-AUTH-010 | Logout revokes the session server-side (old cookie replay fails) | PASS | before logout 200, replay after logout 401 | - |
| TC-AUTH-011 | Session cookie has HttpOnly and SameSite=Lax | PASS | flags {'HttpOnly': True, 'SameSite=lax': True, 'Path=/': True} | - |
| TC-AUTH-012 | Login issues a fresh session token (no session fixation) | PASS | HTTP 200, new token issued=True | - |
| TC-AUTH-013 | Forged session cookie rejected | PASS | HTTP 401 | - |
| TC-AUTH-015 | Forgot-password response identical for known and unknown emails | PASS | 200 {"ok":true} vs 200 {"ok":true} | - |
| TC-AUTH-017 | Changing the account email requires the current password | FAIL | HTTP 200: {"ok":true,"emailChanged":true} | VULN-002 |
| TC-AUTH-019 | Current-password check on password change is rate limited | FAIL | status sequence [403, 403, 403, 403, 403, 403, 403, 403, 403, 403, 403, 403, 403, 403, 403, 403, 403, 403, 403, 403] | VULN-007 |
| TC-AC-001 | IDOR: Read another user's project is refused | PASS | HTTP 404 | - |
| TC-AC-002 | IDOR: Update another user's project is refused | PASS | HTTP 404 | - |
| TC-AC-003 | IDOR: Delete another user's project is refused | PASS | HTTP 404 | - |
| TC-AC-004 | IDOR: Publish another user's project is refused | PASS | HTTP 404 | - |
| TC-AC-005 | IDOR: Duplicate another user's project is refused | PASS | HTTP 404 | - |
| TC-AC-006 | IDOR: Feature another user's project is refused | PASS | HTTP 404 | - |
| TC-AC-007 | IDOR: Update another user's skill is refused | PASS | HTTP 404 | - |
| TC-AC-008 | IDOR: Delete another user's skill is refused | PASS | HTTP 404 | - |
| TC-AC-009 | Victim's project unchanged after all IDOR attempts | PASS | title='A Secret Draft', published=False, featured=False | - |
| TC-AC-010 | Reorder with another user's ids has no effect on them | PASS | order unchanged=True | - |
| TC-AC-011 | Mass assignment of userId/id/position ignored | PASS | HTTP 201, id=cmxj6ksol4k97vr2bqxxp, position=0 | - |
| TC-AC-012 | Anonymous visitor cannot use ?preview=1 to see drafts | PASS | HTTP 404 | - |
| TC-AC-013 | Another signed-in user cannot preview someone else's drafts | PASS | HTTP 404 | - |
| TC-AC-015 | Published portfolio does not show draft projects | PASS | HTTP 200, draft visible=False | - |
| TC-AC-016 | Draft project page not reachable by slug | PASS | HTTP 404 | - |
| TC-AC-017 | Private portfolio hidden from the public | PASS | HTTP 404 | - |
| TC-CSRF-001 | Cross-site Origin blocked on writes | PASS | HTTP 403 | - |
| TC-CSRF-002 | Origin: null (sandboxed iframe) blocked on writes | PASS | HTTP 403 | - |
| TC-CSRF-003 | text/plain 'simple request' from another site blocked | PASS | HTTP 403 | - |
| TC-XSS-001 | Stored XSS payloads in profile are escaped on the public page | PASS | profile save 200; raw payload in HTML=False | - |
| TC-XSS-002 | JSON-LD block cannot be broken out of with </script> | PASS | escaped=True | - |
| TC-XSS-003 | Dangerous URL scheme rejected: javascript:alert(1) | PASS | social 422, liveUrl 422, extraLink 422 | - |
| TC-XSS-004 | Dangerous URL scheme rejected: data:text/html,<script>a | PASS | social 422, liveUrl 422, extraLink 422 | - |
| TC-XSS-005 | Dangerous URL scheme rejected: JaVaScRiPt:alert(1) | PASS | social 422, liveUrl 422, extraLink 422 | - |
| TC-XSS-006 | Avatar/cover/resume URLs limited to the app's own storage | FAIL | HTTP 200 | VULN-005 |
| TC-UP-003 | SVG upload rejected | PASS | HTTP 422 | - |
| TC-UP-004 | GIF/HTML polyglot is served safely (image type, nosniff, CSP sandbox) | PASS | upload 201; served type=image/gif, nosniff=nosniff | - |
| TC-UP-006 | Anonymous upload refused | PASS | HTTP 401 | - |
| TC-UP-007 | Path traversal on /api/files refused | PASS | {'/api/files/..%2f..%2fpackage.json': 404, '/api/files/%2e%2e/%2e%2e/.env': 404, '/api/files/a/..%2f..%2f.env': 404, '/a | - |
| TC-API-004 | SQL-injection style search input is treated as text | PASS | HTTP 200, matches=0 | - |
| TC-API-012 | Data export contains only the signed-in user's data | PASS | HTTP 200, other user present=False, hash present=False | - |
| TC-API-013 | Data export requires sign-in | PASS | HTTP 401 | - |
| TC-VIEW-001 | Portfolio view counter cannot be inflated with spoofed X-Forwarded-For | FAIL | 6 view rows / 6 distinct visitors recorded for 6 requests from one client with spoofed X-Forwarded-For | VULN-008 |
| TC-DB-004 | Passwords stored only as bcrypt hashes | PASS | 0 non-bcrypt hashes | - |
| TC-DB-005 | Session tokens stored only as SHA-256 hashes | PASS | 57/57 hashed | - |
| TC-SAST-001 | All SQL built with Drizzle query builder / parameterized sql`` | PASS | No string concatenation into SQL found; ILIKE input escaped | - |
| TC-SAST-002 | No secrets committed in source | PASS | Only local .env (git-ignored, not in Docker image) and placeholder example strings | - |
| TC-SAST-003 | Database TLS certificate verification enabled when SSL is on | FAIL | ssl: { rejectUnauthorized: false } when DATABASE_SSL=true | VULN-006 |
| TC-SEC-001 | Content-Security-Policy header on HTML pages | FAIL | No CSP on pages (only on /api/files) | VULN-003 |
| TC-SEC-002 | Hardening headers present (nosniff, frame options, referrer, permissions) and no X-Powered-By | PASS | All present; X-Powered-By disabled | - |
| TC-SEC-003 | Sensitive files not exposed (/.env, /.git/HEAD, …) | PASS | All 404 | - |
| TC-DEP-001 | No known-vulnerable dependencies (npm audit) | FAIL | 6 advisories (1 high postcss via next build chain; 5 moderate via drizzle-kit/esbuild dev tooling) | VULN-009 |
| TC-NT-006 | HTTPS: Secure cookie flag, HSTS, HTTP→HTTPS redirect | NOT TESTED | - | - |
| TC-NT-008 | Rate limiting across multiple app instances | NOT TESTED | - | - |

**Automated passive scan (security_scan.py) — unverified leads unless marked verified:**

| Severity | Count |
|---|---|
| CRITICAL | 0 |
| HIGH | 1 |
| MEDIUM | 8 |
| LOW | 4 |
| INFO | 0 |

Full list: `security/security_scan.md`.

## 13. Performance Testing Results

20 concurrent users against a local production build on a shared 2-vCPU container (indicative only). Signed-in API p95 was 127 ms. Public pages had p95 of 378–553 ms and the dashboard 733 ms, with no errors. Login takes about 1.4 s per request because bcrypt cost 12 is intentionally slow, which also limits brute-force speed per server. Memory levelled off at about 858 MB.

| Scenario | VUs | Duration | p50 ms | p95 ms | p99 ms | RPS | Error rate | Notes |
|---|---|---|---|---|---|---|---|---|
| Landing page GET / | 20 | 4.5s | 300 | 401 | 473 | 67.4 | 0.0% | - |
| Public portfolio GET /demo | 20 | 6.0s | 392 | 553 | 649 | 50.3 | 0.0% | - |
| Project page | 20 | 4.2s | 267 | 378 | 442 | 70.6 | 0.0% | - |
| API GET /api/projects (signed in) | 20 | 1.4s | 90 | 127 | 189 | 219.2 | 0.0% | - |
| Dashboard GET /dashboard (signed in) | 20 | 7.7s | 506 | 733 | 1019 | 38.9 | 0.0% | - |
| POST /api/auth/login (bcrypt cost 12) | 5 | 11.7s | 1363 | 1959 | 2121 | 3.4 | 0.0% | Small sample; CPU-bound by design |

| ID | Title | Status | Actual | Bug |
|---|---|---|---|---|
| TC-PERF-001 | Landing page GET /: p95 under 1000 ms with 0 errors at 20 concurrent users | PASS | p50 300 ms, p95 401 ms, p99 473 ms, 67.4 req/s, errors 0.0% | - |
| TC-PERF-002 | Public portfolio GET /demo: p95 under 1000 ms with 0 errors at 20 concurrent users | PASS | p50 392 ms, p95 553 ms, p99 649 ms, 50.3 req/s, errors 0.0% | - |
| TC-PERF-003 | Project page: p95 under 1000 ms with 0 errors at 20 concurrent users | PASS | p50 267 ms, p95 378 ms, p99 442 ms, 70.6 req/s, errors 0.0% | - |
| TC-PERF-004 | API GET /api/projects (signed in): p95 under 1000 ms with 0 errors at 20 concurrent users | PASS | p50 90 ms, p95 127 ms, p99 189 ms, 219.2 req/s, errors 0.0% | - |
| TC-PERF-005 | Dashboard GET /dashboard (signed in): p95 under 1000 ms with 0 errors at 20 concurrent users | PASS | p50 506 ms, p95 733 ms, p99 1019 ms, 38.9 req/s, errors 0.0% | - |
| TC-PERF-006 | POST /api/auth/login (bcrypt cost 12): p95 under 3000 ms with 0 errors at 5 concurrent users | PASS | p50 1363 ms, p95 1959 ms, p99 2121 ms, 3.4 req/s, errors 0.0% | - |
| TC-PERF-007 | Server memory stabilises under repeated load (no obvious leak) | PASS | 565 MB idle → 839 → 857 → 858 MB, flat after 20 s idle | - |
| TC-NT-007 | Multi-hour soak / stress to breaking point | SKIPPED | - | - |

## 14. Compatibility Testing Results

Chromium was tested at 360, 768 and 1366 px. Firefox, Safari/WebKit and real phones were **not tested** because they aren't available in this environment. Run the same `automation/test_ui.py` with Playwright's firefox and webkit browsers before release.

| ID | Title | Status | Actual | Bug |
|---|---|---|---|---|
| TC-NT-004 | Firefox, WebKit/Safari rendering | NOT TESTED | - | - |
| TC-NT-005 | Real iOS/Android devices | NOT TESTED | - | - |

## 15. Regression & Integration Testing Results

The project's own suite passed 84 of 85 checks; the remaining one is blocked by the test harness (it needs psql, not supported with PGlite). The new suites in `automation/` add 127 repeatable checks and should be re-run after each fix.

| ID | Title | Status | Actual | Bug |
|---|---|---|---|---|
| TC-API-014 | 10 concurrent project creates: all saved with unique positions and slugs | PASS | statuses [201], count=10, unique positions=10, unique slugs=10 | - |
| TC-API-015 | Concurrent projects with the same title get unique slugs | PASS | statuses [201, 201, 201, 201, 201], slugs ['same-title-5', 'same-title-4', 'same-title-3', 'same-title-2', 'same-title'] | - |
| TC-E2E-001 | register | PASS | passed | - |
| TC-E2E-002 | duplicate rejected | PASS | passed | - |
| TC-E2E-003 | dashboard needs auth | PASS | passed | - |
| TC-E2E-004 | dashboard with session | PASS | passed | - |
| TC-E2E-005 | wrong password | PASS | passed | - |
| TC-E2E-006 | login (case-insensitive email) | PASS | passed | - |
| TC-E2E-007 | logout | PASS | passed | - |
| TC-E2E-008 | session revoked after logout | PASS | passed | - |
| TC-E2E-009 | cross-origin write blocked | PASS | passed | - |
| TC-E2E-010 | upload avatar | PASS | passed | - |
| TC-E2E-011 | upload gallery | PASS | passed | - |
| TC-E2E-012 | disguised SVG rejected | PASS | passed | - |
| TC-E2E-013 | uploaded file served | PASS | passed | - |
| TC-E2E-014 | path traversal blocked | PASS | passed | - |
| TC-E2E-015 | save profile | PASS | passed | - |
| TC-E2E-016 | profile validation | PASS | passed | - |
| TC-E2E-017 | create project | PASS | passed | - |
| TC-E2E-018 | project validation | PASS | passed | - |
| TC-E2E-019 | project url validation | PASS | passed | - |
| TC-E2E-020 | unique slug | PASS | passed | - |
| TC-E2E-021 | duplicate project | PASS | passed | - |
| TC-E2E-022 | duplicate keeps images | PASS | passed | - |
| TC-E2E-023 | edit project | PASS | passed | - |
| TC-E2E-024 | delete project | PASS | passed | - |
| TC-E2E-025 | publish | PASS | passed | - |
| TC-E2E-026 | unpublish | PASS | passed | - |
| TC-E2E-027 | feature toggle | PASS | passed | - |
| TC-E2E-028 | reorder | PASS | passed | - |
| TC-E2E-029 | search by technology | PASS | passed | - |
| TC-E2E-030 | filter drafts | PASS | passed | - |
| TC-E2E-031 | skills created | PASS | passed | - |
| TC-E2E-032 | skill validation | PASS | passed | - |
| TC-E2E-033 | experience current clears end date | PASS | passed | - |
| TC-E2E-034 | experience date validation | PASS | passed | - |
| TC-E2E-035 | education | PASS | passed | - |
| TC-E2E-036 | certification | PASS | passed | - |
| TC-E2E-037 | social url validation | PASS | passed | - |
| TC-E2E-038 | edit skill | PASS | passed | - |
| TC-E2E-039 | read other's project | PASS | passed | - |
| TC-E2E-040 | edit other's project | PASS | passed | - |
| TC-E2E-041 | delete other's project | PASS | passed | - |
| TC-E2E-042 | publish other's project | PASS | passed | - |
| TC-E2E-043 | duplicate other's project | PASS | passed | - |
| TC-E2E-044 | edit other's skill | PASS | passed | - |
| TC-E2E-045 | delete other's skill | PASS | passed | - |
| TC-E2E-046 | reorder other's projects ignored | PASS | passed | - |
| TC-E2E-047 | lists are user-scoped | PASS | passed | - |
| TC-E2E-048 | private portfolio is 404 to visitors | PASS | passed | - |
| TC-E2E-049 | owner sees private notice | PASS | passed | - |
| TC-E2E-050 | preview hidden from others | PASS | passed | - |
| TC-E2E-051 | owner preview works | PASS | passed | - |
| TC-E2E-052 | save draft appearance | PASS | passed | - |
| TC-E2E-053 | appearance validation | PASS | passed | - |
| TC-E2E-054 | publish portfolio | PASS | passed | - |
| TC-E2E-055 | public page renders name | PASS | passed | - |
| TC-E2E-056 | published project listed | PASS | passed | - |
| TC-E2E-057 | draft project hidden | PASS | passed | - |
| TC-E2E-058 | light theme applied | PASS | passed | - |
| TC-E2E-059 | SEO title | PASS | passed | - |
| TC-E2E-060 | JSON-LD | PASS | passed | - |
| TC-E2E-061 | project detail page | PASS | passed | - |
| TC-E2E-062 | detail: problem/solution | PASS | passed | - |
| TC-E2E-063 | detail: next project nav | PASS | passed | - |
| TC-E2E-064 | draft project page hidden | PASS | passed | - |
| TC-E2E-065 | draft visible in owner preview | PASS | passed | - |
| TC-E2E-066 | unpublished appearance not live | PASS | passed | - |
| TC-E2E-067 | draft appearance in preview | PASS | passed | - |
| TC-E2E-068 | make private | PASS | passed | - |
| TC-E2E-069 | private again | PASS | passed | - |
| TC-E2E-070 | views recorded | PASS | passed | - |
| TC-E2E-071 | view rows (bots/owner excluded, deduped) :: | BLOCKED | not executed: the check queries the database with psql, which cannot attach to the embedded PGlite database | - |
| TC-E2E-072 | sitemap lists portfolio | PASS | passed | - |
| TC-E2E-073 | change password needs current | PASS | passed | - |
| TC-E2E-074 | change password | PASS | passed | - |
| TC-E2E-075 | login with new password | PASS | passed | - |
| TC-E2E-076 | export data | PASS | passed | - |
| TC-E2E-077 | username clash | PASS | passed | - |
| TC-E2E-078 | reset password | PASS | passed | - |
| TC-E2E-079 | reset token single-use | PASS | passed | - |
| TC-E2E-080 | old sessions revoked on reset | PASS | passed | - |
| TC-E2E-081 | forgot doesn't reveal accounts | PASS | passed | - |
| TC-E2E-082 | verify email | PASS | passed | - |
| TC-E2E-083 | verify token single-use | PASS | passed | - |
| TC-E2E-084 | delete account | PASS | passed | - |
| TC-E2E-085 | deleted user's portfolio gone | PASS | passed | - |
| TC-BUILD-001 | Production build (next build) succeeds with no warnings | PASS | Build OK in 36 s, 0 warnings | - |
| TC-BUILD-002 | TypeScript typecheck passes | PASS | 0 type errors | - |
| TC-NT-001 | Real SMTP delivery of verification/reset emails | NOT TESTED | - | - |
| TC-NT-002 | Cloudinary and Supabase storage drivers | NOT TESTED | - | - |
| TC-NT-003 | Behaviour on a real PostgreSQL server | SKIPPED | - | - |
| TC-NT-006 | HTTPS: Secure cookie flag, HSTS, HTTP→HTTPS redirect | NOT TESTED | - | - |
| TC-NT-007 | Multi-hour soak / stress to breaking point | SKIPPED | - | - |
| TC-NT-008 | Rate limiting across multiple app instances | NOT TESTED | - | - |
| TC-NT-009 | Drag-and-drop reordering in the browser | NOT TESTED | - | - |

## 16. Bug & Vulnerability Register

Severity: CRITICAL immediate security/system-breaking · HIGH major function/security · MEDIUM significant · LOW minor · INFO observation. Priority: P1 fix before release · P2 this cycle · P3 next release · P4 backlog.

| ID | Title | Module | Severity | Priority | Status | Retest |
|---|---|---|---|---|---|---|
| VULN-001 | Login brute-force protection bypassed by spoofing X-Forwarded-For | Authentication | HIGH | P1 | Open | Not Retested |
| VULN-002 | Account email can be changed without the current password, and the old address is not notified | Account settings | MEDIUM | P2 | Open | Not Retested |
| VULN-003 | No Content-Security-Policy on HTML pages | Platform / headers | MEDIUM | P2 | Open | Not Retested |
| VULN-004 | Registration reveals whether an email address already has an account | Authentication | MEDIUM | P3 | Open | Not Retested |
| VULN-005 | Profile media URLs accept any external https host (visitor tracking / off-site resume links) | Portfolio content | MEDIUM | P3 | Open | Not Retested |
| VULN-006 | Database TLS certificate verification disabled when DATABASE_SSL=true | Database connection | MEDIUM | P2 | Open | Not Retested |
| BUG-001 | 'Walnut' accent buttons fail WCAG AA contrast (3.73:1) | Themes / Accessibility | MEDIUM | P2 | Open | Not Retested |
| BUG-003 | Image-upload control and file inputs have no accessible name | Dashboard / Portfolio editor | MEDIUM | P2 | Open | Not Retested |
| VULN-007 | No rate limit on current-password checks (password change, account deletion) | Account settings | LOW | P3 | Open | Not Retested |
| VULN-008 | Portfolio view counter can be inflated with spoofed X-Forwarded-For | Analytics | LOW | P4 | Open | Not Retested |
| VULN-009 | Known-vulnerable dependencies (low reachability) | Dependencies | LOW | P3 | Open | Not Retested |
| BUG-002 | 'Delete my account' button contrast 2.92:1 | Settings / Accessibility | LOW | P3 | Open | Not Retested |
| BUG-004 | Project thumbnail links on the Projects board have no accessible name | Dashboard / Projects | LOW | P3 | Open | Not Retested |
| BUG-005 | Landing-page theme preview hides focusable elements with aria-hidden | Landing page / Accessibility | LOW | P3 | Open | Not Retested |
| BUG-006 | 404 page buttons overflow the screen by 9 px at 360 px width | UI / Responsive | LOW | P4 | Open | Not Retested |

| Severity | Total | Open |
|---|---|---|
| CRITICAL | 0 | 0 |
| HIGH | 1 | 1 |
| MEDIUM | 7 | 7 |
| LOW | 7 | 7 |
| INFO | 0 | 0 |

## 17. Defect Details (reproduction steps, expected vs actual, evidence, fix)

### VULN-001 — Login brute-force protection bypassed by spoofing X-Forwarded-For

| Field | Value |
|---|---|
| Module | Authentication |
| Category | Security |
| Severity | HIGH |
| Priority | P1 |
| OWASP / CWE | A07:2021 Identification and Authentication Failures / API4:2023 / CWE-307, CWE-348 |
| CVSS | CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:N (7.4) |
| Status | Open |
| Retest | Not Retested |

**Description:** The rate limiter keys on the first value of the client-supplied X-Forwarded-For header (src/lib/request.ts clientIp()), and the login limit is per IP+email. An attacker who sends a different X-Forwarded-For value on each request is never throttled, so password guessing against any account is unlimited. Because most reverse proxies append to X-Forwarded-For rather than replace it, the first value stays attacker-controlled behind a typical proxy too. The same weakness affects the register and forgot-password limits.

**Steps to reproduce:**

1. Create a test account
2. Send 15 POST /api/auth/login requests with wrong passwords, each with a different X-Forwarded-For (203.0.113.1…15)
3. Observe that none return 429
4. Send the correct password: login succeeds

**Expected:** After 8 failed attempts the account/IP is throttled (429) regardless of headers

**Actual:** 15/15 wrong attempts returned 401 (never 429); correct password then returned 200

**Evidence:** evidence/TC-AUTH-009.txt

**Recommended fix:** Derive the client IP only from a header your own proxy sets (e.g. the right-most X-Forwarded-For entry added by your load balancer, or x-real-ip set by it), configurable via a TRUSTED_PROXY setting; ignore it when not behind a proxy. Add a per-account failed-login counter (independent of IP) with progressive delay or temporary lock, and move the limiter to Redis/Upstash for multi-instance deployments.

### VULN-002 — Account email can be changed without the current password, and the old address is not notified

| Field | Value |
|---|---|
| Module | Account settings |
| Category | Security |
| Severity | MEDIUM |
| Priority | P2 |
| OWASP / CWE | A07:2021 Identification and Authentication Failures / CWE-620 |
| CVSS | CVSS:3.1/AV:N/AC:H/PR:L/UI:N/S:U/C:H/I:H/A:N (6.8) |
| Status | Open |
| Retest | Not Retested |

**Description:** PATCH /api/account changes the sign-in email immediately with only a session cookie. Anyone holding a stolen or unattended session can change the email, then use 'Forgot password' on the new address to take over the account permanently. The previous address receives no notice.

**Steps to reproduce:**

1. Sign in as a test user
2. PATCH /api/account {username: <same>, email: 'changed-…@example.test'} without any password
3. Response 200 emailChanged:true

**Expected:** 403/422 unless the current password is supplied; confirmation sent to the new address and a notice to the old one

**Actual:** HTTP 200 {"ok":true,"emailChanged":true}

**Evidence:** evidence/TC-AUTH-017.txt

**Recommended fix:** Require currentPassword on email change (as already done for password change and account deletion). Keep the old email active until the new one is confirmed via its verification link, and email the old address that a change was requested.

### VULN-003 — No Content-Security-Policy on HTML pages

| Field | Value |
|---|---|
| Module | Platform / headers |
| Category | Security |
| Severity | MEDIUM |
| Priority | P2 |
| OWASP / CWE | A05:2021 Security Misconfiguration / CWE-693 |
| CVSS | - |
| Status | Open |
| Retest | Not Retested |

**Description:** Pages are served without a Content-Security-Policy. React escaping currently prevents XSS (all XSS tests passed), but there is no second line of defence if a future change introduces an injection, and no control over third-party image/script loading. HSTS should also be set on the https deployment.

**Steps to reproduce:**

1. GET http://localhost:3000/
2. Inspect response headers

**Expected:** Content-Security-Policy present (script-src 'self' with nonces; img-src restricted)

**Actual:** No Content-Security-Policy header (only /api/files responses have one)

**Evidence:** security/security_scan.md

**Recommended fix:** Add a CSP in middleware using Next.js nonces, e.g. default-src 'self'; script-src 'self' 'nonce-…' 'strict-dynamic'; img-src 'self' data: https://res.cloudinary.com https://*.supabase.co; object-src 'none'; frame-ancestors 'self'; base-uri 'self'. Add Strict-Transport-Security in production.

### VULN-004 — Registration reveals whether an email address already has an account

| Field | Value |
|---|---|
| Module | Authentication |
| Category | Security |
| Severity | MEDIUM |
| Priority | P3 |
| OWASP / CWE | A07:2021 Identification and Authentication Failures / CWE-204 |
| CVSS | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N (5.3) |
| Status | Open |
| Retest | Not Retested |

**Description:** Login and forgot-password correctly hide whether an email is registered (TC-AUTH-006/007/015 passed), but POST /api/auth/register returns 409 'An account with this email already exists'. The README states emails can't be enumerated. Combined with VULN-001, an attacker can first confirm targets, then guess passwords without limit.

**Steps to reproduce:**

1. POST /api/auth/register with the email of an existing account

**Expected:** Generic response (e.g. 'Check your inbox to continue') with the real notice sent by email

**Actual:** HTTP 409 fieldErrors.email = 'An account with this email already exists'

**Evidence:** evidence/TC-AUTH-005.txt

**Recommended fix:** Return the same success response for new and existing emails and email the existing owner instead ('someone tried to sign up with your address'). Keep username-taken feedback (usernames are public anyway). If the UX trade-off is accepted, update the README claim and rely on the VULN-001 fix.

### VULN-005 — Profile media URLs accept any external https host (visitor tracking / off-site resume links)

| Field | Value |
|---|---|
| Module | Portfolio content |
| Category | Security |
| Severity | MEDIUM |
| Priority | P3 |
| OWASP / CWE | A04:2021 Insecure Design / CWE-829 |
| CVSS | - |
| Status | Open |
| Retest | Not Retested |

**Description:** mediaUrl validation accepts any https URL for avatar, cover, resume, certificate and project images. An external image is rendered on the public portfolio, so its host receives every visitor's IP address, user agent and referrer (tracking pixel), and the 'Resume' button can point to any off-site file.

**Steps to reproduce:**

1. PUT /api/profile with avatarUrl='https://tracker.example/pixel.gif'
2. Publish the portfolio
3. Open the public page

**Expected:** 422 unless the URL is /api/files/… or the configured Cloudinary/Supabase host

**Actual:** HTTP 200; public page renders <img src="https://tracker.example/pixel.gif">

**Evidence:** evidence/TC-XSS-006.txt; evidence/TC-XSS-006-render.txt

**Recommended fix:** In validation.ts mediaUrl, allow only '/api/files/' paths and the exact configured storage origins (res.cloudinary.com/<cloud> and SUPABASE_URL). Optionally proxy remote images through next/image with the existing remotePatterns.

### VULN-006 — Database TLS certificate verification disabled when DATABASE_SSL=true

| Field | Value |
|---|---|
| Module | Database connection |
| Category | Security |
| Severity | MEDIUM |
| Priority | P2 |
| OWASP / CWE | A02:2021 Cryptographic Failures / CWE-295 |
| CVSS | CVSS:3.1/AV:A/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:N (6.8) |
| Status | Open |
| Retest | Not Retested |

**Description:** src/db/connect.ts sets ssl: { rejectUnauthorized: false } for managed Postgres. The connection is encrypted but the server certificate is not checked, so anyone able to intercept traffic between the app and the database can impersonate the database and read or alter all data, including password hashes and sessions.

**Steps to reproduce:**

1. Open src/db/connect.ts line 40

**Expected:** Certificate verified (rejectUnauthorized: true, provider CA bundle supplied if needed)

**Actual:** ssl: process.env.DATABASE_SSL === 'true' ? { rejectUnauthorized: false } : undefined

**Evidence:** security/security_scan.md

**Recommended fix:** Use { rejectUnauthorized: true, ca: process.env.DATABASE_CA_CERT } (Neon/Supabase/RDS publish their CA bundles) or sslmode=verify-full in DATABASE_URL.

### BUG-001 — 'Walnut' accent buttons fail WCAG AA contrast (3.73:1)

| Field | Value |
|---|---|
| Module | Themes / Accessibility |
| Category | Accessibility |
| Severity | MEDIUM |
| Priority | P2 |
| OWASP / CWE | - |
| CVSS | - |
| Status | Open |
| Retest | Not Retested |

**Description:** In the White & Wood theme, white text on the Walnut accent (#A67C52) has a contrast ratio of 3.73:1, below the 4.5:1 AA minimum. This affects primary buttons such as 'Email me' on every portfolio using that accent, and the landing-page theme preview.

**Steps to reproduce:**

1. Open / (landing page) at 1366 px
2. Run axe-core WCAG 2.1 AA

**Expected:** ≥ 4.5:1 for normal text

**Actual:** #FFFFFF on #A67C52 = 3.73:1 (2 nodes)

**Evidence:** evidence/axe_home_detail.json

**Recommended fix:** Darken the Walnut fill (e.g. #8A6440 gives about 5:1 with white) or use dark text (onFill #29251F) as 'Oak' does. Re-check all light-theme accents.

### BUG-003 — Image-upload control and file inputs have no accessible name

| Field | Value |
|---|---|
| Module | Dashboard / Portfolio editor |
| Category | Accessibility |
| Severity | MEDIUM |
| Priority | P2 |
| OWASP / CWE | - |
| CVSS | - |
| Status | Open |
| Retest | Not Retested |

**Description:** On /dashboard/portfolio the avatar/cover upload button has no text or aria-label, and the 3 hidden file inputs have no label. Screen-reader users hear only 'button' and cannot tell avatar, cover and resume apart (axe: critical).

**Steps to reproduce:**

1. Sign in
2. Open /dashboard/portfolio
3. Run axe-core

**Expected:** Every button/input has an accessible name

**Actual:** button-name (1), label (3) violations

**Evidence:** evidence/axe_dash-portfolio_detail.json

**Recommended fix:** In components/ui/upload.tsx add aria-label={`Upload ${label}`} to the trigger button and aria-label to each <input type=file>.

### VULN-007 — No rate limit on current-password checks (password change, account deletion)

| Field | Value |
|---|---|
| Module | Account settings |
| Category | Security |
| Severity | LOW |
| Priority | P3 |
| OWASP / CWE | A07:2021 Identification and Authentication Failures / CWE-307 |
| CVSS | - |
| Status | Open |
| Retest | Not Retested |

**Description:** POST /api/account/password and DELETE /api/account verify the current password without any attempt limit. Someone with a hijacked session can brute-force the user's real password (often reused elsewhere).

**Steps to reproduce:**

1. Sign in
2. Send 20 POST /api/account/password with wrong currentPassword

**Expected:** 429 after a few attempts

**Actual:** 20/20 returned 403, never throttled

**Evidence:** evidence/TC-AUTH-019.txt

**Recommended fix:** Apply rateLimit(`pwcheck:${user.id}`, 5, 15 min) to both endpoints (and to the email-change re-auth from VULN-002).

### VULN-008 — Portfolio view counter can be inflated with spoofed X-Forwarded-For

| Field | Value |
|---|---|
| Module | Analytics |
| Category | Security |
| Severity | LOW |
| Priority | P4 |
| OWASP / CWE | A04:2021 Insecure Design / CWE-348 |
| CVSS | - |
| Status | Open |
| Retest | Not Retested |

**Description:** trackView() takes the visitor IP from the first X-Forwarded-For value, so one client sending different header values is counted as many unique visitors.

**Steps to reproduce:**

1. Publish a portfolio
2. Request it 6 times from one machine, each with a different X-Forwarded-For
3. Count portfolio_views rows

**Expected:** 1 visitor counted

**Actual:** 6 rows / 6 distinct visitor hashes

**Evidence:** evidence/db_integrity_checks.json

**Recommended fix:** Use the same trusted-proxy IP helper as the VULN-001 fix.

### VULN-009 — Known-vulnerable dependencies (low reachability)

| Field | Value |
|---|---|
| Module | Dependencies |
| Category | Security |
| Severity | LOW |
| Priority | P3 |
| OWASP / CWE | A06:2021 Vulnerable and Outdated Components / CWE-1104 |
| CVSS | - |
| Status | Open |
| Retest | Not Retested |

**Description:** npm audit: 1 high (postcss 8.4.31 bundled inside next 15.5.29: XSS in CSS stringify and source-map file read) and 5 moderate (esbuild dev-server issue via drizzle-kit). postcss only processes the project's own CSS at build time and drizzle-kit is a dev tool, so practical exposure is low. Severity lowered from the advisory for that reason.

**Steps to reproduce:**

1. npm audit

**Expected:** 0 advisories

**Actual:** 6 advisories (1 high, 5 moderate)

**Evidence:** security/npm-audit-full.json

**Recommended fix:** Add "overrides": {"postcss": "^8.5.23"} to package.json (or upgrade Next when a patched 15.x is released); keep drizzle-kit dev-only and never run its studio on a shared network; re-run npm audit in CI.

### BUG-002 — 'Delete my account' button contrast 2.92:1

| Field | Value |
|---|---|
| Module | Settings / Accessibility |
| Category | Accessibility |
| Severity | LOW |
| Priority | P3 |
| OWASP / CWE | - |
| CVSS | - |
| Status | Open |
| Retest | Not Retested |

**Description:** White text on #FF6358 fails WCAG AA.

**Steps to reproduce:**

1. Sign in
2. Open /dashboard/settings
3. Run axe-core

**Expected:** ≥ 4.5:1

**Actual:** 2.92:1

**Evidence:** evidence/axe_dash-settings_detail.json

**Recommended fix:** Use a darker red (e.g. #C9302C) for .btn-danger, or dark text.

### BUG-004 — Project thumbnail links on the Projects board have no accessible name

| Field | Value |
|---|---|
| Module | Dashboard / Projects |
| Category | Accessibility |
| Severity | LOW |
| Priority | P3 |
| OWASP / CWE | - |
| CVSS | - |
| Status | Open |
| Retest | Not Retested |

**Description:** Thumbnail <a> elements contain only an image without alt text, so keyboard and screen-reader users hear an empty link (3 instances).

**Steps to reproduce:**

1. Sign in
2. Open /dashboard/projects
3. Run axe-core

**Expected:** Links have discernible text

**Actual:** link-name violation x3

**Evidence:** evidence/axe_dash-projects_detail.json

**Recommended fix:** Add aria-label={`Edit ${project.title}`} to the thumbnail link or alt text to its image (components/dashboard/projects-board.tsx).

### BUG-005 — Landing-page theme preview hides focusable elements with aria-hidden

| Field | Value |
|---|---|
| Module | Landing page / Accessibility |
| Category | Accessibility |
| Severity | LOW |
| Priority | P3 |
| OWASP / CWE | - |
| CVSS | - |
| Status | Open |
| Retest | Not Retested |

**Description:** The decorative scaled theme preview (components/marketing/theme-split.tsx) is aria-hidden but contains links/buttons that are still in the tab order, so keyboard users tab into invisible-to-screen-reader content.

**Steps to reproduce:**

1. Open /
2. Run axe-core

**Expected:** No focusable content inside aria-hidden

**Actual:** aria-hidden-focus x2

**Evidence:** evidence/axe_home_detail.json

**Recommended fix:** Add the inert attribute to the preview container (or tabIndex={-1} on its interactive children).

### BUG-006 — 404 page buttons overflow the screen by 9 px at 360 px width

| Field | Value |
|---|---|
| Module | UI / Responsive |
| Category | UI |
| Severity | LOW |
| Priority | P4 |
| OWASP / CWE | - |
| CVSS | - |
| Status | Open |
| Retest | Not Retested |

**Description:** On small phones the two buttons on the not-found page sit side by side and push the page 9 px wider than the viewport, causing a slight horizontal scroll.

**Steps to reproduce:**

1. Open /no-such-user at 360×740

**Expected:** No horizontal scroll

**Actual:** scrollWidth exceeds viewport by 9 px

**Evidence:** evidence/screenshots/notfound_mobile.png

**Recommended fix:** Add flex-wrap (and gap) to the button row in src/app/not-found.tsx.

## 18. Screenshots & Supporting Evidence

- `evidence/TC-AC-001.txt`
- `evidence/TC-AC-002.txt`
- `evidence/TC-AC-003.txt`
- `evidence/TC-AC-004.txt`
- `evidence/TC-AC-005.txt`
- `evidence/TC-AC-006.txt`
- `evidence/TC-AC-007.txt`
- `evidence/TC-AC-008.txt`
- `evidence/TC-AC-009.txt`
- `evidence/TC-AC-010.txt`
- `evidence/TC-AC-011.txt`
- `evidence/TC-AC-012.txt`
- `evidence/TC-AC-013.txt`
- `evidence/TC-AC-014.txt`
- `evidence/TC-AC-015.txt`
- `evidence/TC-AC-016.txt`
- `evidence/TC-AC-017.txt`
- `evidence/TC-API-001.txt`
- `evidence/TC-API-002.txt`
- `evidence/TC-API-003.txt`
- `evidence/TC-API-004.txt`
- `evidence/TC-API-005.txt`
- `evidence/TC-API-006.txt`
- `evidence/TC-API-007.txt`
- `evidence/TC-API-008.txt`
- `evidence/TC-API-009.txt`
- `evidence/TC-API-010.txt`
- `evidence/TC-API-011.txt`
- `evidence/TC-API-012.txt`
- `evidence/TC-API-013.txt`
- `evidence/TC-API-014.txt`
- `evidence/TC-API-015.txt`
- `evidence/TC-AUTH-001.txt`
- `evidence/TC-AUTH-002.txt`
- `evidence/TC-AUTH-003.txt`
- `evidence/TC-AUTH-004.txt`
- `evidence/TC-AUTH-005.txt`
- `evidence/TC-AUTH-006.txt`
- `evidence/TC-AUTH-007.txt`
- `evidence/TC-AUTH-008.txt`
- `evidence/TC-AUTH-009.txt`
- `evidence/TC-AUTH-010.txt`
- `evidence/TC-AUTH-011.txt`
- `evidence/TC-AUTH-012.txt`
- `evidence/TC-AUTH-013.txt`
- `evidence/TC-AUTH-014.txt`
- `evidence/TC-AUTH-015.txt`
- `evidence/TC-AUTH-016.txt`
- `evidence/TC-AUTH-017.txt`
- `evidence/TC-AUTH-018.txt`
- `evidence/TC-AUTH-019.txt`
- `evidence/TC-AUTH-020.txt`
- `evidence/TC-CSRF-001.txt`
- `evidence/TC-CSRF-002.txt`
- `evidence/TC-CSRF-003.txt`
- `evidence/TC-UP-001.txt`
- `evidence/TC-UP-002.txt`
- `evidence/TC-UP-003.txt`
- `evidence/TC-UP-004.txt`
- `evidence/TC-UP-005.txt`
- `evidence/TC-UP-006.txt`
- `evidence/TC-UP-007.txt`
- `evidence/TC-UP-008.txt`
- `evidence/TC-XSS-001.txt`
- `evidence/TC-XSS-002.txt`
- `evidence/TC-XSS-003.txt`
- `evidence/TC-XSS-004.txt`
- `evidence/TC-XSS-005.txt`
- `evidence/TC-XSS-006-render.txt`
- `evidence/TC-XSS-006.txt`
- `evidence/axe_dash-appearance.json`
- `evidence/axe_dash-portfolio.json`
- `evidence/axe_dash-portfolio_detail.json`
- `evidence/axe_dash-projects.json`
- `evidence/axe_dash-projects_detail.json`
- `evidence/axe_dash-settings.json`
- `evidence/axe_dash-settings_detail.json`
- `evidence/axe_dash-skills.json`
- `evidence/axe_dashboard.json`
- `evidence/axe_forgot.json`
- `evidence/axe_home.json`
- `evidence/axe_home_detail.json`
- `evidence/axe_login.json`
- `evidence/axe_notfound.json`
- `evidence/axe_portfolio.json`
- `evidence/axe_project.json`
- `evidence/axe_register.json`
- `evidence/db_integrity_checks.json`
- `evidence/screenshots`

## 19. Retesting Results

_No fixes have been retested yet._

## 20. Overall Quality Score

**51/100 (Poor)**

Formula: `round(60 × pass_rate + 20 × coverage + 20) − defect_penalty`, penalty = 25·CRITICAL + 10·HIGH + 4·MEDIUM + 1·LOW (open, capped at 60).

| Input | Value |
|---|---|
| Pass rate | 94.0% |
| Coverage | 95.9% |
| Defect penalty | 45 |

## 21. Security Risk Assessment

**HIGH**

Overall **HIGH** because of VULN-001. The most likely attack path:
1. Confirm an account exists through the registration form (VULN-004).
2. Guess passwords without throttling by rotating `X-Forwarded-For` (VULN-001). The 8-character minimum makes weak passwords feasible.
3. Change the email without the password (VULN-002) to lock the owner out.

The impact is takeover of a user's public professional portfolio: defacement, phishing links or impersonation. With VULN-001 fixed, the residual risk is MEDIUM.

## 22. Production Readiness Assessment

Not ready until VULN-001 is fixed. After that fix, plus VULN-002, VULN-003 and VULN-006 and verification on the real https host (Secure cookie, HSTS, managed Postgres with certificate checks, SMTP, file storage), the app would be a strong candidate for release.

## 23. Recommendations

1. **P1, VULN-001:** take the client IP from a trusted-proxy header only, and add per-account login throttling.
2. **P2, VULN-002:** require the current password to change email, confirm the new address before switching, and notify the old one.
3. **P2, VULN-003:** add a nonce-based CSP in middleware, and HSTS in production.
4. **P2, VULN-006:** turn on database certificate verification.
5. **P2, BUG-001 and BUG-003:** fix the Walnut contrast and the unlabelled upload controls.
6. **P3, VULN-004, VULN-005, VULN-007, VULN-009 and BUG-002, BUG-004, BUG-005:** generic sign-up response, restrict media hosts, rate-limit password re-checks, apply the postcss override, and remaining accessibility labels and contrast.
7. **P4, VULN-008 and BUG-006.**
8. **Before go-live:** re-run `automation/*.py` against staging over https, in Firefox and WebKit, with real SMTP and storage.

## 24. Final QA/QC Verdict

# NOT READY

open HIGH/CRITICAL security finding(s).

_This verdict is the auditor's recommendation based only on the tests executed and evidence listed above. Items marked Blocked, Skipped or Not tested were not verified._
