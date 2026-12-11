# Customizable Portfolio (FolioCraft)

A portfolio builder. People sign up, add their projects, skills, experience, education and certifications, pick a theme, and publish their portfolio at `yourdomain.com/username`.

- **Two complete themes**: *Black & Yellow* (dark) and *White & Wood* (light). Each one has its own type, radii, shadows and accent set; it isn't the same theme with the colors inverted. The theme you pick is saved in a cookie, in localStorage and on your account.
- **Dashboard**: an overview with stats, a 14-day views chart and profile completion. It also has project management with drag-and-drop ordering, search, filters, duplicate and publish/unpublish. Skills, experience, education, certifications and social links each get an editor with a modal form and drag-to-reorder.
- **Appearance editor**: you choose theme, layout (Spotlight / Split / Minimal), grid or list projects, accent color (from a fixed set per theme), typeface pairing, section order and section visibility. A live preview shows the result at desktop, tablet or mobile width. The draft saves automatically and only goes live when you publish.
- **Public portfolio and project pages**: server-rendered for SEO, with Open Graph and Twitter tags, JSON-LD and a sitemap. They have previous/next project navigation, track views, and offer an owner-only `?preview=1` mode that includes drafts.

> **New here?** The [User Guide](./USER_GUIDE.md) explains every feature for people using FolioCraft, from creating an account to publishing and sharing a portfolio.

## Stack

Next.js 15 (App Router) · React 19 · TypeScript · Tailwind CSS · Framer Motion · Lucide · dnd-kit · **Drizzle ORM** + PostgreSQL · Zod · bcrypt

> **Why Drizzle instead of Prisma?** Prisma's engine binaries couldn't be downloaded in the environment where this was built and tested. Drizzle is a pure-TypeScript ORM with typed schemas, relations and SQL migrations, which made it possible to test every feature against a real database. The data layer sits in `src/db` and `src/lib`. Porting it to Prisma would mean rewriting the schema and queries; the UI and API contracts wouldn't change.

## Getting started

**Quickest (Windows):** double-click `start-local.bat`. It installs packages, creates a local database (embedded PostgreSQL via PGlite, nothing else to install), adds a demo account, builds the app and opens http://localhost:3000.

**Any OS, manually:**

```bash
cp .env.example .env            # DATABASE_URL="pglite:./.data/db" needs no database server
docker compose up -d            # optional: real Postgres on :5432 instead
npm install
npm run db:migrate              # applies SQL migrations in ./drizzle
npm run db:seed                 # optional: demo@foliocraft.app / Demo12345 → /demo
npm run dev                     # http://localhost:3000
```

Production: `npm run build && npm start`.

### Deploying

- **Docker (any VPS or container host):** `docker build -t foliocraft .`, then `docker run -p 3000:3000 --env-file .env -v foliocraft-uploads:/app/uploads foliocraft`. The container applies database migrations on start. Point `DATABASE_URL` at a managed PostgreSQL server and set `APP_URL` to your https domain.
- **Node host:** `npm ci && npm run build && npm run db:migrate && npm start`.
- **Vercel or another serverless host:** use managed PostgreSQL plus Cloudinary or Supabase for uploads, because there's no persistent disk.

### Email

When `SMTP_*` isn't set, verification and password-reset links are **printed to the server log**, which is fine for development. In production, set the SMTP variables to use any provider (Resend, Postmark, SES, Mailgun…).

### File storage

Uploads are checked by their actual bytes, not the file extension. Images can be JPG, PNG, WebP or GIF up to 5 MB; resumes can be PDF up to 10 MB. SVG is rejected because it can carry scripts.

| Driver | When it's used | Notes |
|---|---|---|
| Cloudinary | `CLOUDINARY_*` set | Signed server-side uploads |
| Supabase Storage | `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY` set | Bucket must be public |
| Local disk | default | Saved to `UPLOAD_DIR` and served from `/api/files/…`. Use a persistent volume. |

Serverless hosts like Vercel have no persistent disk, so use Cloudinary or Supabase there.

## Project structure

```
src/
  app/
    page.tsx                     landing page
    (auth)/…                     login, register, forgot/reset password, verify email
    dashboard/…                  overview, portfolio, projects, skills, experience, education,
                                 certifications, social, appearance, settings
    [username]/page.tsx          public portfolio
    [username]/projects/[slug]/  project detail page
    api/…                        REST endpoints (all owner-scoped)
  components/
    ui/                          design-system primitives (fields, modal, uploads, sortable…)
    dashboard/                   dashboard screens and editors
    portfolio/                   PortfolioView (shared by public pages + live preview)
    marketing/                   landing-page pieces
  db/schema.ts                   Drizzle schema (all tables + relations)
  lib/                           auth, validation, storage, portfolio queries, appearance tokens
drizzle/                         generated SQL migrations
tests/e2e.sh                     85-check end-to-end API test
```

### Data model

`users`, `sessions`, `auth_tokens`, `profiles`, `projects`, `project_images`, `skills`, `experiences`, `educations`, `certifications`, `social_links`, `portfolio_settings` (draft and published appearance, public/private), `portfolio_views`. Every content table references `users.id` with `ON DELETE CASCADE`.

After changing `src/db/schema.ts`, run `npm run db:generate` and then `npm run db:migrate`.

## Security

- Passwords are hashed with bcrypt (12 rounds). Sessions are random 256-bit tokens; only their SHA-256 hash is stored. The cookie is HttpOnly and SameSite=Lax, and it's marked Secure whenever `APP_URL` is https.
- **Every** read and write is filtered by the signed-in user's id at the query level. Guessing another user's ids returns 404. Reordering ignores ids you don't own.
- Requests that change data are also checked for a matching Origin header, on top of the SameSite cookie.
- Zod validates every input. Control characters are stripped, lengths are capped, and URLs must be http(s), which blocks `javascript:` links. React escapes everything it renders, so no user HTML is ever injected.
- Password reset tokens last one hour and verification tokens last 48 hours. Both are single-use and stored as hashes. A password reset signs out every session; a password change signs out every other device.
- Login, sign-up, password reset and upload are rate-limited. The limiter keeps its counts in memory, so swap it for Redis or Upstash if you run more than one instance (`src/lib/rate-limit.ts`).
- "Forgot password" gives the same response whether or not the account exists. Login does the same amount of work for unknown emails, so timing doesn't reveal which emails are registered.
- Portfolio views are stored as a salted daily hash of IP and user agent; raw IPs are never stored. Bots, command-line clients and the owner's own visits aren't counted, and repeat views from the same visitor within 30 minutes count once.

## Testing

With the server running (and SMTP unset so email links go to the log):

```bash
npm run build && npm start > /tmp/foliocraft.log 2>&1 &
SERVER_LOG=/tmp/foliocraft.log tests/e2e.sh http://localhost:3000
```

This covers registration, login, logout, password reset, email verification, uploads (including a disguised-file rejection), CRUD for every content type, duplicate, publish, feature, reorder, search, filter, draft versus published appearance, public/private visibility, project pages, view tracking, the sitemap, data export, account deletion, and cross-user isolation.

## Things to add next

- Rich text for project stories. They're plain text with line breaks for now, which keeps them safe.
- Cleanup of orphaned upload files after an image is replaced or deleted.
- Custom domains (listed as "Pro" on the pricing section).
