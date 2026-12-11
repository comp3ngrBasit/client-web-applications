# Passive Security Scan

- Generated: 2026-12-11T16:06:05+00:00
- Source: /tmp/scansrc
- Target URL: http://localhost:3000
- Files scanned: 140

> Static and scanner findings are **unverified leads** until confirmed manually. Dynamic findings come from observed HTTP responses.

## Summary

| Severity | Count |
|---|---|
| CRITICAL | 0 |
| HIGH | 1 |
| MEDIUM | 8 |
| LOW | 4 |
| INFO | 0 |

## Findings

| # | Severity | Title | Location | OWASP / CWE | Verified |
|---|---|---|---|---|---|
| 1 | HIGH | npm: postcss (<=8.5.22) | `package-lock.json` | A06:2021 Vulnerable and Outdated Components CWE-1104 | no |
| 2 | MEDIUM | Missing security header: content-security-policy | `http://localhost:3000` | A05:2021 Security Misconfiguration CWE-693 | yes |
| 3 | MEDIUM | npm: @esbuild-kit/core-utils (*) | `package-lock.json` | A06:2021 Vulnerable and Outdated Components CWE-1104 | no |
| 4 | MEDIUM | npm: @esbuild-kit/esm-loader (*) | `package-lock.json` | A06:2021 Vulnerable and Outdated Components CWE-1104 | no |
| 5 | MEDIUM | npm: drizzle-kit (0.19.0 - 1.0.0-beta.1-fd8bfcc) | `package-lock.json` | A06:2021 Vulnerable and Outdated Components CWE-1104 | no |
| 6 | MEDIUM | npm: esbuild (<=0.24.2) | `package-lock.json` | A06:2021 Vulnerable and Outdated Components CWE-1104 | no |
| 7 | MEDIUM | npm: next (9.3.4-canary.0 - 16.3.0-preview.10) | `package-lock.json` | A06:2021 Vulnerable and Outdated Components CWE-1104 | no |
| 8 | MEDIUM | Raw HTML sink (XSS risk) | `src/app/[username]/page.tsx:61` | A03:2021 Injection (XSS) CWE-79 | no |
| 9 | MEDIUM | TLS verification disabled | `src/db/connect.ts:40` | A02:2021 Cryptographic Failures CWE-295 | no |
| 10 | LOW | .env file present in project | `.env` | A05:2021 Security Misconfiguration CWE-538 | no |
| 11 | LOW | Exposed secret: DB connection string with password | `.env.example:5` | A02:2021 Cryptographic Failures / A05 Misconfiguration CWE-798 | no |
| 12 | LOW | Weak hash algorithm (MD5/SHA1) | `src/lib/storage.ts:59` | A02:2021 Cryptographic Failures CWE-328 | no |
| 13 | LOW | Exposed secret: DB connection string with password | `tests/e2e.sh:9` | A02:2021 Cryptographic Failures / A05 Misconfiguration CWE-798 | no |

## Details

### 1. [HIGH] npm: postcss (<=8.5.22)
- Location: `package-lock.json`
- Match: `PostCSS has XSS via Unescaped </style> in its CSS Stringify Output, PostCSS: Arbitrary file read and information disclosure via attacker-controlled sourceMappingURL in CSS comments, PostCSS: incomplet`
- Fix: npm audit fix

### 2. [MEDIUM] Missing security header: content-security-policy
- Location: `http://localhost:3000`

- Fix: Add a restrictive Content-Security-Policy (default-src 'self'; object-src 'none'; frame-ancestors 'none').

### 3. [MEDIUM] npm: @esbuild-kit/core-utils (*)
- Location: `package-lock.json`
- Match: `esbuild`
- Fix: npm audit fix

### 4. [MEDIUM] npm: @esbuild-kit/esm-loader (*)
- Location: `package-lock.json`
- Match: `@esbuild-kit/core-utils`
- Fix: npm audit fix

### 5. [MEDIUM] npm: drizzle-kit (0.19.0 - 1.0.0-beta.1-fd8bfcc)
- Location: `package-lock.json`
- Match: `@esbuild-kit/esm-loader`
- Fix: npm audit fix

### 6. [MEDIUM] npm: esbuild (<=0.24.2)
- Location: `package-lock.json`
- Match: `esbuild enables any website to send any requests to the development server and read the response`
- Fix: npm audit fix

### 7. [MEDIUM] npm: next (9.3.4-canary.0 - 16.3.0-preview.10)
- Location: `package-lock.json`
- Match: `postcss`
- Fix: npm audit fix

### 8. [MEDIUM] Raw HTML sink (XSS risk)
- Location: `src/app/[username]/page.tsx` line 61
- Match: `<script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd).replace(/</g, "\\u003c") }} />`
- Fix: Review manually; see references/security-testing.md for the safe pattern.

### 9. [MEDIUM] TLS verification disabled
- Location: `src/db/connect.ts` line 40
- Match: `ssl: process.env.DATABASE_SSL === "true" ? { rejectUnauthorized: false } : undefined,`
- Fix: Review manually; see references/security-testing.md for the safe pattern.

### 10. [LOW] .env file present in project
- Location: `.env`

- Fix: Keep secrets out of the repo; add .env to .gitignore; commit only .env.example.

### 11. [LOW] Exposed secret: DB connection string with password
- Location: `.env.example` line 5
- Match: `post****(len 31)`
- Fix: Remove from source and history, rotate the credential, load from env/secret manager.

### 12. [LOW] Weak hash algorithm (MD5/SHA1)
- Location: `src/lib/storage.ts` line 59
- Match: `form.append("signature", createHash("sha1").update(toSign).digest("hex"));`
- Fix: Review manually; see references/security-testing.md for the safe pattern.

### 13. [LOW] Exposed secret: DB connection string with password
- Location: `tests/e2e.sh` line 9
- Match: `post****(len 31)`
- Fix: Remove from source and history, rotate the credential, load from env/secret manager.
