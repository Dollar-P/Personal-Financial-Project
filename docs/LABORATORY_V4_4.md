# TradingUni V4.4 — Interactive Laboratory

Phase 4 adds a browsable collection of eight independent, source-linked teaching experiments. Each follows a predict → change → observe → understand structure. The controls recalculate metrics, SVG figures and inspectable tables directly in the browser. The experiments require no APIs, uploaded data, packages or backend at runtime. All data are deterministic and synthetic; the labs are not reproductions of notebook outcomes or verified market strategies.

| Experiment | Model | Related chapter |
|---|---|---|
| Trade events | OHLC, VWAP, signed notional | 2 |
| Behavioral features | Trailing empirical rank | 3 |
| Temporal alignment | Original and intended forward windows | 4 |
| Market geometry | 2D PCA via covariance eigenvectors | 7 |
| Triple barrier | Sampled first-touch labels | 8 |
| Regime strategy | Synthetic predeclared long/flat decisions and entry gate | 9 |
| Walk-forward | Train-only selection, fixed baseline, invalid hindsight oracle | 12 |
| Execution costs | Gross/net compounded equity and turnover costs | 11 |

## Preview, update, maintain

From the repository root, run `python -m http.server 8000 --directory docs` and open `http://localhost:8000/playground.html`. The V4.4 patch overlays V4.3.2 at repository root. All eight lab pages are generated and checked in; GitHub Pages configuration does not change.

- `laboratory_content/labs.json`: editorial questions, methodology, caveats and chapter links.
- `scripts/build_laboratory.py`: generates the collection and individual pages from metadata.
- `docs/assets/lab-math.js`: deterministic pure functions, independently testable in Node.
- `docs/assets/laboratory.js` and `laboratory.css`: controls, plots, tables and shared workbench styling.

After changes, regenerate and run:

```bash
python scripts/build_laboratory.py
python scripts/check_website.py
node scripts/check_laboratory_math.cjs
python scripts/check_textbook.py
python scripts/check_repository.py
# Optional browser QA (requires Playwright, BeautifulSoup and Chromium)
python scripts/check_laboratory_browser.py
```

For a different Chromium installation set `CHROMIUM_PATH` to its executable path. Optionally supply a directory argument to save screenshots.

## Release validation and limits

- Static routes/assets/JS: 34 pages, all 13 chapters and 87 legacy chart references checked.
- Pure model tests: eight experiment families, including all allowed forward windows, PCA covariance/eigenvalue invariants, barrier first-touch logic, gating, train-only selection and transaction costs.
- Chromium: 9 new/updated pages × 2 themes × 2 viewport widths (1440/390), 44 input changes, eight resets, collection filters, computed-data disclosure. No uncaught JS errors, page-level horizontal overflow or low-contrast flat-background visible text detected in these states.
- Browser harness embeds local assets into each page; it does not test HTTP navigation, the deployed site, all possible parameter combinations or chart accessibility compliance. Screenshots are offline browser renders. Mobile tables intentionally scroll independently.
- Existing chapter and legacy reader files and notebook contents are unchanged from V4.3.2. This phase adds English teaching labs; original Thai reader and translation mechanisms are unchanged. Historical market research was not rerun. Live deployment remains a separate step.
