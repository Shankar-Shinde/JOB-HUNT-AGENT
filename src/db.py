"""SQLite storage for jobs, scores, and application status.

Unlike the Informix project, this uses plain SQLite — fully standard,
no unverified syntax. Run `python -m src.db init` once to create the schema.
"""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from src.config import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    job_id          TEXT PRIMARY KEY,      -- stable dedup key: source + normalized title+company
    source          TEXT NOT NULL,         -- 'remotive' | 'adzuna'
    source_url      TEXT NOT NULL,
    title           TEXT NOT NULL,
    company         TEXT NOT NULL,
    location         TEXT,
    description     TEXT,
    posted_at        TEXT,
    fetched_at        TEXT NOT NULL DEFAULT (datetime('now')),
    match_score      REAL,                  -- cosine similarity, resume vs. job description
    fit_explanation  TEXT,                   -- LLM-generated reasoning
    skill_gaps       TEXT,                   -- LLM-generated, comma-separated
    status           TEXT NOT NULL DEFAULT 'new'  -- new | applied | interview | offer | rejected
);

CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs (status);
CREATE INDEX IF NOT EXISTS idx_jobs_match_score ON jobs (match_score);
"""


@contextmanager
def get_connection():
    Path(config.db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(config.db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(SCHEMA)
    print(f"Initialized database at {config.db_path}")


def upsert_job(conn, job: dict) -> bool:
    """Insert a job if its job_id doesn't already exist. Returns True if inserted (new)."""
    existing = conn.execute("SELECT 1 FROM jobs WHERE job_id = ?", (job["job_id"],)).fetchone()
    if existing:
        return False
    conn.execute(
        """
        INSERT INTO jobs (job_id, source, source_url, title, company, location, description, posted_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            job["job_id"], job["source"], job["source_url"], job["title"],
            job["company"], job.get("location", ""), job.get("description", ""),
            job.get("posted_at", ""),
        ),
    )
    return True


def update_score(conn, job_id: str, match_score: float, fit_explanation: str, skill_gaps: str) -> None:
    conn.execute(
        "UPDATE jobs SET match_score = ?, fit_explanation = ?, skill_gaps = ? WHERE job_id = ?",
        (match_score, fit_explanation, skill_gaps, job_id),
    )


def update_status(conn, job_id: str, status: str) -> None:
    valid = {"new", "applied", "interview", "offer", "rejected"}
    if status not in valid:
        raise ValueError(f"status must be one of {valid}, got {status!r}")
    conn.execute("UPDATE jobs SET status = ? WHERE job_id = ?", (status, job_id))


def get_unscored_jobs(conn) -> list[sqlite3.Row]:
    return conn.execute("SELECT * FROM jobs WHERE match_score IS NULL").fetchall()


def get_all_jobs(conn) -> list[sqlite3.Row]:
    return conn.execute("SELECT * FROM jobs ORDER BY match_score DESC NULLS LAST").fetchall()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "init":
        init_db()
    else:
        print("Usage: python -m src.db init")
