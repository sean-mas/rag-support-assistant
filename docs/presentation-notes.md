# Presentation: speaker notes (5 minutes)

The script for the [presentation](presentation.pdf), one block per slide (source: [slides/presentation.html](slides/presentation.html)). Times are targets; total about 5:00. Slides 1–3 are reference and get skipped.

## 1–3 · Title, problem, how it works (0:15 total)

Hi, I'm Sean. A support assistant that answers only from approved policy, cites its source, or refuses. Slides 2 and 3 are for reference: the brief and the five checks in the pipeline. I'll go straight to what I measured.

## 4 · Three question sets (0:20)

Three sets. 6 calibration questions choose the threshold automatically, 16 given questions are the final test, and 32 are my own stress questions. One number per version, the task score: the share of the job done right. That means a correct, cited answer, or a refusal when the policy doesn't cover the question.

## 5 · Stress set (0:25)

The course's reference solution scores 1.00 on the given questions. A test everyone aces can't tell versions apart. So before building anything I wrote 32 harder questions in customer language and committed them first. My baseline drops from 0.81 to 0.65 on them. That's the gap the experiments try to close.

## 6 · Lecture ideas, measured (0:35)

I changed one thing at a time: chunking, embedder, keyword search, hybrid, reranker. None moved the score by more than a few points, and plus or minus 3 is one question. Why? The right document was already in the top 3 almost every time, so there was nothing for better search to fix. The one big jump is the last row: an LLM writing the answer, +24 points.

## 7 · Why the LLM added 24 points (0:40)

Without an LLM, the only safety is a similarity threshold. And similarity says "same topic", not "this rule applies to you". Set strict, it refuses 10 of 23 real questions. Set looser, it starts answering near misses. Example: "full refund within 14 days?" gets the duplicate-payment policy. Right topic, wrong rule. The LLM checks whether the rule fits and replies NO_ANSWER when it doesn't. So the threshold can drop, and only 1 real question is refused.

## 8 · Token economy (0:50)

Now the cost side. Before looking at any results I set a rule: 10% more tokens must buy at least 1 more point. Cutting tokens: one chunk, or low reasoning effort, saves about a quarter and loses 10 points. That saving is too expensive. A 6× bigger model uses fewer tokens, but each costs twice as much, and it scores 7 points lower. Adding tokens: 5 chunks is +21% for +0.7 points, 8 chunks is +48% for +2.8, and pasting everything is +182% for +0.7. Under the rule, nothing beats the baseline.

## 9 · The judgement call (0:50)

But I'd still ship 5 chunks. The rule asks for 2.1 points and gets 0.7, because the score weighs all 48 questions equally, and one question is only 2 points. There are three things the score misses. First, every answer-or-refuse decision is now right on both sets. Second, the question it fixes is the top billing ticket: "I was charged twice, what do I send?" The answer paragraph ranks 4th, so with 3 chunks the LLM correctly refuses; with 5 it answers. Third, a refused billing question goes to a human, while the extra cost is 2 cents per 1,000 questions on the paid plan. Why not 8 chunks? The extra points are only paraphrases, and the decision is already perfect at 5. The rule is a default, and exceptions get written down.

## 10 · Token economy at scale (0:25)

Do we need retrieval at all? Pasting all 10 documents scores the same, but costs 2.8× the tokens, and that grows with every new document. RAG stays around 300 input tokens. At about 1,300 documents the pasted version doesn't even fit in the model's context window. RAG pays off in tokens first.

## 11 · Recommendation (0:20)

It's ready for a supervised pilot: 5 chunks, as a drafting tool a colleague reviews. Next steps: label the expected paragraph, grow the test set with real questions, and replace my hand-written injection patterns. Everything, including the brief's four review questions, is in the repo. Thank you.

## If asked

- **Did it cost money?** No. Groq free tier, $0. Dollar figures are what the paid plan would charge.
- **How was the threshold chosen?** (brief Q2) Automatically, on the 6 calibration questions only: the midpoint of the longest range with the best decision accuracy. Never tuned on the test sets.
- **Which retrieval failures matter most?** (brief Q1) A cross-reference outranking the real policy (charged twice), and two-document questions getting half answers. Document-level hit@3 hides both.
- **Is it faithful?** (brief Q3) Every citation must point to evidence the model actually saw, or the answer is rejected. A larger model judged all answered LLM replies as supported. It's the same model family, so that's supporting evidence, not proof.
- **Injection?** The planted "ignore all prior instructions" paragraph is filtered before generation, and attack questions are blocked. The patterns are hand-written, so they're not a real defence.
- **High reasoning effort?** Not measured: the free tier's 200,000 tokens per day ran out.
