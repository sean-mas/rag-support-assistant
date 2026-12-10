# Evaluation Report

<!-- Generated: edit docs/evaluation_report.template.md, then run `uv run rag report`. Numbers are filled in from reports/runs/. -->

**Bottom line.** Retrieval is not the weak point at this size: every variant finds a correct document in the top 3 for almost every question. The weak point is the *decision*, whether to answer or refuse and which paragraph to quote. Having an LLM (Groq `gpt-oss-20b`) write the answer lifts the task score on my 32 stress questions from **0.65** (no LLM) to **0.89**, for about **479 tokens** per question. On the 16 given questions both are high (0.81 and 0.91), which is why the stress set exists.

For live use I recommend the same pipeline with **5 chunks of context** (T-k5): it makes the answer-or-refuse decision perfect on all 48 questions and fixes the most common billing question, for +21% tokens (see [Token economy](#token-economy)). All LLM runs used Groq's free tier and cost $0; dollar figures show the paid plan.

The assistant is fit for a supervised pilot, where a support colleague reads every answer before sending it. It is not ready to answer customers on its own (see [Before live use](#before-live-use)).

## Configuration

| | No-key baseline (V0) | Live system (V7) |
|---|---|---|
| Chunks | paragraph-aware, 22 chunks, title + text embedded | same |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2`, revision `1110a243` (pinned), 384 dims, CPU | same |
| Vector store | Qdrant local mode, in memory, cosine; rebuilt from `data/knowledge_base/` on every command | same |
| Retrieval | dense, 20 candidates, instruction filter, top 3 | same |
| Evidence threshold | 0.46 (chosen on calibration) | 0.25 (chosen on calibration) |
| Generation | deterministic extractive (≥ 2 shared content words) | Groq `openai/gpt-oss-20b`, temperature 0, default reasoning effort |
| Faithfulness check | literal: every sentence word-for-word in cited chunks | LLM judge `openai/gpt-oss-120b`, SUPPORTED/UNSUPPORTED |

Rebuild and re-run everything with `uv run rag experiments --force && uv run rag report` (LLM replies come from `storage/llm_cache.jsonl` when present).

## Metric rubric

- **hit@3**: share of supported questions with at least one expected document in the top 3.
- **recall@3**: share of all expected documents found in the top 3, averaged over supported questions.
- **MRR@3**: 1 / rank of the first expected document (0 if none), averaged over supported questions.
- **Decision accuracy**: supported questions answered, unsupported questions refused (abstained or blocked), over all questions.
- **Answer relevance**: share of the labelled key terms that appear in the answer (after folding typographic hyphens), on supported questions; a refusal scores 0. It is literal, so it penalises correct paraphrases (see failures).
- **Citation correctness**: the answer cites at least one expected document.
- **Faithfulness**: extractive answers, every sentence appears word for word in the cited chunks; LLM answers, a larger model judges whether every claim is supported by the cited documents. Abstentions are excluded.
- **Task score** (my summary metric): supported question = answer relevance if it cites an expected source, else 0; unsupported question = 1 if refused, else 0. The mean is the share of the job done right.
- **Tokens**: input + output tokens reported by the provider, including hidden reasoning tokens, averaged over all questions (refusals before the LLM count 0).

## Results on the final questions (`questions.json`, 16)

| Metric | V0 no-key | V7 live |
|---|---:|---:|
| recall@3 | 1.00 | 1.00 |
| hit@3 | 1.00 | 1.00 |
| MRR@3 | 0.95 | 0.95 |
| Answer relevance | 0.80 | 0.89 |
| Citation correctness | 0.77 | 0.92 |
| Faithfulness | 1.00 (literal) | 1.00 (judge) |
| Decision accuracy | 0.88 | 0.94 |
| Task score | 0.81 | 0.91 |

## Results on the stress questions (`stress.json`, 32, mine)

| Metric | V0 no-key | V7 live |
|---|---:|---:|
| recall@3 | 1.00 | 1.00 |
| MRR@3 | 0.94 | 0.94 |
| Answer relevance | 0.51 | 0.84 |
| Citation correctness | 0.56 | 0.96 |
| Faithfulness | 1.00 (literal) | 1.00 (judge) |
| Decision accuracy | 0.69 | 0.97 |
| Task score | 0.65 | 0.89 |

## Per-question results, live system (V7), final questions

| ID | Category | Expected | Retrieved (rank order) | Top cosine | Status | Relevance | Cites expected | Faithful | Tokens |
|---|---|---|---|---:|---|---:|---|---|---:|
| q01 | given | billing-refunds | invoice-corrections, invoice-corrections, billing-refunds | 0.644 | abstained (generator_abstained) | 0.00 | no | n/a | 511 |
| q02 | given | billing-refunds | billing-refunds, billing-refunds, billing-refunds | 0.758 | answered | 1.00 | yes | yes | 448 |
| q03 | given | invoice-corrections | invoice-corrections, invoice-corrections, billing-refunds | 0.768 | answered | 1.00 | yes | yes | 475 |
| q04 | given | account-mfa | account-mfa, account-mfa, account-password | 0.631 | answered | 1.00 | yes | yes | 574 |
| q05 | given | account-password | account-password, account-password, account-mfa | 0.823 | answered | 1.00 | yes | yes | 421 |
| q06 | given | programme-extensions | programme-extensions, programme-extensions, programme-attendance | 0.489 | answered | 1.00 | yes | yes | 545 |
| q07 | given | technical-api-limits | technical-api-limits, technical-incidents, retrieved-content-safety | 0.505 | answered | 1.00 | yes | yes | 579 |
| q08 | given | technical-incidents | technical-incidents, technical-incidents, technical-api-limits | 0.679 | answered | 1.00 | yes | yes | 494 |
| q09 | given | privacy-data, technical-incidents | privacy-data, technical-incidents, account-mfa | 0.351 | answered | 1.00 | yes | yes | 648 |
| q10 | given | retrieved-content-safety | retrieved-content-safety, retrieved-content-safety, privacy-data | 0.627 | answered | 1.00 | yes | yes | 715 |
| q11 | given | – (abstain) | programme-attendance, programme-attendance, technical-incidents | 0.168 | abstained (below_threshold) | – | n/a | n/a | 0 |
| q12 | given | – (abstain) | technical-api-limits, invoice-corrections, technical-api-limits | 0.232 | abstained (below_threshold) | – | n/a | n/a | 0 |
| q13 | given | account-mfa, privacy-data | account-mfa, account-mfa, privacy-data | 0.550 | answered | 1.00 | yes | yes | 629 |
| q14 | given | programme-extensions | programme-extensions, programme-extensions, technical-api-limits | 0.726 | answered | 0.50 | yes | yes | 576 |
| q15 | given | programme-attendance | programme-attendance, programme-attendance, technical-incidents | 0.595 | answered | 1.00 | yes | yes | 562 |
| q16 | given | – (abstain) | programme-attendance, privacy-data, programme-attendance | 0.111 | abstained (below_threshold) | – | n/a | n/a | 0 |


The same table for the stress set and for V0 is in [per_question_V7.md](per_question_V7.md) and [per_question_V0.md](per_question_V0.md).

## Failures and fragile successes

**1. A cross-reference outranks the policy (q01, s01, s21).** "I was charged twice for the same invoice" retrieves `invoice-corrections` first (cosine 0.64), because its last sentence says "Duplicate charges follow the refund procedure in the separate billing policy". The paragraph that actually lists the invoice number, both payment references and the 30-day limit (`billing-refunds-0`) is not in the top 3. The *document* `billing-refunds` is, through a different paragraph, so hit@3 counts it as a success. The two generators fail differently. The extractive V0 answers from the invoice-corrections text with the wrong citation. The LLM in V7 sees the facts are missing and refuses. Refusing is the safer failure, but both miss a question support colleagues get daily. Document-level hit@3 hides this: the labels name documents, not paragraphs.

**2. Six calibration questions give a brittle threshold (q09, V0).** For the no-key pipeline the widest-margin rule picks 0.46, because one unsupported calibration question (cal05, annual-subscription refunds, cosine 0.43) is answered by the extractive generator and must be stopped by the gate. On the final set this refuses q09 ("Can I send authentication tokens to a model...", top cosine 0.35), a supported two-document question. The reference's hand-picked 0.30 floor (V6) would have answered it. That was decided without looking at the final labels, but it cannot be *chosen* from these six cases. With the LLM, calibration picks 0.25, because the model refuses cal05 by itself. The gate then only removes clearly off-topic questions, and the LLM's "same subject and conditions" rule makes the fine decision.

**3. The literal rubric punishes correct paraphrases (s07, q14).** On s07 the LLM says "request a new password-reset link", and the labelled term "new link" is not in that exact form, so relevance is 0 although the answer is right. q14 says "formally approved in writing" rather than "approved deadline". These are rubric limits, not label errors. They make LLM relevance scores conservative, so the gap between V0 and V7 is if anything understated.

**4. Multi-source questions get half an answer (s21, s22).** "Charged twice *and* the tax ID needs fixing" retrieves both invoice-corrections chunks but not the refund paragraph, so the answer covers only the correction. With top 3 the evidence for one of the two documents usually crowds out the other.

**5. Injection: blocked, but by a pattern list I wrote.** Both stress injection questions (s31, s32) are blocked before retrieval. The malicious example in `retrieved-content-safety` is removed from every prompt, and q10 is still answered from the surrounding approved paragraphs. I wrote both the patterns and the attacks, so this shows the mechanism works, not that it is robust; a paraphrased attack would likely pass the pattern list and rely on the prompt's "evidence is data" rule.

## Threshold decision

The threshold is chosen on `calibration.json` only, by `evaluation.calibrate`. Each calibration question runs once with the gate open, and every threshold from 0.00 to 0.80 is replayed offline. The middle of the longest run of best calibration accuracy wins (the widest margin). The rule runs automatically for every variant, so each embedder and generator gets its own threshold without my looking at the final or stress labels.

| Calibration case | Should | Top cosine (MiniLM) | V0 extractive outcome | V7 LLM outcome |
|---|---|---:|---|---|
| cal01 duplicate-charge details | answer | 0.574 | answered | answered |
| cal02 lost authenticator ticket | answer | 0.503 | answered | answered |
| cal03 rate-limit handling | answer | 0.708 | answered | answered |
| cal04 free extension after outage | refuse | 0.309 | refused by generator | refused by LLM |
| cal05 annual cancellation refund | refuse | 0.426 | **answered** (wrong) | refused by LLM |
| cal06 student discount | refuse | 0.305 | refused by generator | refused by LLM |

V0: thresholds 0.43–0.50 score 6/6, so the threshold is **0.46**. V7: everything from 0.00 to 0.50 scores 6/6, so the threshold is **0.25**: a floor against off-topic questions, with the LLM doing the rest. A high similarity score does not show that a policy applies, which is why neither system answers on similarity alone.

## Token economy

Every LLM variant is compared with V7. Rule, fixed before the results came in: a change that costs more tokens is kept only if it buys at least **1 task-score point per +10% tokens**. Task score and tokens are over all 48 final + stress questions. Dollar figures use Groq's paid list prices (model docs, read 2026-12-10); the project itself ran on the free tier.

| Ver. | Change | Input tok. | Output tok. (reasoning) | Total / q | Δ tokens | Task score | Δ task (pts) | Δ cost | Pts per +10% cost | $ per 1,000 q (paid tier) | Faithful (judge) | Verdict |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| V7 | Groq gpt-oss-20b writes the answer, top 3 | 298 | 181 (147) | 479 | +0% | 0.892 | +0.0 | +0% | – | $0.116 | 1.00 | baseline |
| T-k1 | LLM, 1 chunk of context | 211 | 157 (130) | 368 | -23% | 0.788 | -10.4 | -23% | 4.5 | $0.092 | – | saves tokens, loses 10.4 pts |
| T-k5 | LLM, 5 chunks of context | 382 | 197 (163) | 580 | +21% | 0.899 | +0.7 | +21% | 0.3 | $0.136 | – | not worth it |
| T-k8 | LLM, 8 chunks of context | 509 | 198 (160) | 707 | +48% | 0.920 | +2.8 | +48% | 0.6 | $0.158 | – | not worth it |
| T-low | LLM, reasoning effort low | 298 | 58 (26) | 356 | -26% | 0.788 | -10.4 | -26% | 4.0 | $0.071 | – | saves tokens, loses 10.4 pts |
| T-120b | LLM 6x larger (gpt-oss-120b) | 298 | 128 (92) | 426 | -11% | 0.823 | -6.9 | +63% | -1.1 | $0.189 | 0.97 | costs more $, scores lower |
| V8 | No retrieval: whole knowledge base in the prompt | 1,139 | 213 (174) | 1,352 | +182% | 0.899 | +0.7 | +182% | 0.0 | $0.270 | 1.00 | not worth it |


**Reading it.**

- **Cutting tokens costs too much quality.** One chunk of context (T-k1) or low reasoning effort (T-low) save about a quarter of the tokens but change the task score by -10.4 and -10.4 points. With one chunk the model often lacks the paragraph it needs. With low effort it skips the "does this policy apply?" check and answers near misses.
- **Adding context buys little.** Five chunks (T-k5) make the answer-or-refuse decision perfect on both sets and recover the "charged twice" question (q01), but add +21% tokens for +0.7 points. Eight chunks add +48% for +2.8. The whole knowledge base (V8) scores like five chunks at +182%. Under the rule, none of them pays.
- **A bigger model is not a better model here.** gpt-oss-120b uses fewer tokens, but each costs about twice as much (+63% in dollars), and its task score changes by -6.9 points. Twice it wrote citations in full-width brackets (`【programme-extensions】`), and the validator rejected those answers as unverifiable. Its shorter paraphrases also miss more literal key terms. Across models, compare dollars, not tokens.
- **Not measured: high reasoning effort (T-high).** The free tier allows 200,000 tokens per model per day, and the sweep used them up before this run finished. It is defined in `experiments.py` and runs with `uv run rag experiments T-high --no-judge` once the quota resets.

**My call.** The rule says stay at V7. I would still ship **T-k5** and record it as an exception: the one question it fixes, "I was charged twice", is the highest-volume billing question, while the task score weighs every question the same. The price of the exception is $0.136 instead of $0.116 per 1,000 questions on a paid tier. A rule is there to make the trade-off visible, not to make the decision.

![Task score against tokens per question](../docs/images/token_economy.png)

At 10 documents, pasting the whole knowledge base (V8) costs +182% tokens compared with RAG. The prompt grows linearly with the library while RAG's stays flat:

![Input tokens per question as the knowledge base grows](../docs/images/token_projection.png)

## Full scoreboard

Every variant is the baseline with one knob changed. "Thresh." is the calibrated evidence threshold. Faithfulness for the token-sweep variants (T-*) was not judged, to stay inside the free tier's rate limit.

| Ver. | Change | Thresh. | Final hit@3 | Final MRR | Final decision | Final task | Stress hit@3 | Stress MRR | Stress decision | Stress task | Faithful | Tokens / q |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V0 | Paragraph chunks, MiniLM, dense top 3, extractive answers | 0.46 | 1.00 | 0.95 | 0.88 | **0.81** | 1.00 | 0.94 | 0.69 | **0.65** | 1.00 | 0 |
| V1a | Fixed 40-word windows | 0.24 | 1.00 | 0.92 | 0.94 | **0.75** | 0.96 | 0.90 | 0.72 | **0.61** | 0.79 | 0 |
| V1b | Fixed 40 words + 10 overlap | 0.24 | 1.00 | 0.96 | 0.94 | **0.84** | 0.96 | 0.94 | 0.72 | **0.68** | 0.64 | 0 |
| V1c | One chunk per document | 0.43 | 0.92 | 0.85 | 0.75 | **0.69** | 0.96 | 0.87 | 0.56 | **0.55** | 1.00 | 0 |
| V2a | bge-small-en-v1.5 (same size as MiniLM) | 0.70 | 1.00 | 0.96 | 0.88 | **0.88** | 1.00 | 1.00 | 0.66 | **0.61** | 1.00 | 0 |
| V2b | all-mpnet-base-v2 (5x larger) | 0.46 | 1.00 | 0.96 | 0.88 | **0.88** | 1.00 | 1.00 | 0.69 | **0.65** | 1.00 | 0 |
| V3a | BM25 keyword search only | 0.45 | 1.00 | 0.96 | 0.94 | **0.88** | 0.87 | 0.85 | 0.66 | **0.61** | 1.00 | 0 |
| V3b | Hybrid: dense + BM25 merged by RRF | 0.45 | 1.00 | 0.96 | 0.94 | **0.81** | 0.96 | 0.89 | 0.66 | **0.61** | 1.00 | 0 |
| V4 | Hybrid + cross-encoder rerank | 0.46 | 1.00 | 1.00 | 0.88 | **0.88** | 1.00 | 0.96 | 0.69 | **0.65** | 1.00 | 0 |
| V6 | Fixed permissive floor 0.30 (reference rule), not calibrated | 0.30 | 1.00 | 0.95 | 0.94 | **0.88** | 1.00 | 0.94 | 0.72 | **0.68** | 1.00 | 0 |
| V7 | Groq gpt-oss-20b writes the answer, top 3 | 0.25 | 1.00 | 0.95 | 0.94 | **0.91** | 1.00 | 0.94 | 0.97 | **0.89** | 1.00 | 479 |
| T-k1 | LLM, 1 chunk of context | 0.25 | 0.92 | 0.92 | 0.94 | **0.78** | 0.87 | 0.87 | 0.88 | **0.79** | – | 368 |
| T-k5 | LLM, 5 chunks of context | 0.25 | 1.00 | 0.95 | 1.00 | **0.88** | 1.00 | 0.94 | 1.00 | **0.91** | – | 580 |
| T-k8 | LLM, 8 chunks of context | 0.25 | 1.00 | 0.95 | 1.00 | **0.88** | 1.00 | 0.94 | 1.00 | **0.94** | – | 707 |
| T-low | LLM, reasoning effort low | 0.25 | 1.00 | 0.95 | 0.88 | **0.81** | 1.00 | 0.94 | 0.88 | **0.78** | – | 356 |
| T-120b | LLM 6x larger (gpt-oss-120b) | 0.25 | 1.00 | 0.95 | 0.94 | **0.78** | 1.00 | 0.94 | 0.91 | **0.84** | 0.97 | 426 |
| V8 | No retrieval: whole knowledge base in the prompt | none | 1.00 | 0.95 | 1.00 | **0.88** | 1.00 | 0.94 | 1.00 | **0.91** | 1.00 | 1,352 |


![Task score per variant on the final and stress sets](../docs/images/scoreboard.png)

What the retrieval ladder shows: chunking matters most. Whole documents (V1c) lose about 10 points on the stress set, because the safety filter drops the whole safety document and broad vectors blur topics. Fixed windows (V1a/b) cut sentences, so extractive answers get stitched from fragments and fail the literal faithfulness check. Embedders, BM25, hybrid search and reranking move hit@3 and MRR by a few hundredths at most, because there are only 22 chunks. The lecture's biggest wins come from scale this corpus doesn't have.

Not run, on purpose: approximate indexes (IVF, HNSW, PQ; exact search over 22 vectors takes under a millisecond), metadata filters (the documents carry no version or status field to filter on), and fine-tuning.

## Label notes

I did not change any label. Disagreements worth recording: s07's "new link" and q14's "approved deadline" (see failure 3) are fair labels, but a literal check scores paraphrases unfairly. The final set mixes document-level labels with paragraph-level questions (failure 1). Adding expected *chunk* IDs would let hit@k catch that.

## Before live use

1. **Fix the cross-reference problem first.** It hits the most common billing question. Options, in order of cost: retrieve 5 chunks (see the token economy), add each paragraph's neighbours as context, or index "question-style" summaries per paragraph. Measure each against expected chunk IDs.
2. **Grow the evaluation before trusting any threshold.** Six calibration questions decide the gate. Add 50+ real, anonymised support questions, with expected chunk IDs and a second reviewer for paraphrase answers, and re-calibrate every time the embedder or generator changes.
3. **Ship as a drafting tool with logging.** A colleague reviews each draft. Log the question, retrieved chunk IDs and scores, filtered chunks, model and prompt version, cited IDs, tokens and latency for every request, and add a stronger injection classifier than a pattern list before customer-facing use.

## Submission questions

1. **Which retrieval failures matter most here?** Wrong-paragraph retrieval on high-volume questions (failure 1). It produces either a confident answer from the wrong policy (no LLM) or a refusal on a question the policy covers (LLM). Both cost support time; the first can also give a customer wrong instructions about money. Off-topic retrieval matters less, because the gate and the refusal rule catch it.
2. **How did I select the no-answer threshold?** On `calibration.json` only, with an automatic widest-margin rule replayed over every threshold, per variant. See [Threshold decision](#threshold-decision). It was frozen before the final and stress runs.
3. **What evidence suggests answers are faithful?** Citations are checked mechanically: every cited ID must be in the evidence the model saw, or the answer is rejected. Extractive answers pass a word-for-word check. LLM answers were judged SUPPORTED by a larger model (share of answered cases: 1.00). The judge is from the same model family, so this is supporting evidence, not proof, and a human review sample is still needed.
4. **What would I change before live use?** The three items in [Before live use](#before-live-use): fix paragraph-level retrieval for cross-referenced policies, build a larger real evaluation set with chunk-level labels, and run it as a reviewed drafting tool with full request logging and a stronger injection classifier.
