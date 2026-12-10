"""The scoreboard: every variant is the baseline with one knob changed."""

import json

from .config import ROOT, Settings
from .evaluation import run_variant

RUNS = ROOT / "reports" / "runs"

BASE = Settings()
BGE = "BAAI/bge-small-en-v1.5"
MPNET = "sentence-transformers/all-mpnet-base-v2"
GROQ = BASE.with_(generator="groq")

# (variant, group, one-line hypothesis)
RETRIEVAL = [
    (BASE.with_(name="V0"), "baseline", "Paragraph chunks, MiniLM, dense top 3, extractive answers"),
    (BASE.with_(name="V1a", chunker="fixed", chunk_words=40), "chunking", "Fixed 40-word windows"),
    (BASE.with_(name="V1b", chunker="fixed", chunk_words=40, overlap_words=10), "chunking", "Fixed 40 words + 10 overlap"),
    (BASE.with_(name="V1c", chunker="whole"), "chunking", "One chunk per document"),
    (BASE.with_(name="V2a", embedder=BGE), "embedder", "bge-small-en-v1.5 (same size as MiniLM)"),
    (BASE.with_(name="V2b", embedder=MPNET), "embedder", "all-mpnet-base-v2 (5x larger)"),
    (BASE.with_(name="V3a", retriever="bm25"), "search", "BM25 keyword search only"),
    (BASE.with_(name="V3b", retriever="hybrid"), "search", "Hybrid: dense + BM25 merged by RRF"),
    (BASE.with_(name="V4", retriever="hybrid", rerank=True), "search", "Hybrid + cross-encoder rerank"),
    (BASE.with_(name="V6", min_score=0.30), "gate", "Fixed permissive floor 0.30 (reference rule), not calibrated"),
]

GENERATION = [
    (GROQ.with_(name="V7"), "llm", "Groq gpt-oss-20b writes the answer, top 3"),
    (GROQ.with_(name="T-k1", top_k=1), "tokens", "LLM, 1 chunk of context"),
    (GROQ.with_(name="T-k5", top_k=5), "tokens", "LLM, 5 chunks of context"),
    (GROQ.with_(name="T-k8", top_k=8), "tokens", "LLM, 8 chunks of context"),
    (GROQ.with_(name="T-low", reasoning_effort="low"), "tokens", "LLM, reasoning effort low"),
    (GROQ.with_(name="T-high", reasoning_effort="high"), "tokens", "LLM, reasoning effort high (not run: free-tier daily cap)"),
    (GROQ.with_(name="T-120b", model="openai/gpt-oss-120b"), "tokens", "LLM 6x larger (gpt-oss-120b)"),
    (GROQ.with_(name="V8", context="whole_kb"), "tokens", "No retrieval: whole knowledge base in the prompt"),
]


ALL = {v.name: (v, g, h) for v, g, h in RETRIEVAL + GENERATION}


def run(names: list[str] | None = None, judge: bool = True, force: bool = False) -> None:
    RUNS.mkdir(parents=True, exist_ok=True)
    for name in names or [v.name for v, _, _ in RETRIEVAL + GENERATION]:
        variant, group, hypothesis = ALL[name]
        path = RUNS / f"{name}.json"
        if path.exists() and not force:
            print(f"{name}: kept existing run")
            continue
        print(f"{name}: {hypothesis} ...", flush=True)
        out = run_variant(variant, judge=judge and variant.generator != "extractive")
        out.update(group=group, hypothesis=hypothesis)
        path.write_text(json.dumps(out, indent=1))
        for set_name, data in out["sets"].items():
            print(f"   {set_name}: {data['summary']}", flush=True)
