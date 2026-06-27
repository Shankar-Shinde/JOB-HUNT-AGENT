"""Shared interface for job source adapters.

Every adapter (remotive.py, adzuna.py, ...) exposes a `search(query) -> list[dict]`
function returning dicts with this shape, so the rest of the pipeline never
needs to know which source a job came from.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass
class RawJob:
    source: str            # 'remotive' | 'adzuna'
    source_url: str
    title: str
    company: str
    location: str
    description: str
    posted_at: str          # ISO date string, best-effort

    def to_dict(self) -> dict:
        d = asdict(self)
        d["job_id"] = make_job_id(self.source, self.title, self.company)
        return d


def make_job_id(source: str, title: str, company: str) -> str:
    """Stable dedup key. Normalizes whitespace/case so the same posting from
    the same source doesn't get inserted twice across pipeline runs."""
    norm = lambda s: " ".join(s.lower().split())
    return f"{source}:{norm(company)}:{norm(title)}"
