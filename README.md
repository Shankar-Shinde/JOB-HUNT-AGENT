# job-hunt-agent

An agentic pipeline that searches multiple job boards, scores each listing against your resume using embeddings + LLM reasoning, and tracks applications through a local dashboard.

## Why this exists

Most "job search tools" are just filtered RSS feeds. This is closer to an agent: it doesn't just match keywords, it embeds your resume and each job description, ranks by semantic similarity, then asks an LLM to explain *why* a job is or isn't a good fit — including skill gaps — so the ranking is explainable, not a black-box score.

## Sources (ToS-compliant only)

This project deliberately avoids scraping LinkedIn, Naukri, or Indeed — scraping those sites violates their Terms of Service and risks getting your own accounts flagged, which is the opposite of what you want while job hunting. Instead it uses official public APIs:

- **[Remotive](https://remotive.com/api-documentation)** — free public API for remote jobs. *Their terms require attribution back to Remotive and prohibit redistributing listings to third-party platforms — this project only displays jobs to you, locally, which is the intended personal use case, and the dashboard credits Remotive as the source.*
- **[Adzuna](https://developer.adzuna.com/)** — free tier with registration (app_id + app_key), broader/non-remote-only coverage, supports India (`in`) among other countries. Adzuna's terms permit personal, non-commercial display with a "Jobs by Adzuna" attribution — included in the dashboard footer.

Adding a new source means writing one small adapter (see `src/sources/`) — the rest of the pipeline (embedding, scoring, storage, dashboard) is source-agnostic.

## Architecture

```
                 SOURCING (run daily, e.g. via cron)
   Remotive API  ─┐
                   ├─>  normalize_job()  ─>  dedupe  ─>  jobs table (SQLite)
   Adzuna API    ─┘

                 MATCHING (run after each sourcing pass)
   your resume (text)
         |
         v
   embed.py  ──>  resume vector
                       |
   each new job  ──>  embed.py  ──>  job vector  ──>  cosine similarity score
                       |
                       v
              top-N by similarity  ──>  LLM pass (generate.py)
                       |
                       v
         match_score + fit_explanation + skill_gaps  ──>  jobs table

                 TRACKING (dashboard)
   Streamlit app reads jobs table  ──>  Kanban view: New / Applied / Interview / Offer / Rejected
   status updates write back to SQLite
```

## Project layout

```
job-hunt-agent/
├── README.md
├── requirements.txt
├── .env.example
├── src/
│   ├── config.py
│   ├── db.py                     # SQLite schema + helpers
│   ├── sources/
│   │   ├── base.py                # shared Job dataclass + adapter interface
│   │   ├── remotive.py
│   │   └── adzuna.py
│   ├── embed.py                   # resume/job embedding (local model)
│   ├── score.py                    # similarity scoring
│   ├── generate.py                 # LLM fit explanation + skill-gap analysis
│   ├── pipeline.py                  # orchestrates: fetch -> dedupe -> score -> store
│   └── resume_loader.py             # extract text from your resume PDF/docx
├── dashboard/
│   └── app.py                       # Streamlit Kanban dashboard
├── scripts/
│   └── run_daily.sh
├── data/
│   └── resume/                       # put your resume here
└── tests/
    └── test_dedupe.py
```

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in Adzuna app_id/app_key, Anthropic key
```

Put your resume (PDF or .txt) in `data/resume/resume.pdf`.

Initialize the database:

```bash
python -m src.db init
```

Run the pipeline:

```bash
python -m src.pipeline run --query "backend engineer" --query "database engineer"
```

Launch the dashboard:

```bash
streamlit run dashboard/app.py
```

## Status

- [x] Source adapters (Remotive, Adzuna)
- [x] Dedup logic (by normalized title+company, with tests)
- [x] Resume + job embedding, cosine similarity scoring
- [x] LLM fit explanation with skill-gap reasoning
- [x] SQLite storage with status tracking
- [x] Streamlit Kanban dashboard
- [ ] Scheduled run wired to a notifier (email/Telegram) — stretch goal
- [ ] Additional source adapters (stretch goal)

## Attribution & compliance notes

- Remotive: jobs are sourced via their public API per documented terms; this is a personal-use local tool, not a redistribution platform.
- Adzuna: displayed jobs are labeled "Jobs by Adzuna" in the dashboard per their attribution requirement.
- This project does not scrape any site that prohibits scraping in its robots.txt or Terms of Service.

## License

MIT
