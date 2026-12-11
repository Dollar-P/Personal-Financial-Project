# TradingUni Research Textbook V3 Bilingual

**Edition:** V3 · 7 November 2026  
**Primary format:** single-file offline HTML (English machine translation requires internet)

## Start reading

Open **`TradingUni_Research_Textbook_V3_Bilingual.html`** in Chrome, Edge, Firefox, or Safari. Choose a chapter in the left menu, use the right-side in-chapter table of contents, and search with `Ctrl+K`.

The `TH` button displays the original Thai/English research text. The `EN` reader translates the site interface and selected English annotations offline; full automated translation of Thai explanations uses Google Translate and an internet connection. It is not a complete human-translated edition.

## Revised chapters

01. Understanding TradingUni
02. Trade Events to Market Facts
03. Market Axes & Behavioral Features
04. Geometry & Hypothesis Testing
05. Microstructure & Adaptive Windows
06. Discrete Market Climate & Models
07. Continuous Market Climate
08. Machine Learning Targets & Experiments
09. Regime-Based Trading Baseline
10. All for One · Data & State Engines
11. All for One · Signals, Execution & Analytics
12. All for One · Experiments & Walk-Forward
13. What Did TradingUni Actually Teach Us?

## Retained V2.2 research reference

The V2.2 Bilingual book provided the site shell and source/reference infrastructure. V3 **replaces its Chapter 1–13 articles** with the newly revised chapter packages. It retains the Portfolio Mode, Research Journey, Feature Encyclopedia, Models & Algorithms, Workflow Explorer, Experiments & Evidence, Mathematics Reference, Reproducibility Audit, and Source Browser.

The original V2.2 `source-json`, `charts-json`, and `arch-contract-json` blocks were checked for exact character-level preservation. No experiments were newly computed for this release.

## Contents of complete ZIP

- `TradingUni_Research_Textbook_V3_Bilingual.html`: full book; can be used alone.
- `chapters/`: 13 standalone Preview files and 13 Embeds, plus chapter readmes when provided.
- `source_archives/`: original V2.2 Bilingual HTML and all 13 source chapter ZIP packages.
- `tools/rebuild_v3.py`: optional deterministic merge script for future revisions (`pip install beautifulsoup4` first). The script writes to a new `rebuilt_v3/` folder.
- `V3_Quality_Report.json`: anchor/image/content audit.
- `V3_Browser_Test_Report.json`, `V3_Additional_Test_Report.json`: interaction tests.
- `CHANGELOG_V3.md`: a concise publication record.

## Validation

- All 13 revised chapter pages loaded in Chromium and their per-chapter navigation rendered.
- The first load shows only the home page; navigation and deep links work.
- Theme toggle, search, English/Thai reader controls, and source-browser navigation were tested.
- No JavaScript page errors remained in the smoke tests.
- 67 new chapter images have been decoded and verified; representative data-image rendering tests passed in Chromium.
- No duplicated element IDs or unresolved local hash links were found in the structural audit.
- Chapter 8 routing compatibility and Chapter 12 right-side table of contents were adapted to the V2.2 reader.
- V2.2 deep links were remapped to corresponding new chapter sections, rather than leaving links pointing to removed sections.

## Research integrity

The text documents research and recorded historical results; images are preserved from the author’s revised chapters and archived evidence. This release is a publishing integration, **not a fresh rerun or a new claim of out-of-sample profitability**.

## Build

From the extracted ZIP at its root, run `python tools/rebuild_v3.py` with Beautiful Soup installed. The build script expects `source_archives/` to be present.
