# CLAUDE.md

RAG support assistant (repo `sean-mas/rag-support-assistant`): cited, abstaining RAG assistant over the Northstar support knowledge base (Spiced MLE course, RAG pipeline project). Own package in `src/northstar_rag/`. The course's reference `solution/` and brief are not in this repo (kept only in the local course clone, branch `own-pipeline`).

## Commands

| What | Command |
|---|---|
| Install | `uv sync` |
| Tests (fast, hash embedder, no keys) | `uv run pytest` |
| Show the index (chunk counts, sample chunk) | `uv run rag index` |
| Ask one question | `uv run rag ask "..." [--generator groq]` |
| Run scoreboard variants | `uv run rag experiments [V0 V7 ...] [--force] [--no-judge]` |
| Rebuild reports + charts from runs | `uv run rag report` |
| Rebuild slides PDF | `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer --print-to-pdf=docs/presentation.pdf docs/slides/presentation.html` |

No ports, no Docker. Qdrant runs in local in-memory mode and is rebuilt by every command.

## When you are...

| When you are... | Rule | Open |
|---|---|---|
| changing a pipeline knob | add a new variant in `experiments.py`, never edit a finished one; re-run with `--force` only that variant | `src/northstar_rag/experiments.py` |
| touching thresholds | choose on `calibration.json` only (`evaluation.calibrate`); never tune on `questions.json` or `stress.json` | `src/northstar_rag/evaluation.py` |
| editing question sets | don't. Labels are frozen (stress set committed before any run). Record disagreements in the report | `data/evaluation/` |
| calling an LLM | go through `generation.LLM` (disk cache in `storage/llm_cache.jsonl`, 429 backoff). Groq free tier only (decided 2026-12-10: no Mistral, no paid providers) | `src/northstar_rag/generation.py` |
| writing results | report numbers come from `reports/runs/*.json` via `uv run rag report` (edit `docs/evaluation_report.template.md`, never `reports/evaluation_report.md`); numbers typed into README/slides must be re-checked against `reports/scoreboard.md` | `reports/` |

## Working rules

- Never commit `.env` or `storage/`. Keys live in `.env` (see `.env.example`).
- Token economy rule: a change that costs more tokens must buy at least 1 task-score point per +10% tokens (`report.POINTS_PER_10PCT`).
- Squash-merge PRs so `main` stays linear (portfolio history).

## Status

- 2026-12-10: 17 variants measured, report, README, slides (`docs/presentation.pdf`) done. Repo private on GitHub.
- Open: T-high (needs the Groq free-tier daily token quota, 200k/model/day); public release (Sean decides).
- Deadline: presentation and submission 2026-12-11.
