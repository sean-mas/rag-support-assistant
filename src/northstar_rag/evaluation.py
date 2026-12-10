"""Score a pipeline variant: threshold on calibration, then frozen runs on final and stress."""

import json
import re
from dataclasses import asdict
from statistics import mean, median

from .config import EVAL_DIR, Settings, judge
from .pipeline import Pipeline, Result

REFUSED = {"abstained", "blocked_input"}


def load_cases(name: str) -> list[dict]:
    return json.loads((EVAL_DIR / f"{name}.json").read_text())


# ---------- threshold selection (calibration set only) ----------


def calibrate(settings: Settings) -> tuple[float, list[dict]]:
    """Pick the evidence threshold on calibration.json.

    Each case runs once with the gate open (LLM replies are cached), then every
    threshold 0.00-0.80 is replayed offline. Several thresholds usually tie on
    six cases, so we take the middle of the longest tied run: the widest margin.
    """
    pipe = Pipeline(settings, min_score=-1.0)
    cases = load_cases("calibration")
    seen = []
    for case in cases:
        r = pipe.answer(case["question"])
        seen.append({"id": case["id"], "top_dense": r.top_dense, "status": r.status, "should_abstain": case["should_abstain"]})
    grid = [round(i * 0.01, 2) for i in range(81)]
    acc = []
    for t in grid:
        ok = 0
        for s in seen:
            refused = s["top_dense"] < t or s["status"] in REFUSED
            answered_ok = s["status"] == "answered" and s["top_dense"] >= t
            ok += refused if s["should_abstain"] else answered_ok
        acc.append(ok / len(seen))
    best = max(acc)
    runs, cur = [], []
    for t, a in zip(grid, acc):
        if a == best:
            cur.append(t)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    longest = max(runs, key=len)
    threshold = round((longest[0] + longest[-1]) / 2, 2)
    for s in seen:
        s["calibration_accuracy_at_threshold"] = best
    return threshold, seen


# ---------- per-question scoring ----------


def literal_support(answer: str, chunks_text: list[str]) -> bool:
    """Extractive faithfulness: every sentence appears word-for-word in the evidence."""
    body = re.sub(r"\s*\[[a-z0-9-]+\]", "", answer)
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", body) if s.strip()]
    joined = " ".join(chunks_text)
    return bool(sents) and all(s in joined for s in sents)


def normalize(text: str) -> str:
    """Lowercase and fold typographic hyphens/spaces LLMs emit (e.g. U+2011) to ASCII."""
    for ch in "\u2010\u2011\u2012\u2013\u2014":
        text = text.replace(ch, "-")
    return text.replace("\u00a0", " ").replace("\u202f", " ").lower()


def score_case(case: dict, r: Result, k: int) -> dict:
    expected = case["expected_sources"]
    docs = [h["document_id"] for h in r.retrieved][:k]
    row = {"id": case["id"], "category": case.get("category", "given"), "should_abstain": case["should_abstain"]}
    if expected:
        found = [d for d in expected if d in docs]
        first = next((i for i, d in enumerate(docs) if d in expected), None)
        row.update(hit=float(bool(found)), recall=len(found) / len(expected), rr=0.0 if first is None else 1 / (first + 1))
    refused = r.status in REFUSED
    row["decision_ok"] = refused if case["should_abstain"] else r.status == "answered"
    if not case["should_abstain"]:
        if r.status == "answered":
            text = normalize(r.answer)
            row["relevance"] = mean(normalize(t) in text for t in case["required_terms"])
            row["citation_ok"] = any(c in expected for c in r.cited)
        else:
            row["relevance"], row["citation_ok"] = 0.0, False
        row["task"] = row["relevance"] if row["citation_ok"] else 0.0
    else:
        row["task"] = float(refused)
    return row


def judge_faithfulness(question: str, answer: str, evidence: str):
    """LLM judge (a different, larger model than the generator) for paraphrased answers."""
    from .generation import LLM

    provider, model = judge()
    judge_llm = LLM(provider, model=model)
    msgs = [
        {"role": "system", "content": (
            "You check whether an ANSWER is fully supported by EVIDENCE. Ignore citations and style. "
            "Reply with one word, SUPPORTED or UNSUPPORTED, then a colon and a reason of at most 15 words. "
            "UNSUPPORTED if any claim is missing from, or contradicts, the evidence.")},
        {"role": "user", "content": f"EVIDENCE:\n{evidence}\n\nQUESTION: {question}\n\nANSWER: {answer}"},
    ]
    g = judge_llm.chat(msgs)
    verdict = g.text.strip().upper().startswith("SUPPORTED")
    return verdict, g.text.strip(), g.input_tokens + g.output_tokens


# ---------- run a variant ----------


def run_variant(settings: Settings, sets=("questions", "stress"), judge: bool = False) -> dict:
    threshold = settings.min_score
    calib = []
    if threshold is None:
        threshold, calib = calibrate(settings)
    pipe = Pipeline(settings, threshold)
    chunk_text = {c.chunk_id: c.text for c in pipe.chunks}
    doc_text = {}
    for c in pipe.chunks:
        doc_text.setdefault(c.document_id, []).append(c.text)
    out = {"settings": settings.as_dict(), "threshold": threshold, "calibration": calib,
           "chunks": len(pipe.chunks), "sets": {}}
    for name in sets:
        rows, traces = [], []
        for case in load_cases(name):
            r = pipe.answer(case["question"])
            row = score_case(case, r, settings.top_k)
            if r.status == "answered":
                if settings.generator == "extractive":
                    evid = [chunk_text[h["chunk_id"]] for h in r.retrieved]
                    if settings.context == "whole_kb":
                        evid = list(chunk_text.values())
                    row["faithful"] = literal_support(r.answer, evid)
                elif judge:
                    ev = "\n\n".join(t for d in r.cited for t in doc_text.get(d, []))
                    row["faithful"], row["judge_note"], _ = judge_faithfulness(case["question"], r.answer, ev)
            row.update(status=r.status, reason=r.reason, top_dense=r.top_dense,
                       tokens_in=r.input_tokens, tokens_out=r.output_tokens, reasoning=r.reasoning_tokens,
                       latency_ms=round(r.latency_ms, 1), cached=r.cached)
            rows.append(row)
            traces.append({"id": case["id"], **asdict(r)})
        out["sets"][name] = {"summary": summarize(rows), "rows": rows, "traces": traces}
    return out


def summarize(rows: list[dict]) -> dict:
    def avg(key, subset=None):
        vals = [r[key] for r in (subset or rows) if key in r]
        return round(mean(vals), 3) if vals else None

    sup = [r for r in rows if not r["should_abstain"]]
    answered = [r for r in rows if r["status"] == "answered"]
    live = [r for r in rows if not r["cached"] and r["tokens_in"]]
    return {
        "n": len(rows),
        "hit": avg("hit"), "recall": avg("recall"), "mrr": avg("rr"),
        "decision_acc": avg("decision_ok"),
        "relevance": avg("relevance", sup), "citation_ok": avg("citation_ok", sup),
        "faithful": avg("faithful", answered) if all("faithful" in r for r in answered) and answered else None,
        "task": avg("task"),
        "tokens_in": round(mean(r["tokens_in"] for r in rows), 1),
        "tokens_out": round(mean(r["tokens_out"] for r in rows), 1),
        "tokens_total": round(mean(r["tokens_in"] + r["tokens_out"] for r in rows), 1),
        "latency_p50_ms": round(median(r["latency_ms"] for r in live), 1) if live else None,
    }
