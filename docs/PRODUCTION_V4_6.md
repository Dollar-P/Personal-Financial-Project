# TradingUni V4.6 — production release candidate

This is a static GitHub Pages release candidate, not an already published release. The current publishing configuration (main / docs) can remain unchanged. No research experiment was rerun and no notebook, original chapter article, graph payload or mathematical model was changed.

## Release changes

- All 35 HTML documents retain their navigation and provenance links. Canonical URLs and page-specific Open Graph metadata use the existing project URL `https://dollar-p.github.io/Personal-Financial-Project/` (change `BASE` in `scripts/sync_production.py` if the deployment URL changes). The sitemap contains 34 pages; the legacy reference reader is deliberately `noindex,follow` to avoid duplicate chapter indexing, not removed. A project site cannot control origin-root robots.txt.
- Common favicon, focus indication, reduced-motion preference, focusable skip targets and larger touch controls; the shared mobile navigation closes on Escape and returns focus. The initial theme is read before stylesheet rendering on the overview pages.
- Reader language controls identify Thai as original and English as automatic translation. The reading index explicitly states the limitations. This is not a complete native English translation or a fully bilingual site.
- Performance budgets prevent the home page from regrowing into the V3 monolith; graph data must remain exclusive to Knowledge and standalone chapter HTML below 200 KB. No new backend, runtime framework, third-party service or global payload has been introduced. The full legacy reader and Knowledge graph remain relatively large; no Lighthouse claim is made.
- `scripts/sync_production.py` runs after navigation synchronization, which all four content builders invoke. Rebuilding all four yielded byte-identical website files in the authoring test.

## Validation performed in the authoring environment

- 35 pages and 34 sitemap entries; 159 real HTTP responses from a Python server under the project subpath, with byte-exact matching against files. Includes root, pages, direct local assets, and core data indexes. This verifies serving bytes, not browser navigation.
- Offline Chromium: 35 pages × 2 themes × 2 viewports (390 and 1440 CSS pixels), no flags for computed text contrast on flat backgrounds, no document-level horizontal overflow, and no uncaught JS errors. Legacy reader checked in its initial view; not all legacy routes or post-interaction states were individually scanned. Screenshots were not used to certify every section. This is not a WCAG conformance audit.
- Existing regression tests: 126 header viewport checks, 6 knowledge selections and 6 legacy mappings; Knowledge filters/search/relationships; 36 lab viewport/theme checks and 44 parameter changes; 8 model families; 13 preserved articles, 222 sections, 70 figure elements, 125 controls, 235 search entries; 2,240 graph records / 3,564 relations; 15 notebook provenance checks and 87 chart references.
- Chromium browser navigation to local HTTP URLs is blocked by administrator policy in the authoring environment. The new real HTTP browser test and CI workflow have been supplied but not executed successfully in this environment; five cross-page journeys are configured for GitHub Actions. Live deployment and Lighthouse remain pending. No claim about all browser/assistive-technology compatibility, SVG/canvas contrast or automatic-translation availability is made.

## Local release gate

From the repository root (Python and Node required):

```sh
python -m pip install -r requirements-website.txt
python -m playwright install chromium
python scripts/check_repository.py
python scripts/check_website.py
python scripts/check_textbook.py
python scripts/check_knowledge.py
python scripts/check_knowledge_navigation.py
node scripts/check_laboratory_math.cjs
python scripts/check_production.py
python scripts/check_production_browser.py
```

The last command uses real HTTP by default and creates `production-browser-report.json`. On restricted environments `--offline` is an explicitly weaker option. Existing optional regression scripts can be run with `CHROMIUM_PATH` set to the installed Chromium executable. The GitHub Actions workflow installs Chromium and runs those scripts as well as the four builders and a clean diff check. It does not deploy or alter Pages settings. Protect main with the `Website quality / release-check` job as required if branch protection is available; otherwise manually require a successful PR check before merge.

## Publishing and rollback

1. Apply the V4.6 patch to a clean V4.5.1 checkout on `website/v4.6-release`. Include hidden `.github/workflows/website-quality.yml` and `docs/.nojekyll` in the repository.
2. Push the branch and open a PR to main. Review the diff and wait for the new GitHub Actions run to pass; resolve any failures before merging. If Actions are disabled, run the local release gate instead.
3. Merge only after the checks pass. In Settings → Pages confirm the existing branch/folder is `main` / `/docs` (or keep the existing correct publishing configuration).
4. Verify the published home, Knowledge, chapter-06, a lab, legacy bookmark `/#ch6/ch6-lesson-strict`, and `sitemap.xml` at the project URL. On a real mobile device verify theme, reading preferences, source navigation and translation if desired. Run Lighthouse on representative published pages and record results separately.
5. Roll back by reverting the release merge commit. No migration or database state is involved.

## Reports

`quality_reports/v4.6-browser-offline.json` is the computed-color audit output. `quality_reports/v4.6-assets.txt` lists local HTTP and direct asset inventory results. Direct asset totals are uncompressed file bytes of references, not network transfer or page load time; lazy images may not be fetched initially. Reports are outside the published docs directory.
