# V4.2 Research experience

- 6 research notes, 16 curated evidence items and 15 notebook sources.
- Every evidence item links to original reader source cells. The source list also points to GitHub notebooks.
- Two archived notebook charts and one chart of recorded overlapping climate failure counts. No new market results were generated.
- The index has keyword, research area and evidence-status filters. The notes have contents navigation, limitations, conclusions and explicitly proposed next experiments.
- Home and Experiments link to the notes. Original textbook, source data, and notebook files are unchanged.

Preview: `python -m http.server 8000 --directory docs`, open `/research.html`.

Build: `python scripts/build_research.py` after editing `research_content/studies.json`.

Validation: `python scripts/check_repository.py` and `python scripts/check_website.py`. Browser QA remains pending.
