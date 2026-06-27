"""Central configuration, loaded from environment variables (.env)."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    # Adzuna
    adzuna_app_id: str = os.getenv("ADZUNA_APP_ID", "")
    adzuna_app_key: str = os.getenv("ADZUNA_APP_KEY", "")
    adzuna_country: str = os.getenv("ADZUNA_COUNTRY", "in")

    # LLM
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "claude-sonnet-4-6")

    # Embeddings
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

    # Pipeline
    match_score_threshold: float = float(os.getenv("MATCH_SCORE_THRESHOLD", "0.35"))
    llm_explain_top_n: int = int(os.getenv("LLM_EXPLAIN_TOP_N", "15"))

    # Paths
    db_path: str = os.getenv("DB_PATH", "data/jobhunt.db")
    resume_path: str = os.getenv("RESUME_PATH", "data/resume/resume.pdf")


config = Config()
