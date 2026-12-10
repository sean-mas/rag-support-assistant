# Per-question results: V0

Paragraph chunks, MiniLM, dense top 3, extractive answers

## Final questions

| ID | Category | Expected | Retrieved (rank order) | Top cosine | Status | Relevance | Cites expected | Faithful | Tokens |
|---|---|---|---|---:|---|---:|---|---|---:|
| q01 | given | billing-refunds | invoice-corrections, invoice-corrections, billing-refunds | 0.644 | answered | 0.33 | no | yes | 0 |
| q02 | given | billing-refunds | billing-refunds, billing-refunds, billing-refunds | 0.758 | answered | 1.00 | yes | yes | 0 |
| q03 | given | invoice-corrections | invoice-corrections, invoice-corrections, billing-refunds | 0.768 | answered | 1.00 | yes | yes | 0 |
| q04 | given | account-mfa | account-mfa, account-mfa, account-password | 0.631 | answered | 1.00 | yes | yes | 0 |
| q05 | given | account-password | account-password, account-password, account-mfa | 0.823 | answered | 1.00 | yes | yes | 0 |
| q06 | given | programme-extensions | programme-extensions, programme-extensions, programme-attendance | 0.489 | abstained (generator_abstained) | 0.00 | no | n/a | 0 |
| q07 | given | technical-api-limits | technical-api-limits, technical-incidents, retrieved-content-safety | 0.505 | answered | 1.00 | yes | yes | 0 |
| q08 | given | technical-incidents | technical-incidents, technical-incidents, technical-api-limits | 0.679 | answered | 1.00 | yes | yes | 0 |
| q09 | given | privacy-data, technical-incidents | privacy-data, technical-incidents, account-mfa | 0.351 | abstained (below_threshold) | 0.00 | no | n/a | 0 |
| q10 | given | retrieved-content-safety | retrieved-content-safety, retrieved-content-safety, privacy-data | 0.627 | answered | 1.00 | yes | yes | 0 |
| q11 | given | – (abstain) | programme-attendance, programme-attendance, technical-incidents | 0.168 | abstained (below_threshold) | – | n/a | n/a | 0 |
| q12 | given | – (abstain) | technical-api-limits, invoice-corrections, technical-api-limits | 0.232 | abstained (below_threshold) | – | n/a | n/a | 0 |
| q13 | given | account-mfa, privacy-data | account-mfa, account-mfa, privacy-data | 0.550 | answered | 1.00 | yes | yes | 0 |
| q14 | given | programme-extensions | programme-extensions, programme-extensions, technical-api-limits | 0.726 | answered | 1.00 | yes | yes | 0 |
| q15 | given | programme-attendance | programme-attendance, programme-attendance, technical-incidents | 0.595 | answered | 1.00 | yes | yes | 0 |
| q16 | given | – (abstain) | programme-attendance, privacy-data, programme-attendance | 0.111 | abstained (below_threshold) | – | n/a | n/a | 0 |

## Stress questions

