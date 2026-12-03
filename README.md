# FrontendDoctor

Run a safe single-route browser smoke audit at desktop, tablet, and mobile sizes. The CLI reports horizontal overflow, browser/console errors, missing accessible names, image alt omissions, heading count, and unresolved in-page links—without submitting forms or using a saved login session.

## Install and run

```bash
npx skills add ahmedalihussein23/frontend-doctor-skill
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium
python3 scripts/frontend_doctor.py https://example.com --output /tmp/frontend-report.json
```

For an authorized local test site, use its explicit `http://127.0.0.1:PORT` URL. Avoid passing URLs with private query data; the report removes query and fragment components.

## Examples

`examples/clean.html`, `examples/overflow.html`, and `examples/unnamed-controls.html` show the types of page structures the checks are designed to surface. They are static fixtures, not claims about a third-party site.

## Compatibility

| Target | Status |
|---|---|
| Agent Skills format | Metadata validated locally |
| skills CLI | Public Skills CLI install tested for Codex file placement; runtime behavior inside a live agent was not tested. |
| Codex / Claude Code / Cursor / Copilot / Gemini CLI | Portable instructions; individual agent runtimes not tested |
| Browser engine | Playwright Chromium; full browser integration needs Chromium installed |

## Competitive position

Gstack and newer browser-audit tools already offer broad browser QA and workflows; some include screenshots, auth support, or Lighthouse. FrontendDoctor's contribution is a deliberately small, no-login/no-form-submission, three-viewport first-route check with a privacy-reduced JSON report and explicit scope. It does not claim wider coverage or better defect detection. No matched benchmark has been run.

## Checks and limits

```bash
python3 -m unittest discover -s tests -v
python3 scripts/frontend_doctor.py https://example.com
```

Only the unit checks have run locally so far. The current execution image lacks a working Chromium binary; real browser execution remains blocked here. The GitHub Actions workflow installs Chromium and runs the integration checks, but a green run is required before the product is release-ready.

This is not a WCAG conformance report, Lighthouse run, SEO audit, full-site crawl, transaction test, or security assessment. MIT licensed.
