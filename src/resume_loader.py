"""Extract plain text from a resume file (PDF or .txt) for embedding."""
from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader

from src.config import config


def load_resume_text(path: str | None = None) -> str:
    resume_path = Path(path or config.resume_path)
    if not resume_path.exists():
        raise FileNotFoundError(
            f"Resume not found at {resume_path}. Put your resume there or set RESUME_PATH in .env."
        )

    if resume_path.suffix.lower() == ".pdf":
        reader = PdfReader(str(resume_path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return resume_path.read_text(encoding="utf-8", errors="ignore")
