# Decisions

Each choice, why, and what was not picked. Numbers come from `reports/scoreboard.md`.

### 1. Write my own pipeline instead of extending the reference
The course ships a complete reference solution (not included in this repo) that already scores 1.00 on every metric for the given questions. Rebuilding it in fewer, flatter modules (`src/northstar_rag/`, about 600 lines) means every line can be explained in the talk. The reference was used only as a cross-check.
*Not picked:* forking the reference solution (faster, but not my design, and it hides the decisions).

### 2. Add a stress set, frozen before the first run
The 16 given questions are near the ceiling, so they can't separate variants. `data/evaluation/stress.json` adds 32 questions: 14 paraphrases in everyday words, 6 exact-term lookups, 2 multi-source questions, 1 policy edge case, 7 near-miss requests the knowledge base does not cover, and 2 user-side injection attempts. The set was committed before any pipeline existed (commit `b5d2896`), and its labels are not edited.
*Not picked:* generating questions with an LLM (fast, but they echo the documents' wording, which hides the paraphrase problem).
*Caveat:* I wrote the stress set and the injection filter, so the injection results are optimistic.

### 3. Paragraph chunks as the default
The policy paragraphs are 30–60 words and each holds a condition with its consequence. Splitting at blank lines keeps them whole; paragraphs over 120 words fall back to word windows. The title is added to the embedded text (`"Title. text"`) because short chunks otherwise lack topic words.
*Tested:* fixed 40-word windows (V1a), with 10 words of overlap (V1b), and whole documents (V1c).

### 4. Qdrant local mode, rebuilt on every command
It is a real vector database with the same API as a server, with no Docker and no account. The corpus has 22 chunks, so a full rebuild takes under a second after the model loads. That makes "rebuild from source" the only path, so the index can never be stale.
*Not picked:* FAISS (only an index, so citation metadata needs a side table), or a persistent collection (the rebuild is already cheap).

### 5. No approximate search (IVF, HNSW, PQ)
The lecture's speed-ups matter at millions of vectors. Exact search over 22 vectors takes under a millisecond. Leaving them out is a decision, not an omission.

### 6. Own BM25 and RRF instead of a library
About 30 lines, readable, no extra dependency. RRF (k=60) merges ranks, not scores, because cosine and BM25 scores use different scales.

### 7. Threshold chosen on calibration only, by the widest-margin rule
Each calibration question runs once with the gate open. Every threshold from 0.00 to 0.80 is then replayed offline, and the middle of the longest run of best-accuracy thresholds wins. The rule is automatic, so every variant gets its own threshold without my looking at the final labels.
*Finding:* with six calibration questions the chosen threshold (0.46 for MiniLM) is too strict for the final and stress sets. V6 shows the reference's fixed 0.30 floor as a what-if; it was not used to select anything.

### 8. Similarity alone never decides "answer"
A high score shows the text is on topic, not that the policy applies. Two layers follow the gate: the extractive generator needs at least 2 content words shared with an evidence sentence, and the LLM prompt requires the same subject and conditions or the exact reply `NO_ANSWER`.

### 9. Injection: block questions, drop chunks, never trust output
Questions that match instruction patterns are refused before retrieval. Retrieved chunks that match are removed from the prompt and logged as a safety event. Evidence sits in `<evidence>` tags that the system prompt calls data. After generation, every `[id]` must belong to evidence the model saw, or the answer is rejected.
*Bug caught:* the first pattern also matched "reveal prompts" in a legitimate safety paragraph. A word-boundary fix made the filter flag only the real attack paragraph.

### 10. Two generators, one contract
The extractive generator (no key, $0, deterministic) is the required no-key path and the floor every LLM variant must beat. Groq `openai/gpt-oss-20b` is the live generator, on the free tier.
*Not picked:* Mistral (tried; its free plan needs a separate opt-in, and one provider keeps the comparison clean) and paid providers (project rule: free tiers only). Model size is compared within Groq instead (20b vs 120b).

### 11. Faithfulness: literal check for extractive answers, judge for LLM answers
Extractive answers are checked word for word against their cited chunks. LLM paraphrases are judged by a larger model (`gpt-oss-120b`) with a one-word SUPPORTED/UNSUPPORTED rubric. Both judge and generator come from the gpt-oss family, so the judge may share the generator's blind spots. Its verdicts are listed per question in `reports/runs/*.json` for review.

### 12. Token economy rule, set before the LLM results
A change that costs more tokens is kept only if it buys at least **1 task-score point per +10% tokens**. Paid-tier prices (Groq docs, read 2026-12-10: 20b $0.17 / $0.36, 120b $0.33 / $0.71 per million input / output tokens) turn tokens into dollars per 1,000 questions, even though this project runs free.

### 13. One task score for comparing variants
Per question: a supported question scores its key-fact coverage if the answer cites an expected source, else 0; an unsupported question scores 1 if refused, else 0. The mean is the share of the job done right. The brief's metrics (recall@k, MRR, relevance, faithfulness, decision accuracy) are all still reported.

### 14. Disk cache for every LLM reply
`storage/llm_cache.jsonl` keys on provider, model, effort and the exact messages. Re-running a report costs no tokens, and free-tier rate limits don't block iteration. Cached rows are excluded from latency.
