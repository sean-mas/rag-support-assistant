# Evaluation Report

<!-- Generated: edit docs/evaluation_report.template.md, then run `uv run rag report`. Numbers are filled in from reports/runs/. -->

**Bottom line.** Retrieval is not the weak point at this size: every variant finds a correct document in the top 3 for almost every question. The weak point is the *decision*, whether to answer or refuse and which paragraph to quote. Having an LLM (Groq `gpt-oss-20b`) write the answer lifts the task score on my 32 stress questions from **{{num:V0:stress:task}}** (no LLM) to **{{num:V7:stress:task}}**, for about **{{econ:V7:tokens}} tokens** per question. On the 16 given questions both are high ({{num:V0:questions:task}} and {{num:V7:questions:task}}), which is why the stress set exists.

For live use I recommend the same pipeline with **5 chunks of context** (T-k5): it makes the answer-or-refuse decision perfect on all 48 questions and fixes the most common billing question, for {{econ:T-k5:d_tok}} tokens (see [Token economy](#token-economy)). All LLM runs used Groq's free tier and cost $0; dollar figures show the paid plan.

The assistant is fit for a supervised pilot, where a support colleague reads every answer before sending it. It is not ready to answer customers on its own (see [Before live use](#before-live-use)).

## Configuration

| | No-key baseline (V0) | Live system (V7) |
|---|---|---|
| Chunks | paragraph-aware, 22 chunks, title + text embedded | same |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2`, revision `1110a243` (pinned), 384 dims, CPU | same |
| Vector store | Qdrant local mode, in memory, cosine; rebuilt from `data/knowledge_base/` on every command | same |
| Retrieval | dense, 20 candidates, instruction filter, top 3 | same |
| Evidence threshold | {{num:V0:threshold}} (chosen on calibration) | {{num:V7:threshold}} (chosen on calibration) |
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
| recall@3 | {{num:V0:questions:recall}} | {{num:V7:questions:recall}} |
| hit@3 | {{num:V0:questions:hit}} | {{num:V7:questions:hit}} |
| MRR@3 | {{num:V0:questions:mrr}} | {{num:V7:questions:mrr}} |
| Answer relevance | {{num:V0:questions:relevance}} | {{num:V7:questions:relevance}} |
| Citation correctness | {{num:V0:questions:citation_ok}} | {{num:V7:questions:citation_ok}} |
| Faithfulness | {{num:V0:questions:faithful}} (literal) | {{num:V7:questions:faithful}} (judge) |
| Decision accuracy | {{num:V0:questions:decision_acc}} | {{num:V7:questions:decision_acc}} |
| Task score | {{num:V0:questions:task}} | {{num:V7:questions:task}} |

## Results on the stress questions (`stress.json`, 32, mine)

| Metric | V0 no-key | V7 live |
|---|---:|---:|
| recall@3 | {{num:V0:stress:recall}} | {{num:V7:stress:recall}} |
| MRR@3 | {{num:V0:stress:mrr}} | {{num:V7:stress:mrr}} |
| Answer relevance | {{num:V0:stress:relevance}} | {{num:V7:stress:relevance}} |
| Citation correctness | {{num:V0:stress:citation_ok}} | {{num:V7:stress:citation_ok}} |
| Faithfulness | {{num:V0:stress:faithful}} (literal) | {{num:V7:stress:faithful}} (judge) |
| Decision accuracy | {{num:V0:stress:decision_acc}} | {{num:V7:stress:decision_acc}} |
| Task score | {{num:V0:stress:task}} | {{num:V7:stress:task}} |

## Per-question results, live system (V7), final questions

{{table:V7:questions}}

The same table for the stress set and for V0 is in [per_question_V7.md](per_question_V7.md) and [per_question_V0.md](per_question_V0.md).

## Failures and fragile successes

**1. A cross-reference outranks the policy (q01, s01, s21).** "I was charged twice for the same invoice" retrieves `invoice-corrections` first (cosine 0.64), because its last sentence says "Duplicate charges follow the refund procedure in the separate billing policy". The paragraph that actually lists the invoice number, both payment references and the 30-day limit (`billing-refunds-0`) is not in the top 3. The *document* `billing-refunds` is, through a different paragraph, so hit@3 counts it as a success. The two generators fail differently. The extractive V0 answers from the invoice-corrections text with the wrong citation. The LLM in V7 sees the facts are missing and refuses. Refusing is the safer failure, but both miss a question support colleagues get daily. Document-level hit@3 hides this: the labels name documents, not paragraphs.

**2. Six calibration questions give a brittle threshold (q09, V0).** For the no-key pipeline the widest-margin rule picks {{num:V0:threshold}}, because one unsupported calibration question (cal05, annual-subscription refunds, cosine 0.43) is answered by the extractive generator and must be stopped by the gate. On the final set this refuses q09 ("Can I send authentication tokens to a model...", top cosine 0.35), a supported two-document question. The reference's hand-picked 0.30 floor (V6) would have answered it. That was decided without looking at the final labels, but it cannot be *chosen* from these six cases. With the LLM, calibration picks {{num:V7:threshold}}, because the model refuses cal05 by itself. The gate then only removes clearly off-topic questions, and the LLM's "same subject and conditions" rule makes the fine decision.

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

V0: thresholds 0.43–0.50 score 6/6, so the threshold is **{{num:V0:threshold}}**. V7: everything from 0.00 to 0.50 scores 6/6, so the threshold is **{{num:V7:threshold}}**: a floor against off-topic questions, with the LLM doing the rest. A high similarity score does not show that a policy applies, which is why neither system answers on similarity alone.

## Token economy

Every LLM variant is compared with V7. Rule, fixed before the results came in: a change that costs more tokens is kept only if it buys at least **1 task-score point per +10% tokens**. Task score and tokens are over all 48 final + stress questions. Dollar figures use Groq's paid list prices (model docs, read 2026-12-10); the project itself ran on the free tier.

{{economy}}

**Reading it.**

- **Cutting tokens costs too much quality.** One chunk of context (T-k1) or low reasoning effort (T-low) save about a quarter of the tokens but change the task score by {{econ:T-k1:d_task}} and {{econ:T-low:d_task}} points. With one chunk the model often lacks the paragraph it needs. With low effort it skips the "does this policy apply?" check and answers near misses.
- **Adding context buys little.** Five chunks (T-k5) make the answer-or-refuse decision perfect on both sets and recover the "charged twice" question (q01), but add {{econ:T-k5:d_tok}} tokens for {{econ:T-k5:d_task}} points. Eight chunks add {{econ:T-k8:d_tok}} for {{econ:T-k8:d_task}}. The whole knowledge base (V8) scores like five chunks at {{econ:V8:d_tok}}. Under the rule, none of them pays.
- **A bigger model is not a better model here.** gpt-oss-120b uses fewer tokens, but each costs about twice as much ({{econ:T-120b:d_cost}} in dollars), and its task score changes by {{econ:T-120b:d_task}} points. Twice it wrote citations in full-width brackets (`【programme-extensions】`), and the validator rejected those answers as unverifiable. Its shorter paraphrases also miss more literal key terms. Across models, compare dollars, not tokens.
- **Not measured: high reasoning effort (T-high).** The free tier allows 200,000 tokens per model per day, and the sweep used them up before this run finished. It is defined in `experiments.py` and runs with `uv run rag experiments T-high --no-judge` once the quota resets.

**My call.** The rule says stay at V7. I would still ship **T-k5** and record it as an exception: the one question it fixes, "I was charged twice", is the highest-volume billing question, while the task score weighs every question the same. The price of the exception is {{econ:T-k5:usd_per_1k}} instead of {{econ:V7:usd_per_1k}} per 1,000 questions on a paid tier. A rule is there to make the trade-off visible, not to make the decision.

![Task score against tokens per question](../docs/images/token_economy.png)

At 10 documents, pasting the whole knowledge base (V8) costs {{econ:V8:d_tok}} tokens compared with RAG. The prompt grows linearly with the library while RAG's stays flat:

![Input tokens per question as the knowledge base grows](../docs/images/token_projection.png)

## Full scoreboard

Every variant is the baseline with one knob changed. "Thresh." is the calibrated evidence threshold. Faithfulness for the token-sweep variants (T-*) was not judged, to stay inside the free tier's rate limit.

{{scoreboard}}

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
3. **What evidence suggests answers are faithful?** Citations are checked mechanically: every cited ID must be in the evidence the model saw, or the answer is rejected. Extractive answers pass a word-for-word check. LLM answers were judged SUPPORTED by a larger model (share of answered cases: {{num:V7:combined:faithful}}). The judge is from the same model family, so this is supporting evidence, not proof, and a human review sample is still needed.
4. **What would I change before live use?** The three items in [Before live use](#before-live-use): fix paragraph-level retrieval for cross-referenced policies, build a larger real evaluation set with chunk-level labels, and run it as a reviewed drafting tool with full request logging and a stronger injection classifier.
