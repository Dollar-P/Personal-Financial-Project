# TradingUni V4.3.1 — Reader redesign

The 13 standalone chapters now use a shared reading-first editorial system. The dark green hero blocks, heavy rounded panels and redundant in-article navigation are replaced by a plain page, consistent section hierarchy, subtle borders, and a compact toolbar. The original chapter articles are unchanged except for the existing link rewrites and visibility handling from V4.3. Original lab styles, calculations, figures, notebooks and source outputs are retained.

- Menu: collapse the chapter rail on desktop; open it as a drawer on mobile.
- Outline: open the chapter's complete section list, including Chapter 2's feature map.
- Aa: choose text size and reading width. Focus: remove both navigation rails. Preferences are stored locally.
- Enlarge figure: open an original figure with fit-to-window or actual-size display. Original chapter zoom dialogs remain supported.
- Search, theme, language, mark-as-read and resume continue to use the existing mechanisms. English translation is still the optional machine-translation workflow, not a new translation.
- `textbook.html` now uses coordinated reference chrome and a New textbook link. Its original hash router, code, chapter markup and provenance payloads remain intact; it is still the canonical source and legacy reference browser.

## Regenerate / validate

```sh
python scripts/build_textbook.py
python scripts/check_textbook.py
python scripts/check_website.py
python -m http.server 8000 --directory docs
```

Open `http://localhost:8000/chapter-02.html`. The generated files can be served directly by GitHub Pages. No new framework or server-side dependency has been added.

## Test scope

Static integrity checks passed. Chromium was launched successfully but navigation to localhost was denied by the environment (ERR_BLOCKED_BY_ADMINISTRATOR). An offline browser test used the generated HTML, inline copies of its local CSS/JS and selected original images. All 13 chapters initialized without page exceptions and had no document-level horizontal overflow at 390px and 1440px. Focus mode, text size, outline dialog and figure zoom were exercised. This is not HTTP/deployment QA; cross-page storage, external translation, real asset requests, the full source-browser interactions and every individual original lab still need verification on a normal browser. No market experiments were rerun.
