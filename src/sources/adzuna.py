"""Adzuna API adapter.

Docs: https://developer.adzuna.com/
Endpoint shape and field names below are confirmed from Adzuna's official
docs example response (results[].title, .description, .created,
.redirect_url, .company.display_name, .location.display_name).

Requires free registration at https://developer.adzuna.com/ for an
app_id and app_key.

Terms compliance: Adzuna permits personal/non-commercial display of
listings provided attribution is shown ("Jobs by Adzuna" with a link
back) — the dashboard includes this attribution.
"""
from __future__ import annotations

import requests

from src.config import config
from src.sources.base import RawJob

BASE_URL = "https://api.adzuna.com/v1/api/jobs/{country}/search/1"


def search(query: str, location: str = "", results_per_page: int = 50) -> list[RawJob]:
    """Search Adzuna for jobs matching `query`, optionally filtered by location."""
    if not config.adzuna_app_id or not config.adzuna_app_key:
        raise RuntimeError(
            "ADZUNA_APP_ID / ADZUNA_APP_KEY not set. Register free at "
            "https://developer.adzuna.com/ and add them to .env"
        )

    url = BASE_URL.format(country=config.adzuna_country)
    params = {
        "app_id": config.adzuna_app_id,
        "app_key": config.adzuna_app_key,
        "what": query,
        "where": location,
        "results_per_page": results_per_page,
        "content-type": "application/json",
    }
    resp = requests.get(url, params=params, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    results = data.get("results", [])
    return [_parse_job(j) for j in results]


def _parse_job(j: dict) -> RawJob:
    return RawJob(
        source="adzuna",
        source_url=j.get("redirect_url", ""),
        title=j.get("title", ""),
        company=j.get("company", {}).get("display_name", ""),
        location=j.get("location", {}).get("display_name", ""),
        description=j.get("description", ""),
        posted_at=j.get("created", ""),
    )
