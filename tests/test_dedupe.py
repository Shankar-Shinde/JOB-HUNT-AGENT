"""Unit tests for job dedup key generation — pure logic, no external deps,
so these should always be green without any API keys or DB set up."""
from src.sources.base import RawJob, make_job_id


def test_same_job_same_id():
    id1 = make_job_id("remotive", "Backend Engineer", "Acme Corp")
    id2 = make_job_id("remotive", "backend engineer", "ACME CORP")
    assert id1 == id2


def test_whitespace_normalized():
    id1 = make_job_id("adzuna", "  Senior   Backend  Engineer ", "Acme")
    id2 = make_job_id("adzuna", "Senior Backend Engineer", "Acme")
    assert id1 == id2


def test_different_sources_different_id():
    id1 = make_job_id("remotive", "Backend Engineer", "Acme")
    id2 = make_job_id("adzuna", "Backend Engineer", "Acme")
    assert id1 != id2


def test_different_companies_different_id():
    id1 = make_job_id("remotive", "Backend Engineer", "Acme")
    id2 = make_job_id("remotive", "Backend Engineer", "Globex")
    assert id1 != id2


def test_raw_job_to_dict_includes_job_id():
    job = RawJob(
        source="remotive", source_url="http://x", title="Engineer",
        company="Acme", location="Remote", description="desc", posted_at="2026-01-01",
    )
    d = job.to_dict()
    assert d["job_id"] == "remotive:acme:engineer"
    assert d["title"] == "Engineer"
