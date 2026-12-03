---
name: frontend-doctor
description: Run a safe, evidence-backed browser QA pass on a web page for responsive overflow, JavaScript/console errors, missing accessible names, heading structure, and broken in-page references. Use when asked to test or diagnose a frontend; do not claim Lighthouse, WCAG, SEO, or full-site coverage unless those checks actually ran.
---

# FrontendDoctor

Give the application a real browser check before proposing a fix. Separate a failed test run from a page defect.

## Workflow

1. Confirm the exact public or local HTTP(S) URL and whether it is safe to load. The CLI uses a fresh browser context with no saved cookies, credentials, or authentication state.
2. Run `scripts/frontend_doctor.py <url>` to inspect the initial route at desktop, tablet, and mobile viewport sizes. It does not submit forms or click controls.
3. Review each finding against the page's intent. A missing heading, label, or anchor may be intentional only when an equivalent accessible behavior exists.
4. Reproduce confirmed defects, make the smallest fix, and rerun the same viewport matrix. Compare before/after screenshots only when the user has authorized storing those page images.
5. Run project tests and report the exact browser, viewport sizes, route scope, errors, skipped checks, and limitations.

## Safety and scope

- Only use HTTP(S); URLs containing credentials are rejected. Do not bypass sign-in, rate limits, or access controls.
- The tool does not crawl the site, submit forms, test transactions, run Lighthouse, or audit authenticated routes.
- A clean initial-route report is not a complete accessibility or security audit.
- See [references/checks.md](references/checks.md) for the exact browser checks.
