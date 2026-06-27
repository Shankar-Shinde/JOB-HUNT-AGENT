"""LLM-based fit explanation and skill-gap analysis.

Run only on the top-N candidates by embedding similarity (see config.llm_explain_top_n)
to keep API cost bounded — embeddings do the cheap first-pass filtering,
the LLM does the expensive, explainable second pass.
"""
from __future__ import annotations

import json

import anthropic

from src.config import config

SYSTEM_PROMPT = """You are a career-fit analyst. Given a resume and a job description, \
assess fit honestly — don't inflate or undersell. Respond with ONLY a JSON object, no \
preamble, no markdown fences, in this exact shape:
{"fit_summary": "<one or two sentences>", "skill_gaps": ["<gap1>", "<gap2>", ...]}
If there are no meaningful gaps, return an empty list for skill_gaps."""


def explain_fit(resume_text: str, job_title: str, job_description: str) -> dict:
    client = anthropic.Anthropic(api_key=config.anthropic_api_key)

    message = client.messages.create(
        model=config.llm_model,
        max_tokens=400,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": (
                    f"RESUME:\n{resume_text}\n\n"
                    f"JOB TITLE: {job_title}\n"
                    f"JOB DESCRIPTION:\n{job_description}"
                ),
            }
        ],
    )
    raw_text = "".join(block.text for block in message.content if block.type == "text")
    raw_text = raw_text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()

    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        return {"fit_summary": raw_text[:300], "skill_gaps": []}
