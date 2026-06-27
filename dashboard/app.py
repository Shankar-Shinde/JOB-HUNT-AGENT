"""Kanban-style job application tracker.

Run with: streamlit run dashboard/app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from src.db import get_all_jobs, get_connection, update_status

STATUSES = ["new", "applied", "interview", "offer", "rejected"]
STATUS_LABELS = {
    "new": "New",
    "applied": "Applied",
    "interview": "Interview",
    "offer": "Offer",
    "rejected": "Rejected",
}

st.set_page_config(page_title="Job Hunt Tracker", layout="wide")

st.markdown(
    """
    <style>
    .job-card {
        border: 1px solid #2A2D34;
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 10px;
        background-color: #181A1F;
    }
    .job-title { font-weight: 600; font-size: 15px; margin-bottom: 2px; }
    .job-company { color: #9AA0A6; font-size: 13px; margin-bottom: 6px; }
    .job-score { font-size: 12px; font-weight: 600; }
    .job-gaps { font-size: 12px; color: #C9A35C; margin-top: 6px; }
    .source-tag {
        font-size: 10px; padding: 2px 6px; border-radius: 4px;
        background-color: #2A2D34; color: #9AA0A6; margin-right: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Job Hunt Tracker")
st.caption("Sourced via Remotive and Adzuna · Ranked by resume similarity + LLM fit analysis")

with get_connection() as conn:
    rows = get_all_jobs(conn)

if not rows:
    st.info("No jobs yet. Run `python -m src.pipeline run --query \"...\"` first.")
    st.stop()

df = pd.DataFrame([dict(r) for r in rows])

min_score = st.slider("Minimum match score", 0.0, 1.0, 0.0, 0.05)
df = df[df["match_score"].fillna(0) >= min_score]

cols = st.columns(len(STATUSES))

for col, status in zip(cols, STATUSES):
    with col:
        subset = df[df["status"] == status]
        st.subheader(f"{STATUS_LABELS[status]} ({len(subset)})")

        for _, job in subset.iterrows():
            score_pct = f"{(job['match_score'] or 0) * 100:.0f}%"
            gaps_html = (
                f"<div class='job-gaps'>Gaps: {job['skill_gaps']}</div>"
                if job.get("skill_gaps") else ""
            )
            st.markdown(
                f"""
                <div class="job-card">
                    <span class="source-tag">{job['source']}</span>
                    <div class="job-title">{job['title']}</div>
                    <div class="job-company">{job['company']} — {job['location']}</div>
                    <div class="job-score">Match: {score_pct}</div>
                    {gaps_html}
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.expander("Details"):
                if job.get("fit_explanation"):
                    st.write(job["fit_explanation"])
                st.markdown(f"[View posting]({job['source_url']})")

                new_status = st.selectbox(
                    "Status", STATUSES, index=STATUSES.index(job["status"]),
                    key=f"status_{job['job_id']}",
                )
                if new_status != job["status"]:
                    with get_connection() as conn:
                        update_status(conn, job["job_id"], new_status)
                    st.rerun()

st.divider()
st.caption(
    "Jobs by Adzuna · adzuna.com — Remote jobs via Remotive · remotive.com. "
    "This dashboard is for personal use only."
)
