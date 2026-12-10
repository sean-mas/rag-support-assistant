"""One frozen settings object per pipeline variant.

Every experiment on the scoreboard is a `Settings` with one knob changed.
"""

import os
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
KB_DIR = ROOT / "data" / "knowledge_base"
EVAL_DIR = ROOT / "data" / "evaluation"
STORAGE = ROOT / "storage"

load_dotenv(ROOT / ".env")

MINILM = "sentence-transformers/all-MiniLM-L6-v2"
MINILM_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
RERANKER = "cross-encoder/ms-marco-MiniLM-L6-v2"


@dataclass(frozen=True)
class Settings:
    name: str = "V0"
    # ingestion
    chunker: str = "paragraph"  # paragraph | fixed | whole
    chunk_words: int = 40
    overlap_words: int = 0
    # retrieval
    embedder: str = MINILM  # or "hash" for fast offline tests
    retriever: str = "dense"  # dense | bm25 | hybrid
    rerank: bool = False
    candidates: int = 20
    top_k: int = 3
    min_score: float | None = None  # None = choose on calibration.json
    # generation
    generator: str = "extractive"  # extractive | groq
    context: str = "retrieved"  # retrieved | whole_kb
    model: str | None = None  # None = provider default from .env
    reasoning_effort: str | None = None  # groq gpt-oss only: low | medium | high

    def with_(self, **changes) -> "Settings":
        return replace(self, **changes)

    def as_dict(self) -> dict:
        return asdict(self)


def provider_model(provider: str) -> str:
    defaults = {"groq": "openai/gpt-oss-20b"}
    return os.getenv(f"{provider.upper()}_MODEL") or defaults[provider]


def provider_key(provider: str) -> str | None:
    return os.getenv(f"{provider.upper()}_API_KEY") or None


def judge() -> tuple[str, str]:
    """Faithfulness judge: a larger model than the default generator."""
    return os.getenv("JUDGE_PROVIDER") or "groq", os.getenv("JUDGE_MODEL") or "openai/gpt-oss-120b"
