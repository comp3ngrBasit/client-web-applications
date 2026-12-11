<div align="center">

# Client Web Applications

**Production-ready websites and full-stack SaaS apps built with Next.js, TypeScript and PostgreSQL.**

![Next.js](https://img.shields.io/badge/Next.js-000000?logo=nextdotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?logo=tailwindcss&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Drizzle](https://img.shields.io/badge/Drizzle_ORM-C5F74F?logo=drizzle&logoColor=black)

</div>

Websites and web applications built for freelance client briefs (Upwork). Client names and private details are not included.

## Projects

| Project | Description | Stack |
|---|---|---|
| [`software-company-website`](./software-company-website) | Professional website for a software development business, built for an Upwork job | Next.js 16 · TypeScript · Tailwind CSS 4 · Framer Motion |
| [`customizable-portfolio`](./customizable-portfolio) | FolioCraft: a portfolio builder where users create, customize and publish their own portfolio site | Next.js 15 · TypeScript · Tailwind CSS · Drizzle ORM · PostgreSQL |

---

## Software Company Website: Upwork job

This project was built for the following Upwork job posting:

> I need a web developer to create a professional website for my software business. The site should be clean, modern, and easy to navigate, with clear sections for services, features, and contact information. I'm looking for someone who can build a polished online presence that reflects my business and helps attract potential clients. Please share examples of similar projects and your approach to designing and developing a user-friendly website.

### How the build meets the brief

- **Clean, modern design.** A dark theme with a consistent design system (colours, type and spacing). All illustrations are custom SVG, with no stock images.
- **Easy to navigate.** A sticky navbar highlights the section in view, the mobile menu works fully, and anchor links scroll smoothly.
- **Clear sections:**
  - Hero
  - About
  - Services (8 services, each with its own detail page)
  - Technology stack
  - Portfolio
  - Why choose us
  - Process
  - Testimonials
  - Contact
- **Contact information and lead capture.**
  - The contact form checks input in the browser and again on the server.
  - It has spam and rate-limit protection.
  - Inquiries go to email (Resend) or a Supabase database.
- **Built to attract clients.**
  - SEO: page metadata, Open Graph sharing previews, sitemap, robots.txt and structured data.
  - Performance: every page is pre-rendered, and the graphics are SVG instead of heavy images.
  - Accessibility: keyboard navigation and screen-reader support, with reduced-motion support for animations.

### My approach

1. **Discovery.** Understand the business, its audience and its goals.
2. **Design system.** Set colours, typography and components before building any pages.
3. **Section architecture.** Give every section one job, ordered to take a visitor from interest to inquiry.
4. **Component build.** Write modular, reusable, typed React components and keep content in data files, so the site is easy to edit.
5. **Responsive pass.** Adapt layouts for phones, tablets and desktops instead of shrinking the desktop layout.
6. **QA.** Production build, form and API tests, and browser screenshots at desktop and mobile sizes.

See [`software-company-website/README.md`](./software-company-website/README.md) for setup and deployment.

---

## Customizable Portfolio (FolioCraft)

A full-stack SaaS app that lets anyone build a professional portfolio without code, then share it at `/username`.

- **Accounts.** Registration, login, password reset and email verification. Each user's data is private to them.
- **Dashboard.** Manage your profile, projects, skills, experience, education, certifications and social links. Projects support image galleries, drag-and-drop ordering, search, duplicates and drafts.
- **Two complete themes.** Black & Yellow (dark) and White & Wood (light), each with its own typography and styling.
- **Live appearance editor.** Choose the theme, layout, accent color, fonts, and section order and visibility, with a desktop, tablet and mobile preview. Changes go live only when you publish.
- **Public portfolio and project pages.** SEO-ready, with view analytics.
- **Tested.** An 85-check end-to-end API test suite, including checks that users can't access each other's data.

See [`customizable-portfolio/README.md`](./customizable-portfolio/README.md) for setup and deployment, and the [User Guide](./customizable-portfolio/USER_GUIDE.md) for how to use every feature.
