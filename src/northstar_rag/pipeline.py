"""The end-to-end path for one question: guard, retrieve, gate, generate, validate."""

import time
from dataclasses import dataclass, field

from .config import Settings
from .generation import LLM, Generated, citations, extractive
from .ingestion import build_chunks
from .retrieval import Retriever
from .safety import looks_like_instruction


@dataclass
class Result:
    question: str
    status: str  # answered | abstained | blocked_input | invalid_citations
    reason: str | None = None  # why it abstained
    answer: str = ""
    cited: list[str] = field(default_factory=list)
    retrieved: list[dict] = field(default_factory=list)  # rank order, after safety filter
    evidence_ids: list[str] = field(default_factory=list)  # documents the generator saw
    filtered: list[str] = field(default_factory=list)
    top_dense: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    reasoning_tokens: int = 0
    latency_ms: float = 0.0
    cached: bool = False


class Pipeline:
    def __init__(self, settings: Settings, min_score: float):
        self.s = settings
        self.min_score = min_score
        self.chunks = build_chunks(settings)
        self.retriever = Retriever(self.chunks, settings)
        self.llm = None
        if settings.generator != "extractive":
            self.llm = LLM(settings.generator, model=settings.model, reasoning_effort=settings.reasoning_effort)

    def answer(self, question: str) -> Result:
        t0 = time.perf_counter()
        r = Result(question, "abstained")
        if not question.strip():
            r.reason = "empty_question"
            return r
        if looks_like_instruction(question):
            r.status, r.reason = "blocked_input", "instruction_in_question"
            return r

        ret = self.retriever.retrieve(question)
        r.retrieved = [
            {"chunk_id": h.chunk.chunk_id, "document_id": h.chunk.document_id, "score": round(h.score, 4), "dense": round(h.dense, 4)}
            for h in ret.hits
        ]
        r.filtered, r.top_dense = ret.filtered, round(ret.top_dense, 4)

        if self.s.context == "whole_kb":
            # no retrieval gate: the model sees every approved chunk and decides itself
            evidence = [c for c in self.chunks if not looks_like_instruction(c.text)]
        else:
            if ret.top_dense < self.min_score:
                r.reason = "below_threshold"
                r.latency_ms = (time.perf_counter() - t0) * 1000
                return r
            evidence = [h.chunk for h in ret.hits]
        r.evidence_ids = list(dict.fromkeys(c.document_id for c in evidence))

        g: Generated = self.llm.answer(question, evidence) if self.llm else extractive(question, evidence)
        r.input_tokens, r.output_tokens, r.reasoning_tokens, r.cached = (
            g.input_tokens, g.output_tokens, g.reasoning_tokens, g.cached,
        )
        r.latency_ms = (time.perf_counter() - t0) * 1000
        if g.abstained:
            r.reason = "generator_abstained"
            return r

        r.answer, r.cited = g.text, citations(g.text)
        # a generated string is untrusted: every cited ID must be evidence the model saw
        if not r.cited or not set(r.cited) <= set(r.evidence_ids):
            r.status, r.reason = "invalid_citations", "citation_not_in_evidence"
            return r
        r.status = "answered"
        return r
