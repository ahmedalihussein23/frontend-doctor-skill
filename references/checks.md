# FrontendDoctor checks

The Playwright CLI loads one URL in a fresh context at 1440×900, 768×1024, and 390×844. It records page exceptions and console errors, horizontal overflow, H1 count, unnamed buttons/links/inputs, images with missing alt attributes, unresolved same-page fragment links, document title, and basic reduced-motion media-query availability. Findings are heuristic prompts, not WCAG conformance results.

It does not click controls or submit forms, crawl links, log in, inspect server source, measure Core Web Vitals, compare visual screenshots automatically, audit color contrast, or assess every possible route/state. Do not upload screenshots containing user data without permission.
