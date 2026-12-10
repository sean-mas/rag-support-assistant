"""Command line: `uv run rag --help`."""

import json
from collections import Counter

import click

from .config import Settings


def _settings(generator: str, top_k: int, min_score: float | None) -> Settings:
    return Settings(generator=generator, top_k=top_k, min_score=min_score)


@click.group()
def main() -> None:
    """Cited, abstaining RAG over the Northstar support knowledge base."""


@main.command()
def index() -> None:
    """Rebuild the index from data/knowledge_base and show what is stored."""
    from .pipeline import Pipeline

    pipe = Pipeline(Settings(), min_score=0.0)
    counts = Counter(c.document_id for c in pipe.chunks)
    click.echo(f"Embedding model: {pipe.retriever.embedder.name} ({pipe.retriever.embedder.dim} dims)")
    click.echo("Vector store: Qdrant local mode (in memory), cosine distance\n")
    for doc, n in sorted(counts.items()):
        click.echo(f"  {doc:<28} {n} chunk(s)")
    click.echo(f"  {'total':<28} {len(pipe.chunks)}\n")
    sample = pipe.chunks[0]
    click.echo("Sample chunk: " + json.dumps(sample.__dict__, indent=1))


@main.command()
@click.argument("question")
@click.option("--generator", default="extractive", type=click.Choice(["extractive", "groq"]))
@click.option("--top-k", default=3, show_default=True)
@click.option("--min-score", type=float, default=None, help="Evidence threshold; default: calibrate on calibration.json")
def ask(question: str, generator: str, top_k: int, min_score: float | None) -> None:
    """Answer one question with citations, or abstain."""
    from .evaluation import calibrate
    from .pipeline import Pipeline

    s = _settings(generator, top_k, min_score)
    threshold = min_score if min_score is not None else calibrate(s)[0]
    r = Pipeline(s, threshold).answer(question)
    click.echo(f"status:    {r.status}" + (f" ({r.reason})" if r.reason else ""))
    if r.answer:
        click.echo(f"answer:    {r.answer}")
    click.echo(f"threshold: {threshold}   top similarity: {r.top_dense}")
    for h in r.retrieved:
        click.echo(f"  retrieved {h['chunk_id']:<30} score {h['score']:.3f}  cosine {h['dense']:.3f}")
    if r.filtered:
        click.echo(f"  safety: removed {', '.join(r.filtered)} (instructions inside retrieved text)")
    if r.input_tokens:
        click.echo(f"tokens:    {r.input_tokens} in, {r.output_tokens} out ({r.reasoning_tokens} reasoning)")


@main.command()
@click.argument("names", nargs=-1)
@click.option("--no-judge", is_flag=True, help="Skip the LLM faithfulness judge")
@click.option("--force", is_flag=True, help="Re-run variants that already have results")
def experiments(names: tuple[str, ...], no_judge: bool, force: bool) -> None:
    """Run scoreboard variants (all, or the NAMES given) into reports/runs/."""
    from .experiments import run

    run(list(names) or None, judge=not no_judge, force=force)


@main.command()
def report() -> None:
    """Write reports/*.md and docs/images/*.png from reports/runs/."""
    from .report import write_all

    for path in write_all():
        click.echo(f"wrote {path}")
