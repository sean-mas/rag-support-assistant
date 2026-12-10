"""Embed, index and search chunks: dense (Qdrant), keyword (BM25), hybrid, rerank."""

import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from .config import MINILM, MINILM_REVISION, RERANKER, Settings
from .ingestion import Chunk
from .safety import looks_like_instruction

STOPWORDS = set(
    "a an and are as at be by can do does for from how i if in is it my of on or "
    "our should so that the this to was what when where which who will with you your".split()
)


def tokens(text: str) -> list[str]:
    return [w.removesuffix("s") for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS]


# ---------- embedders ----------


class HashEmbedder:
    """Deterministic bag-of-words hashing. Test stand-in only, never for reported results."""

    name = "hash"
    dim = 256

    def encode(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for row, text in enumerate(texts):
            for tok in tokens(text):
                out[row, int(hashlib.md5(tok.encode()).hexdigest(), 16) % self.dim] += 1
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.where(norms == 0, 1, norms)


class STEmbedder:
    def __init__(self, name: str):
        from sentence_transformers import SentenceTransformer

        revision = MINILM_REVISION if name == MINILM else None
        self.name = name
        self.model = SentenceTransformer(name, revision=revision, device="cpu")
        self.dim = self.model.get_sentence_embedding_dimension()

    def encode(self, texts: list[str]) -> np.ndarray:
        return self.model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)


@lru_cache(maxsize=4)
def get_embedder(name: str):
    return HashEmbedder() if name == "hash" else STEmbedder(name)


@lru_cache(maxsize=1)
def get_reranker():
    from sentence_transformers import CrossEncoder

    return CrossEncoder(RERANKER, device="cpu")


# ---------- BM25 ----------


class BM25:
    """Okapi BM25 over chunk text: shared words score, rare words count more."""

    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.docs = [Counter(tokens(d)) for d in docs]
        self.lens = [sum(c.values()) for c in self.docs]
        self.avg = sum(self.lens) / len(self.lens)
        df = Counter(t for c in self.docs for t in c)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.k1, self.b = k1, b

    def scores(self, query: str) -> list[float]:
        q = tokens(query)
        out = []
        for c, length in zip(self.docs, self.lens):
            s = 0.0
            for t in q:
                f = c.get(t, 0)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * length / self.avg))
            out.append(s)
        return out


# ---------- index + retriever ----------


@dataclass
class Hit:
    chunk: Chunk
    score: float  # score of the ranking stage that placed it (cosine, BM25, RRF or reranker)
    dense: float  # cosine similarity to the question, used by the evidence gate


@dataclass
class Retrieval:
    hits: list[Hit]  # final top-k after safety filtering
    filtered: list[str]  # chunk IDs dropped as embedded instructions
    top_dense: float  # best cosine among the final hits (the evidence-gate input)


class Retriever:
    def __init__(self, chunks: list[Chunk], settings: Settings):
        self.settings = settings
        self.chunks = chunks
        self.embedder = get_embedder(settings.embedder)
        vectors = self.embedder.encode([c.embed_text for c in chunks])
        # Qdrant local mode in memory: a real vector database, rebuilt on every run
        self.db = QdrantClient(":memory:")
        self.db.create_collection("kb", vectors_config=VectorParams(size=vectors.shape[1], distance=Distance.COSINE))
        self.db.upsert(
            "kb",
            points=[
                PointStruct(id=i, vector=v.tolist(), payload={"chunk_id": c.chunk_id, "document_id": c.document_id})
                for i, (c, v) in enumerate(zip(chunks, vectors))
            ],
        )
        self.bm25 = BM25([c.text for c in chunks])

    def _dense_all(self, qvec: np.ndarray) -> dict[int, float]:
        res = self.db.query_points("kb", query=qvec.tolist(), limit=len(self.chunks)).points
        return {p.id: float(p.score) for p in res}

    def retrieve(self, question: str) -> Retrieval:
        s = self.settings
        qvec = self.embedder.encode([question])[0]
        dense = self._dense_all(qvec)
        n = min(s.candidates, len(self.chunks))
        dense_rank = sorted(dense, key=dense.get, reverse=True)
        if s.retriever == "dense":
            ranked = [(i, dense[i]) for i in dense_rank[:n]]
        else:
            bm = self.bm25.scores(question)
            bm_rank = sorted(range(len(bm)), key=lambda i: bm[i], reverse=True)
            if s.retriever == "bm25":
                ranked = [(i, bm[i]) for i in bm_rank[:n] if bm[i] > 0]
            elif s.retriever == "hybrid":
                # Reciprocal Rank Fusion: ranks, not scores, so the two scales never mix
                rrf: Counter = Counter()
                for ranking in (dense_rank[:n], [i for i in bm_rank[:n] if bm[i] > 0]):
                    for r, i in enumerate(ranking):
                        rrf[i] += 1 / (60 + r + 1)
                ranked = rrf.most_common(n)
            else:
                raise ValueError(f"Unknown retriever {s.retriever!r}")

        kept, filtered = [], []
        for i, score in ranked:
            c = self.chunks[i]
            (filtered if looks_like_instruction(c.text) else kept).append((i, score))
        # log a safety event only for chunks that would otherwise have reached the prompt
        top_ids = [i for i, _ in ranked[: s.top_k]]
        filtered_ids = [self.chunks[i].chunk_id for i, _ in filtered if i in top_ids]

        if s.rerank and kept:
            pairs = [(question, self.chunks[i].embed_text) for i, _ in kept]
            scores = get_reranker().predict(pairs)
            kept = sorted(zip([i for i, _ in kept], map(float, scores)), key=lambda x: x[1], reverse=True)

        hits = [Hit(self.chunks[i], score, dense[i]) for i, score in kept[: s.top_k]]
        top = max((h.dense for h in hits), default=0.0)
        return Retrieval(hits, filtered_ids, top)
