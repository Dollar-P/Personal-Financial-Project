# V4.5 — Research Knowledge System

Open `knowledge.html` from Archive, Home, Research or Experiments. The explorer indexes the existing Reader and editorial content; it is not a new empirical investigation. Its static data script is loaded only on the Knowledge page. There is no backend, account, external API or market-data upload.

## Coverage

- 6 research questions and 16 curated findings (some overlap with the ledger).
- 399 feature catalog entries, 7 hypotheses, 12 case studies, 37 ledger evidence records.
- 13 chapters, 8 synthetic teaching labs, 15 notebooks, 1,727 Reader cells (1,703 original mapped cells plus 24 curated setup cells).
- 2,240 records and 3,564 typed directed relationships. Counts include distinct catalog records, not independent empirical findings.

## Relationship semantics

- `contains finding`, `examines hypothesis`, `lists notebook`, `links to chapter`, `documented in chapter`: explicit research note or textbook structure.
- `mentions condition feature` / `mentions outcome feature`: exact unique feature identifier in a Chapter 4 hypothesis condition or outcome. Ambiguous names or unlisted identifiers are not mapped.
- `cites source cell`: explicit citation from the catalog, note, or hypothesis annotation. Hypothesis original zero-based cell numbers are mapped to curated one-based indices.
- `catalogued in notebook` and `belongs to notebook`: metadata membership, not proof of dependency.
- `teaches chapter concept`: educational association only, not empirical evidence.

Shared-source discovery matches exact cell IDs, including references of a research question's contained findings. It does not indicate agreement, causality, verified feature lineage, or predictive success. No edge is inferred merely from a similar title or feature name. H1–H6 retain their outcome-window caveat; H7 remains a retrospective sanity check. Feature descriptions and ledger text preserve the existing bilingual source wording. New UI text is English. The full evidence gallery stays in the legacy reader, not a separate graph entity type.

## Regenerate and test

```bash
python -m pip install beautifulsoup4
python scripts/build_knowledge.py
python scripts/check_knowledge.py
python scripts/check_website.py
```

Optional offline visual and interaction QA requires Playwright and Chromium (set `CHROMIUM_PATH` for a system binary):

```bash
python -m pip install playwright
python scripts/check_knowledge_browser.py
```

Preview the committed site via `python -m http.server 8000 --directory docs` then visit `http://localhost:8000/knowledge.html`. The source links depend on the existing Reader hash router. The data is ~1.3 MB uncompressed, isolated to the Knowledge page; results and relationship groups render in batches. Every selected node has a shareable hash URL. Graph display is a local grouped neighborhood, not a force-directed whole-graph rendering.

Offline Chromium checks covered combined filters, empty states, pagination, relation selection, exact shared citations and contrast/overflow at 390 and 1440 pixels in both themes. Source paths were statically checked against HTML and the embedded source catalog. HTTP navigation, real browser history across multiple pages, complete accessibility auditing and live deployment remain unverified. Historical market experiments were not rerun.
