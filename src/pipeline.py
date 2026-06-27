"""Orchestrates: fetch from sources -> dedupe -> embed -> score -> LLM explain -> store.

Usage:
    python -m src.pipeline run --query "backend engineer" --query "database engineer" --location Pune
"""
from __future__ import annotations

import click

from src.config import config
from src.db import get_connection, get_unscored_jobs, update_score, upsert_job
from src.embed import embed_text, embed_texts
from src.generate import explain_fit
from src.resume_loader import load_resume_text
from src.score import cosine_similarity
from src.sources import adzuna, remotive


def fetch_all_sources(queries: list[str], location: str) -> list[dict]:
    all_jobs: list[dict] = []
    for q in queries:
        try:
            all_jobs += [j.to_dict() for j in remotive.search(q)]
        except Exception as e:
            print(f"[remotive] search failed for {q!r}: {e}")
        try:
            all_jobs += [j.to_dict() for j in adzuna.search(q, location=location)]
        except Exception as e:
            print(f"[adzuna] search failed for {q!r}: {e}")
    return all_jobs


def ingest(jobs: list[dict]) -> int:
    """Insert new jobs, skipping ones already in the DB. Returns count of new jobs."""
    inserted = 0
    with get_connection() as conn:
        for job in jobs:
            if upsert_job(conn, job):
                inserted += 1
    return inserted


def score_unscored(resume_text: str) -> int:
    """Embed resume + all unscored jobs, compute similarity, run LLM explanation
    on the top-N by similarity. Returns count of jobs scored."""
    resume_vector = embed_text(resume_text)

    with get_connection() as conn:
        rows = get_unscored_jobs(conn)
        if not rows:
            return 0

        descriptions = [row["description"] or row["title"] for row in rows]
        job_vectors = embed_texts(descriptions)

        scored = []
        for row, vec in zip(rows, job_vectors):
            sim = cosine_similarity(resume_vector, vec)
            scored.append((row, sim))
        scored.sort(key=lambda x: x[1], reverse=True)

        for i, (row, sim) in enumerate(scored):
            fit_explanation, skill_gaps = "", ""
            if i < config.llm_explain_top_n and config.anthropic_api_key:
                try:
                    result = explain_fit(resume_text, row["title"], row["description"] or "")
                    fit_explanation = result.get("fit_summary", "")
                    skill_gaps = ", ".join(result.get("skill_gaps", []))
                except Exception as e:
                    print(f"LLM explanation failed for {row['job_id']}: {e}")
            update_score(conn, row["job_id"], sim, fit_explanation, skill_gaps)

    return len(scored)


@click.group()
def cli():
    pass


@cli.command()
@click.option("--query", "queries", multiple=True, required=True, help="Job search query (repeatable).")
@click.option("--location", default="", help="Location filter (Adzuna only).")
def run(queries: tuple[str], location: str) -> None:
    """Fetch jobs, dedupe, score against resume, store results."""
    print(f"Fetching jobs for queries: {list(queries)}")
    jobs = fetch_all_sources(list(queries), location)
    print(f"Fetched {len(jobs)} total listings (before dedup).")

    new_count = ingest(jobs)
    print(f"Inserted {new_count} new jobs (rest were already in DB).")

    print("Loading resume and scoring unscored jobs...")
    resume_text = load_resume_text()
    scored_count = score_unscored(resume_text)
    print(f"Scored {scored_count} jobs. Run `streamlit run dashboard/app.py` to view results.")


if __name__ == "__main__":
    cli()
