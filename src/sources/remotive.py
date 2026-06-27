"""Remotive API adapter.

Docs: https://remotive.com/api-documentation (moved from remotive.io to
remotive.com — use the .com endpoint).

⚠️ FIELD NAMES NOT LIVE-VERIFIED: I could not fetch a live API response
to confirm exact JSON field names (network access to remotive.com is
blocked from my environment). The field names below (job_type,
publication_date, candidate_required_location, company_name, url) are
based on Remotive's publicly documented API reference. Run this once
and print a raw response (`print(jobs[0])`) to confirm field names match
before relying on it — adjust the `_parse_job` mapping if any differ.

Terms compliance: Remotive's API terms require attribution and prohibit
redistributing their listings to other job-board/aggregator platforms.
This project only displays jobs to you personally in a local dashboard —
not a public redistribution — and credits Remotive as the source.
"""
from __future__ import annotations

import requests

from src.sources.base import RawJob

BASE_URL = "https://remotive.com/api/remote-jobs"


def search(query: str, limit: int = 50) -> list[RawJob]:
    """Search Remotive for remote jobs matching `query`."""
    params = {"search": query, "limit": limit}
    resp = requests.get(BASE_URL, params=params, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    jobs = data.get("jobs", [])
    return [_parse_job(j) for j in jobs]


def _parse_job(j: dict) -> RawJob:
    return RawJob(
        source="remotive",
        source_url=j.get("url", ""),
        title=j.get("title", ""),
        company=j.get("company_name", ""),
        location=j.get("candidate_required_location", "Remote"),
        description=j.get("description", ""),
        posted_at=j.get("publication_date", ""),
    )
