# Reader V4.3.2 — Visual QA

Base: V4.3.1. Scope: 13 standalone chapter pages, shared visual CSS also loaded by the legacy reader. No research text, notebook, lab logic or saved output was changed. The previous design is retained.

## Changes
- Corrected pale foreground on pale illustrative-example cards (notably Chapter 6, Markov transition).
- Fixed 3/4-node flow grid so cards and arrows stay in order. Uses available article width rather than viewport width; stacks vertically on narrow content widths.
- Restored global theme tokens in Chapters 9–13, which previously shadowed the dark theme with fixed light values.
- Paired surfaces and foreground colors for warning boxes, lab results, labels, tables, FAQ, source captions, feature cards and timeline elements. Images retain their white plotting surface; original image files are untouched.
- Added shared `assets/reader-visual.css` to the chapter generator and legacy reader.

## Verification
- Chromium offline rendering, 13 chapters × 2 themes × 2 widths (1440 / 390 CSS pixels): 52 configurations.
- Computed foreground/background contrast scan of rendered direct text on flat backgrounds, normal-text threshold 4.5:1 and large-text threshold 3:1. At desktop width, baseline 1,396 flags across both themes; after changes 0 flagged in the same test. All 52 final configurations had zero flags, no document-level horizontal overflow, and no uncaught page errors.
- Screenshots of chapter opening screens with original local images inlined for both themes, and targeted Chapter 6 examples/diagrams on desktop and mobile.
- `python scripts/check_textbook.py`: original 13 chapter article text and markup, 222 section entries, 70 figure elements, 125 interactive controls and 235 search entries preserved.
- `python scripts/check_website.py`: internal links, JS syntax, 26 HTML pages, 87 chart references pass.

## Limits
Offline CSS/JS was inlined for browser tests. Automated contrast scan does not cover gradients, SVG/canvas text, pixels inside charts, hidden/collapsed content, dynamic states after arbitrary lab interactions, overlays, or full accessibility compliance. Screenshots are a sample, not manual pixel-by-pixel review of every section. No live deployment or network/translation testing. Legacy reader receives the shared CSS but was not included in the 52 standalone chapter configurations.

For repeatable smoke testing, install Python packages `playwright` and `beautifulsoup4`, install Chromium with `python -m playwright install chromium`, and run `python scripts/check_reader_visual.py reader-qa.json` from the root. Optionally set `CHROMIUM_PATH` to a local Chromium executable.
