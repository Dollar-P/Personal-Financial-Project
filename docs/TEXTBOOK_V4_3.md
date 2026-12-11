# TradingUni V4.3 — Textbook redesign

## Reading

Start at `reading.html` or `chapter-01.html`. Each of the 13 chapters is now an independent static page with original lesson text, figures, formulas, source references and the original chapter-specific lab script. The reading shell provides chapter navigation, section links, explicit mark-as-read and a resume-section shortcut. Progress is local to the browser and reuses the legacy read-chapter key (the old reader also marks chapters based on scrolling). Search loads a chapter/section text index only when a query is entered; source-cell search remains in `textbook.html#sources` via the complete legacy reader. The Thai original and optional English machine translation remain; this release does not introduce a manually translated edition.

## Build and test

From repository root, use `python -m http.server 8000 --directory docs` and open `http://localhost:8000/reading.html`. The static output does not need Python on GitHub Pages. For regeneration only, install `beautifulsoup4` (`python -m pip install beautifulsoup4`), run `python scripts/build_textbook.py`, then `python scripts/build_research.py` if updating research notes. The complete V3 reader `docs/textbook.html` is the canonical chapter source; edit it first and regenerate. `scripts/check_website.py` validates local links/assets/JavaScript syntax and `scripts/check_textbook.py` validates chapter text/markup, routing, search entries and scoped labs. Legacy reader assets and notebooks remain unchanged. New files can be deployed alongside existing pages.

## Browser QA checklist (not yet performed)

- Desktop and narrow mobile: open all 13 chapters, check navigation, TOC anchors and layout; inspect DevTools for exceptions.
- Exercise chapter lab controls, verify plots, quiz details, code and figures. Check source links and legacy hash routes.
- Search a known keyword, switch chapters and mark/unmark a chapter. Return to contents and check resume/progress. Switch dark mode and TH/EN, including unavailable translation network.
- Verify the published GitHub Pages subpath and run Lighthouse after publishing. HTML byte sizes alone do not measure network transfer or page speed.
