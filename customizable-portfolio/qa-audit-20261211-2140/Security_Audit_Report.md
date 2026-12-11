# Cybersecurity Audit Report — FolioCraft

Generated: 2026-12-11 21:17

## Rules of Engagement

| Item | Value |
|---|---|
| Scope | Whole application: auth (register, login, logout, forgot/reset, verify email), account settings, dashboard (projects, skills, experience, education, certifications, social links, appearance, settings), public portfolio and project pages, uploads and file serving, all 30+ REST endpoints, database integrity, dependencies, responsive UI, accessibility, light performance. |
| Out of scope | Production deployment, real SMTP, Cloudinary/Supabase storage, non-Chromium browsers and real mobile devices (see Not tested). No changes were made to the application source. |
| Authorization | Requested by the application owner in chat on 2026-12-11; testing ran only against a local, disposable copy — no live or shared systems were touched. |
| Environment | Copy of the project from the owner's computer, run as a production build (next build && next start) in an isolated cloud workspace with a fresh embedded PGlite database. Node 22, Chromium (Playwright). Test data only: throw-away qa-* accounts and the project's own seeded demo account. |

Testing was non-destructive: no destructive payloads, no real user data accessed beyond minimal proof, no denial-of-service.

## Overall Security Risk: HIGH

| Severity | Count |
|---|---|
| CRITICAL | 0 |
| HIGH | 1 |
| MEDIUM | 5 |
| LOW | 3 |
| INFO | 0 |

## Verified Findings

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


## Automated Scan Leads (unverified unless stated)

| Severity | Title | Location | Verified |
|---|---|---|---|
| HIGH | npm: postcss (<=8.5.22) | package-lock.json | no |
| MEDIUM | Missing security header: content-security-policy | http://localhost:3000 | yes |
| MEDIUM | npm: @esbuild-kit/core-utils (*) | package-lock.json | no |
| MEDIUM | npm: @esbuild-kit/esm-loader (*) | package-lock.json | no |
| MEDIUM | npm: drizzle-kit (0.19.0 - 1.0.0-beta.1-fd8bfcc) | package-lock.json | no |
| MEDIUM | npm: esbuild (<=0.24.2) | package-lock.json | no |
| MEDIUM | npm: next (9.3.4-canary.0 - 16.3.0-preview.10) | package-lock.json | no |
| MEDIUM | Raw HTML sink (XSS risk) | src/app/[username]/page.tsx:61 | no |
| MEDIUM | TLS verification disabled | src/db/connect.ts:40 | no |
| LOW | .env file present in project | .env | no |
| LOW | Exposed secret: DB connection string with password | .env.example:5 | no |
| LOW | Weak hash algorithm (MD5/SHA1) | src/lib/storage.ts:59 | no |
| LOW | Exposed secret: DB connection string with password | tests/e2e.sh:9 | no |

## OWASP Top 10 Coverage

Mark each category Tested / Not tested in sections.json → "OWASP Coverage" if needed.

