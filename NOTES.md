# Notes

- **What broke:** `normalize_city` missed mixed-case aliases (`Bangalore`, `Delhi`, `Gurgaon`, `Navi Mumbai`); `min_years` took `nums[-1]` instead of the smallest number, dropping `"0-2 yrs"` and `"1-3 years"` jobs; `dedupe` was case-sensitive.
- **What changed:** Fixed case/whitespace normalization in `normalize_city` and `dedupe` (using normalized cities), switched `min_years` to `min(...)`, added `search(...)` sorted newest first in `jobfeed/feed.py`, and exposed `GET /jobs` in `app.py` plus `tests/test_search.py`, `requirements.txt`, and `pyproject.toml`.
- **What I threw away:** Skipped the frontend track in favor of the backend API, dropped URL-keyed deduplication (normalized `(company, title, city)` already handles `?utm_source=feed` duplicates), and left `tests/test_feed.py` untouched.