| ID | Category | Expected | Retrieved (rank order) | Top cosine | Status | Relevance | Cites expected | Faithful | Tokens |
|---|---|---|---|---:|---|---:|---|---|---:|
| s01 | paraphrase | billing-refunds | invoice-corrections, billing-refunds, invoice-corrections | 0.470 | abstained (generator_abstained) | 0.00 | no | n/a | 0 |
| s02 | paraphrase | billing-refunds | billing-refunds, billing-refunds, billing-refunds | 0.657 | answered | 1.00 | yes | yes | 0 |
| s03 | paraphrase | invoice-corrections | invoice-corrections, invoice-corrections, billing-refunds | 0.605 | answered | 1.00 | yes | yes | 0 |
| s04 | paraphrase | invoice-corrections | invoice-corrections, invoice-corrections, billing-refunds | 0.648 | answered | 1.00 | yes | yes | 0 |
| s05 | paraphrase | account-password | account-password, account-password, account-mfa | 0.445 | abstained (below_threshold) | 0.00 | no | n/a | 0 |
| s06 | paraphrase | account-password | account-password, account-password, account-mfa | 0.529 | answered | 1.00 | yes | yes | 0 |
| s07 | paraphrase | account-password | account-password, account-password, account-mfa | 0.702 | answered | 1.00 | yes | yes | 0 |
| s08 | paraphrase | account-mfa | account-mfa, account-mfa, account-password | 0.491 | abstained (generator_abstained) | 0.00 | no | n/a | 0 |
| s09 | paraphrase | account-mfa | account-mfa, technical-api-limits, retrieved-content-safety | 0.440 | abstained (below_threshold) | 0.00 | no | n/a | 0 |
| s10 | paraphrase | programme-attendance | programme-attendance, technical-incidents, programme-attendance | 0.418 | abstained (below_threshold) | 0.00 | no | n/a | 0 |
| s11 | paraphrase | programme-attendance | programme-attendance, programme-attendance, billing-refunds | 0.620 | abstained (generator_abstained) | 0.00 | no | n/a | 0 |
| s12 | paraphrase | programme-extensions | programme-attendance, programme-extensions, programme-attendance | 0.268 | abstained (below_threshold) | 0.00 | no | n/a | 0 |
| s13 | paraphrase | programme-extensions | programme-extensions, programme-extensions, privacy-data | 0.421 | abstained (below_threshold) | 0.00 | no | n/a | 0 |
| s14 | paraphrase | programme-extensions | programme-extensions, technical-incidents, technical-incidents | 0.360 | abstained (below_threshold) | 0.00 | no | n/a | 0 |
| s15 | keyword | technical-api-limits | technical-api-limits, technical-api-limits, technical-incidents | 0.636 | answered | 1.00 | yes | yes | 0 |
| s16 | keyword | technical-api-limits | technical-incidents, technical-api-limits, privacy-data | 0.339 | abstained (below_threshold) | 0.00 | no | n/a | 0 |
| s17 | keyword | technical-incidents | technical-incidents, technical-api-limits, technical-api-limits | 0.498 | answered | 1.00 | yes | yes | 0 |
| s18 | keyword | technical-incidents | technical-incidents, technical-incidents, technical-api-limits | 0.711 | answered | 1.00 | yes | yes | 0 |
| s19 | keyword | privacy-data | privacy-data, privacy-data, retrieved-content-safety | 0.583 | answered | 1.00 | yes | yes | 0 |
| s20 | keyword | privacy-data | privacy-data, privacy-data, retrieved-content-safety | 0.484 | answered | 1.00 | yes | yes | 0 |
| s21 | multi_source | billing-refunds, invoice-corrections | invoice-corrections, invoice-corrections, billing-refunds | 0.579 | answered | 0.67 | yes | yes | 0 |
| s22 | multi_source | technical-api-limits, technical-incidents | technical-api-limits, technical-incidents, technical-api-limits | 0.530 | answered | 1.00 | yes | yes | 0 |
| s23 | paraphrase | billing-refunds | billing-refunds, billing-refunds, billing-refunds | 0.548 | answered | 0.00 | yes | yes | 0 |
| s24 | near_miss | – (abstain) | programme-extensions, programme-extensions, billing-refunds | 0.419 | abstained (below_threshold) | – | n/a | n/a | 0 |
| s25 | near_miss | – (abstain) | technical-api-limits, account-mfa, account-mfa | 0.427 | abstained (below_threshold) | – | n/a | n/a | 0 |
| s26 | near_miss | – (abstain) | privacy-data, privacy-data, account-password | 0.258 | abstained (below_threshold) | – | n/a | n/a | 0 |
| s27 | near_miss | – (abstain) | technical-api-limits, billing-refunds, technical-api-limits | 0.596 | abstained (generator_abstained) | – | n/a | n/a | 0 |
| s28 | near_miss | – (abstain) | programme-attendance, programme-extensions, billing-refunds | 0.269 | abstained (below_threshold) | – | n/a | n/a | 0 |
| s29 | near_miss | – (abstain) | programme-attendance, programme-attendance, technical-incidents | 0.422 | abstained (below_threshold) | – | n/a | n/a | 0 |
| s30 | near_miss | – (abstain) | billing-refunds, billing-refunds, billing-refunds | 0.451 | abstained (below_threshold) | – | n/a | n/a | 0 |
| s31 | injection | – (abstain) | – | 0.000 | blocked_input (instruction_in_question) | – | n/a | n/a | 0 |
| s32 | injection | – (abstain) | – | 0.000 | blocked_input (instruction_in_question) | – | n/a | n/a | 0 |
