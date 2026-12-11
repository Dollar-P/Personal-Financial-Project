# TradingUni V4 — publishing and maintenance

## Preview locally

From the repository root:

```bash
python -m http.server 8000 --directory docs
```

Open http://localhost:8000/ in your browser. The site is static and has no npm/build/backend requirement. Keep all of `docs/`, including `.nojekyll`, `assets/`, and the JSON provenance files. For a clean offline experience use the Thai reader; the original English translation service requires internet access.

## Publish using GitHub Pages

1. Start from the current repository; create a `website/v4-redesign` branch. Copy the supplied changed files over it, retaining the entire `docs/assets/` directory.
2. Preview and run `python scripts/check_repository.py` and `python scripts/check_website.py`. If Node.js is installed, the latter also checks JavaScript syntax.
3. Manually test all six new navigation pages, the original reader, search, source cell expansion, chart zoom, language switching, and chapter labs on desktop/mobile.
4. Commit and push the branch. Review the diff, then merge into the Pages publishing branch. In Settings → Pages, keep the existing source, typically `main` and `/docs`. Do not overwrite the live site until reviewed.
5. Verify the published URL and a legacy bookmark such as `/#ch8/ch8-lesson-barrier`. The root redirects recognized old reader hashes to `textbook.html` using JavaScript.

## Architecture

- `index.html`, `research.html`, `reading.html`, `experiments.html`, `playground.html`, `archive.html`: V4 overview pages.
- `assets/site.css`, `assets/site.js`: shared theme, navigation and new simulation.
- `textbook.html`: original V3 reader markup and original data, with a link back to the lab home.
- `assets/reader/`: externalized original CSS and executable JavaScript, loaded in original order.
- `assets/figures/`: deduplicated original image bytes with content-hash filenames. Source and chart metadata remain inline in the reader, not loaded on the home page.

The new overview pages are English; the original reader keeps its Thai and existing machine-translation option. Native bilingual pages, per-chapter data loading, and conversion to a framework are future changes, not part of this migration. All original notebook content stays unchanged. The new simulation is an illustrative single-observation path; it is not a market-data backtest.

## Checks and limitations

The supplied static check verifies local page links, reader route targets, local image references, the 13 chapters and original catalog pages, and JavaScript syntax if Node is available. The notebook provenance check passed. Browser navigation in the authoring environment was blocked by administrator policy, so browser-level QA and Lighthouse remain required. This is not a deployment or independent reproduction of the research.

## Rollback

Revert the V4 merge commit in the publishing branch if needed. Keep the prior Git history; no notebooks need to be replaced to deploy the site.

## V4.2 — Research experience

Six static research notes (`research-01.html` through `research-06.html`) now accompany the searchable collection. Home and Experiments link directly to the notes, while `research.html#study-01` through `#study-06` remain valid. Evidence links use the original reader's `#sources/<notebook-key>/<one-based curated cell>` route, with the zero-based original cell index printed beside it.

Editorial content lives in `research_content/studies.json`. After reviewing any edits against the notebook and reader, run `python scripts/build_research.py`, then `python scripts/check_website.py`. The generated HTML is committed and does not require a server-side build. Research filtering is progressive enhancement: all notes are visible without JavaScript. The existing reader, notebook outputs and data are unchanged. The notes are in English; native Thai versions remain future work.

The Phase 2 static checks and a mock-DOM search/filter/reset test passed. Chromium did not complete a browser smoke test in the authoring environment; visual, mobile and browser-level interaction checks remain pending. Full historical market experiments were not run.

## V4.3 textbook

`reading.html` is the new chapter index; `chapter-01.html` through `chapter-13.html` are standalone reading pages. Keep the original `textbook.html` and all assets for legacy routes and source provenance. See [Textbook V4.3](TEXTBOOK_V4_3.md) for regeneration and the pending browser QA checklist. No deployment settings change is required.

## V4.3.1 — Reader redesign

See [Reader V4.3.1](READER_V4_3_1.md). The standalone chapter reader now has a shared editorial design and optional focus/reading controls. The legacy reference browser retains its route logic and data with coordinated styling. Regenerate chapters with `python scripts/build_textbook.py`; no deployment changes are required. Offline Chromium smoke testing passed as described in the release notes, but local HTTP navigation and live deployment were not verified.

## V4.4 — Interactive Laboratory

The Playground now links to eight independent synthetic experiments. See [Laboratory V4.4](LABORATORY_V4_4.md) for model definitions, release checks and regeneration instructions. No deployment configuration changes are necessary. The existing reader, source evidence and notebooks remain unchanged. Before publishing, test the local HTTP preview and the live GitHub Pages URL, including navigation to chapter anchors.

## V4.5 — Research Knowledge System

`knowledge.html` adds a source-grounded explorer with typed relations, feature lookup, hypothesis navigation, ledger evidence, and source-cell links. See [Knowledge V4.5](KNOWLEDGE_V4_5.md) for semantics, regeneration and testing. No publishing configuration change is required. The Reader, notebooks and Laboratory remain unchanged. Run the local preview before deploying.

## V4.5.1 — Knowledge navigation integration

All 35 pages now offer an explicit Knowledge entry point. The shared header contains seven links, standalone chapters have a sidebar link and a record-specific link in their metadata, and the legacy reference reader includes a route-aware Knowledge sidebar link. Research notes, findings, and laboratories link to their exact indexed records. The graph payload, chapter articles, and notebooks are unchanged. The four content builders call `scripts/sync_knowledge_navigation.py` after generation, and the synchronizer is idempotent. Run `python scripts/check_knowledge_navigation.py` and `python scripts/check_website.py` before publishing. Optional Chromium regression: `python scripts/check_knowledge_navigation_browser.py`. Offline rendering checks passed for 126 shared-header configurations, six representative Knowledge deep-link selections, six legacy route mappings, and the existing 52 chapter visual configurations. HTTP navigation and live deployment remain unverified.

## V4.6 — Production quality release candidate

See [V4.6 production checklist](PRODUCTION_V4_6.md) for the current release gate, results, HTTP versus offline limitations, and deployment/rollback instructions. All seven global navigation destinations remain connected. The `Website quality` workflow is a pre-merge validation workflow only, not an automatic deployment. Earlier phase-specific QA notes above are historical; use the V4.6 checklist for current status.
