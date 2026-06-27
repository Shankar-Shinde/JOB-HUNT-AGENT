# Before you push this to GitHub — please verify

Most of this repo is fully verified and tested:
- `tests/test_dedupe.py` — 5/5 passing, pure logic, no external deps
- `src/db.py` — smoke-tested end-to-end (init, insert, dedup, score, status update) — works correctly
- `src/score.py` — cosine similarity logic verified against known vectors
- Adzuna field names (`title`, `description`, `created`, `redirect_url`,
  `company.display_name`, `location.display_name`) are confirmed from
  Adzuna's official API documentation example response.

Two things I could **not** fully verify because my environment can't
reach these live endpoints:

1. **`src/sources/remotive.py`** — field names (`company_name`,
   `candidate_required_location`, `publication_date`, `url`) are based
   on Remotive's public API documentation, but I couldn't fetch a live
   response to confirm them. Before relying on this, run:
   ```python
   from src.sources import remotive
   jobs = remotive.search("backend engineer")
   print(jobs[0])
   ```
   and check the printed object's source_url/title/company look right.
   If Remotive changed field names, only `_parse_job()` needs updating.

2. **Adzuna India coverage** — I confirmed the API and field names, but
   haven't confirmed how much India-specific listing volume Adzuna has
   relative to other countries. Worth checking after your first real
   run — if volume is low, consider adding `ADZUNA_COUNTRY=gb` or `us`
   as a supplementary source, or look into other India-specific job
   board APIs (e.g. check if Naukri/Indeed offer an official partner
   API — do NOT scrape them directly, that violates their ToS).

Also double check before publishing:
- Don't commit your real `.env` (already gitignored) or your resume PDF
  (also gitignored) — both contain personal data.
- The dashboard attribution footer should stay intact per Remotive/Adzuna
  terms if you ever deploy this somewhere others can see it.

Delete this file once you've checked the above.
