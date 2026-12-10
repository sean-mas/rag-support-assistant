"""Turn reports/runs/*.json into Markdown tables and charts."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .config import ROOT  # noqa: E402
from .evaluation import load_cases, score_case, summarize  # noqa: E402
from .pipeline import Result  # noqa: E402
from .experiments import ALL, RUNS  # noqa: E402

IMG = ROOT / "docs" / "images"
RED, INK, GREY = "#e4002b", "#111111", "#9a9a9a"
plt.rcParams.update({"font.family": "sans-serif", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

# Decision rule for the token economy, fixed before the LLM runs finished:
# a change that costs more tokens is worth it only if it buys at least
# 1 task-score point per +10% tokens on the combined final + stress questions.
POINTS_PER_10PCT = 1.0

# Hypothetical paid prices, USD per 1M tokens (input, output). Source: Groq
# Supported Models docs, https://console.groq.com/docs/models, read 2026-12-10.
# This project runs on the free tier; prices show what the same runs would cost.
PRICES = {"openai/gpt-oss-20b": (0.17, 0.36), "openai/gpt-oss-120b": (0.33, 0.71)}


def rescore(run: dict) -> dict:
    """Re-apply the current rubric to saved traces (no model calls), keep judge and token fields."""
    for set_name, data in run["sets"].items():
        cases = {c["id"]: c for c in load_cases(set_name)}
        traces = {t["id"]: t for t in data["traces"]}
        new_rows = []
        for old in data["rows"]:
            t = dict(traces[old["id"]])
            t.pop("id")
            fresh = score_case(cases[old["id"]], Result(**t), run["settings"]["top_k"])
            new_rows.append({**old, **fresh})
        data["rows"] = new_rows
        data["summary"] = summarize(new_rows)
    return run


SHORT = {
    "V0": "baseline: paragraphs, MiniLM, dense, no LLM", "V1a": "fixed 40-word chunks", "V1b": "fixed 40 + 10 overlap",
    "V1c": "whole-document chunks", "V2a": "bge-small embedder", "V2b": "mpnet embedder (5x larger)",
    "V3a": "BM25 keyword search", "V3b": "hybrid dense + BM25", "V4": "hybrid + reranker", "V6": "fixed 0.30 threshold",
    "V7": "Groq LLM answers, top 3", "T-k1": "LLM, 1 chunk", "T-k5": "LLM, 5 chunks", "T-k8": "LLM, 8 chunks",
    "T-low": "LLM, low reasoning effort", "T-high": "LLM, high reasoning effort", "T-120b": "LLM, 120b model",
    "V8": "LLM, whole KB, no retrieval",
}


def load() -> dict[str, dict]:
    runs = {}
    for name in ALL:
        p = RUNS / f"{name}.json"
        if p.exists():
            runs[name] = rescore(json.loads(p.read_text()))
    return runs


def combined(run: dict, key: str) -> float | None:
    """Question-weighted mean over final + stress."""
    tot, n = 0.0, 0
    for s in run["sets"].values():
        rows = s["rows"]
        vals = [r[key] for r in rows if key in r and r[key] is not None]
        if not vals:
            continue
        tot += sum(vals)
        n += len(vals)
    return tot / n if n else None


def tokens_per_q(run: dict) -> float:
    rows = [r for s in run["sets"].values() for r in s["rows"]]
    return sum(r["tokens_in"] + r["tokens_out"] for r in rows) / len(rows)


def fmt(v, d=2):
    return "–" if v is None else f"{v:.{d}f}"


def scoreboard_md(runs: dict) -> str:
    head = ("| Ver. | Change | Thresh. | Final hit@3 | Final MRR | Final decision | Final task | "
            "Stress hit@3 | Stress MRR | Stress decision | Stress task | Faithful | Tokens / q |\n"
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n")
    lines = []
    for name, run in runs.items():
        q, st = run["sets"]["questions"]["summary"], run["sets"]["stress"]["summary"]
        thr = "none" if run["settings"]["context"] == "whole_kb" else fmt(run["threshold"])
        lines.append(
            f"| {name} | {run['hypothesis']} | {thr} | {fmt(q['hit'])} | {fmt(q['mrr'])} | {fmt(q['decision_acc'])} | "
            f"**{fmt(q['task'])}** | {fmt(st['hit'])} | {fmt(st['mrr'])} | {fmt(st['decision_acc'])} | **{fmt(st['task'])}** | "
            f"{fmt(combined(run, 'faithful'))} | {tokens_per_q(run):,.0f} |")
    return head + "\n".join(lines) + "\n"


def run_usd(run: dict) -> float | None:
    """Dollars per 1,000 questions at Groq's paid list price for this run's model."""
    if run["settings"]["generator"] != "groq":
        return None
    price = PRICES.get(run["settings"].get("model") or "openai/gpt-oss-20b")
    rows = [r for s in run["sets"].values() for r in s["rows"]]
    a_in = sum(r["tokens_in"] for r in rows) / len(rows)
    a_out = sum(r["tokens_out"] for r in rows) / len(rows)
    return None if not price else (a_in * price[0] + a_out * price[1]) / 1e6 * 1000


def economy_rows(runs: dict, base: str = "V7") -> list[dict]:
    if base not in runs:
        return []
    b_tok, b_task = tokens_per_q(runs[base]), combined(runs[base], "task")
    out = []
    for name, run in runs.items():
        if run["settings"]["generator"] == "extractive":
            continue
        tok, task = tokens_per_q(run), combined(run, "task")
        rows = [r for s in run["sets"].values() for r in s["rows"]]
        d_task = (task - b_task) * 100
        # Same model: tokens are the cost. Different model: tokens are priced
        # differently, so the cost change is measured in dollars instead.
        b_usd = run_usd(runs[base])
        usd = run_usd(run)
        same_model = (run["settings"].get("model") or "") == (runs[base]["settings"].get("model") or "")
        d_tok = (tok / b_tok - 1) * 100
        d_cost = d_tok if same_model or not (usd and b_usd) else (usd / b_usd - 1) * 100
        ratio = None if abs(d_cost) < 0.5 else d_task / d_cost * 10
        unit = "tokens" if same_model else "$"
        if name == base:
            verdict = "baseline"
        elif d_cost < 0 and d_task >= 0:
            verdict = "keep: cheaper and no worse"
        elif d_cost < 0:
            verdict = f"saves {unit}, loses {-d_task:.1f} pts"
        elif d_task <= 0:
            verdict = f"costs more {unit}, scores lower"
        elif ratio is not None and ratio >= POINTS_PER_10PCT:
            verdict = "worth it"
        else:
            verdict = "not worth it"
        out.append({
            "d_cost": d_cost,
            "usd_per_1k": usd,
            "name": name, "hypothesis": run["hypothesis"], "tokens": tok,
            "in": sum(r["tokens_in"] for r in rows) / len(rows), "out": sum(r["tokens_out"] for r in rows) / len(rows),
            "reasoning": sum(r["reasoning"] for r in rows) / len(rows),
            "task": task, "faithful": combined(run, "faithful"), "d_tok": d_tok, "d_task": d_task,
            "ratio": ratio, "verdict": verdict,
        })
    return out


def economy_md(rows: list[dict]) -> str:
    head = ("| Ver. | Change | Input tok. | Output tok. (reasoning) | Total / q | Δ tokens | Task score | Δ task (pts) | "
            "Δ cost | Pts per +10% cost | $ per 1,000 q (paid tier) | Faithful (judge) | Verdict |\n|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|\n")
    return head + "\n".join(
        f"| {r['name']} | {r['hypothesis']} | {r['in']:,.0f} | {r['out']:,.0f} ({r['reasoning']:,.0f}) | {r['tokens']:,.0f} | "
        f"{r['d_tok']:+.0f}% | {r['task']:.3f} | {r['d_task']:+.1f} | {r['d_cost']:+.0f}% | {fmt(r['ratio'], 1)} | {"–" if r['usd_per_1k'] is None else f"${r['usd_per_1k']:.3f}"} | {fmt(r['faithful'])} | {r['verdict']} |"
        for r in rows) + "\n"


def chart_scoreboard(runs: dict) -> Path:
    names = list(runs)
    fig, ax = plt.subplots(figsize=(9, 0.42 * len(names) + 1.2))
    for i, n in enumerate(names):
        q = runs[n]["sets"]["questions"]["summary"]["task"]
        s = runs[n]["sets"]["stress"]["summary"]["task"]
        ax.plot([s, q], [i, i], color=GREY, lw=2, zorder=1)
        ax.scatter([q], [i], color=INK, s=40, zorder=2, label="final (16, given)" if i == 0 else None)
        ax.scatter([s], [i], color=RED, s=40, zorder=2, label="stress (32, mine)" if i == 0 else None)
    ax.set_yticks(range(len(names)), [f"{n}  {SHORT.get(n, runs[n]['hypothesis'][:38])}" for n in names], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0.5, 1.0)
    ax.set_xlabel("Task score: share of questions handled right")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False)
    fig.tight_layout()
    path = IMG / "scoreboard.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def chart_economy(runs: dict, rows: list[dict]) -> Path:
    fig, ax = plt.subplots(figsize=(8, 5))
    for r in rows:
        c = RED if r["name"] == "V7" else INK
        ax.scatter(r["tokens"], r["task"], color=c, s=50, zorder=2)
        below = r["name"] == "T-low"
        ax.annotate(r["name"], (r["tokens"], r["task"]), xytext=(6, -14 if below else 4), textcoords="offset points", fontsize=10)
    if "V0" in runs:
        v0 = combined(runs["V0"], "task")
        ax.axhline(v0, color=GREY, ls="--", lw=1)
        ax.text(ax.get_xlim()[0], v0, "  no LLM (V0), 0 tokens", va="bottom", color=GREY, fontsize=9)
    ax.set_xscale("log")
    ax.set_xlabel("Tokens per question (input + output, log scale)")
    ax.set_ylabel("Task score, final + stress (48 questions)")
    fig.tight_layout()
    path = IMG / "token_economy.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def chart_projection(runs: dict) -> Path | None:
    if "V7" not in runs or "V8" not in runs:
        return None
    rag, whole = tokens_per_q(runs["V7"]), tokens_per_q(runs["V8"])
    rows = [r for s in runs["V8"]["sets"].values() for r in s["rows"] if r["tokens_in"]]
    kb_in = sum(r["tokens_in"] for r in rows) / len(rows)
    rag_rows = [r for s in runs["V7"]["sets"].values() for r in s["rows"] if r["tokens_in"]]
    rag_in = sum(r["tokens_in"] for r in rag_rows) / len(rag_rows)
    overhead = rag_in - 3 * (kb_in / 22)  # prompt minus ~3 average chunks
    per_doc = (kb_in - overhead) / 10
    sizes = [10, 30, 100, 300, 1000, 3000, 10000, 20000]
    paste = [overhead + per_doc * n for n in sizes]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(sizes, paste, color=INK, lw=2, label="paste the whole knowledge base")
    ax.plot(sizes, [rag_in] * len(sizes), color=RED, lw=2, label="RAG, top 3 chunks")
    ax.axhline(131072, color=GREY, ls=":", lw=1)
    ax.text(10, 131072, " 131k context window (gpt-oss-20b)", va="bottom", color=GREY, fontsize=9)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Documents in the knowledge base (log)")
    ax.set_ylabel("Input tokens per question (log)")
    ax.text(12, rag_in * 1.6, f"measured at 10 docs: {kb_in:,.0f} vs {rag_in:,.0f} input tokens", fontsize=9, color=GREY)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    path = IMG / "token_projection.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def per_question_md(run: dict, set_name: str) -> str:
    head = ("| ID | Category | Expected | Retrieved (rank order) | Top cosine | Status | Relevance | Cites expected | Faithful | Tokens |\n"
            "|---|---|---|---|---:|---|---:|---|---|---:|\n")
    cases = {c["id"]: c for c in json.loads((ROOT / "data" / "evaluation" / f"{set_name}.json").read_text())}
    traces = {t["id"]: t for t in run["sets"][set_name]["traces"]}
    out = []
    for r in run["sets"][set_name]["rows"]:
        t = traces[r["id"]]
        exp = ", ".join(cases[r["id"]]["expected_sources"]) or "– (abstain)"
        ret = ", ".join(h["document_id"] for h in t["retrieved"]) or "–"
        status = r["status"] + (f" ({r['reason']})" if r["reason"] else "")
        yn = {True: "yes", False: "no", None: "n/a"}
        out.append(
            f"| {r['id']} | {r['category']} | {exp} | {ret} | {r['top_dense']:.3f} | {status} | "
            f"{fmt(r.get('relevance'))} | {yn[r.get('citation_ok')]} | {yn[r.get('faithful')]} | {r['tokens_in'] + r['tokens_out']} |")
    return head + "\n".join(out) + "\n"


def render_template(text: str, runs: dict, econ: list[dict]) -> str:
    """Fill {{...}} placeholders so the report never holds a hand-typed number.

    {{scoreboard}} {{economy}} {{table:V7:questions}} {{num:V7:stress:task}}
    {{num:V7:threshold}} {{econ:T-k5:d_tok}}
    """
    import re

    by_name = {r["name"]: r for r in econ}

    def sub(m):
        parts = m.group(1).split(":")
        kind = parts[0]
        if kind == "scoreboard":
            return scoreboard_md(runs)
        if kind == "economy":
            return economy_md(econ)
        if kind == "table":
            return per_question_md(runs[parts[1]], parts[2])
        if kind == "num":
            run = runs.get(parts[1])
            if run is None:
                return "(not run)"
            if parts[2] == "threshold":
                return f"{run['threshold']:.2f}"
            if parts[2] == "combined":
                v = combined(run, parts[3])
            else:
                v = run["sets"][parts[2]]["summary"][parts[3]]
            return fmt(v, 0 if parts[3].startswith("tokens") else 2)
        if kind == "econ":
            r = by_name.get(parts[1])
            if r is None:
                return "(not run)"
            v = r[parts[2]]
            if parts[2] in ("d_tok", "d_cost"):
                return f"{v:+.0f}%"
            if parts[2] in ("d_task", "ratio"):
                return "–" if v is None else f"{v:+.1f}"
            if parts[2] == "usd_per_1k":
                return "–" if v is None else f"${v:.3f}"
            if parts[2] in ("tokens", "in", "out", "reasoning"):
                return f"{v:,.0f}"
            return fmt(v)
        raise KeyError(m.group(1))

    return re.sub(r"\{\{([^}]+)\}\}", sub, text)


def write_all() -> list[Path]:
    IMG.mkdir(parents=True, exist_ok=True)
    runs = load()
    econ = economy_rows(runs)
    written = []
    sb = ROOT / "reports" / "scoreboard.md"
    sb.write_text("# Scoreboard\n\nGenerated by `uv run rag report` from `reports/runs/`. Task score: share of questions "
                  "handled right (a cited answer containing the key facts, or a correct refusal).\n\n" + scoreboard_md(runs)
                  + ("\n## Token economy (relative to V7)\n\n" + economy_md(econ) if econ else ""))
    written.append(sb)
    for name in ("V0", "V7"):
        if name in runs:
            p = ROOT / "reports" / f"per_question_{name}.md"
            p.write_text(f"# Per-question results: {name}\n\n{runs[name]['hypothesis']}\n\n## Final questions\n\n"
                         + per_question_md(runs[name], "questions") + "\n## Stress questions\n\n" + per_question_md(runs[name], "stress"))
            written.append(p)
    tpl = ROOT / "docs" / "evaluation_report.template.md"
    if tpl.exists():
        out = ROOT / "reports" / "evaluation_report.md"
        out.write_text(render_template(tpl.read_text(), runs, econ))
        written.append(out)
    written.append(chart_scoreboard(runs))
    if econ:
        written.append(chart_economy(runs, econ))
    proj = chart_projection(runs)
    if proj:
        written.append(proj)
    return written
