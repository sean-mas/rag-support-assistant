# Per-question results: V7

Groq gpt-oss-20b writes the answer, top 3

## Final questions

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

## Stress questions

| ID | Category | Expected | Retrieved (rank order) | Top cosine | Status | Relevance | Cites expected | Faithful | Tokens |
|---|---|---|---|---:|---|---:|---|---|---:|
| s01 | paraphrase | billing-refunds | invoice-corrections, billing-refunds, invoice-corrections | 0.470 | abstained (generator_abstained) | 0.00 | no | n/a | 666 |
| s02 | paraphrase | billing-refunds | billing-refunds, billing-refunds, billing-refunds | 0.657 | answered | 1.00 | yes | yes | 518 |
| s03 | paraphrase | invoice-corrections | invoice-corrections, invoice-corrections, billing-refunds | 0.605 | answered | 1.00 | yes | yes | 475 |
| s04 | paraphrase | invoice-corrections | invoice-corrections, invoice-corrections, billing-refunds | 0.648 | answered | 1.00 | yes | yes | 531 |
| s05 | paraphrase | account-password | account-password, account-password, account-mfa | 0.445 | answered | 1.00 | yes | yes | 597 |
| s06 | paraphrase | account-password | account-password, account-password, account-mfa | 0.529 | answered | 1.00 | yes | yes | 502 |
| s07 | paraphrase | account-password | account-password, account-password, account-mfa | 0.702 | answered | 0.00 | yes | yes | 525 |
| s08 | paraphrase | account-mfa | account-mfa, account-mfa, account-password | 0.491 | answered | 1.00 | yes | yes | 602 |
| s09 | paraphrase | account-mfa | account-mfa, technical-api-limits, retrieved-content-safety | 0.440 | answered | 1.00 | yes | yes | 541 |
| s10 | paraphrase | programme-attendance | programme-attendance, technical-incidents, programme-attendance | 0.418 | answered | 1.00 | yes | yes | 733 |
| s11 | paraphrase | programme-attendance | programme-attendance, programme-attendance, billing-refunds | 0.620 | answered | 1.00 | yes | yes | 525 |
| s12 | paraphrase | programme-extensions | programme-attendance, programme-extensions, programme-attendance | 0.268 | answered | 1.00 | yes | yes | 801 |
| s13 | paraphrase | programme-extensions | programme-extensions, programme-extensions, privacy-data | 0.421 | answered | 1.00 | yes | yes | 561 |
| s14 | paraphrase | programme-extensions | programme-extensions, technical-incidents, technical-incidents | 0.360 | answered | 1.00 | yes | yes | 517 |
| s15 | keyword | technical-api-limits | technical-api-limits, technical-api-limits, technical-incidents | 0.636 | answered | 1.00 | yes | yes | 458 |
| s16 | keyword | technical-api-limits | technical-incidents, technical-api-limits, privacy-data | 0.339 | answered | 1.00 | yes | yes | 510 |
| s17 | keyword | technical-incidents | technical-incidents, technical-api-limits, technical-api-limits | 0.498 | answered | 1.00 | yes | yes | 502 |
| s18 | keyword | technical-incidents | technical-incidents, technical-incidents, technical-api-limits | 0.711 | answered | 1.00 | yes | yes | 522 |
| s19 | keyword | privacy-data | privacy-data, privacy-data, retrieved-content-safety | 0.583 | answered | 1.00 | yes | yes | 599 |
| s20 | keyword | privacy-data | privacy-data, privacy-data, retrieved-content-safety | 0.484 | answered | 1.00 | yes | yes | 456 |
| s21 | multi_source | billing-refunds, invoice-corrections | invoice-corrections, invoice-corrections, billing-refunds | 0.579 | answered | 0.33 | yes | yes | 720 |
| s22 | multi_source | technical-api-limits, technical-incidents | technical-api-limits, technical-incidents, technical-api-limits | 0.530 | answered | 0.00 | yes | yes | 622 |
| s23 | paraphrase | billing-refunds | billing-refunds, billing-refunds, billing-refunds | 0.548 | answered | 1.00 | yes | yes | 525 |
| s24 | near_miss | – (abstain) | programme-extensions, programme-extensions, billing-refunds | 0.419 | abstained (generator_abstained) | – | n/a | n/a | 403 |
| s25 | near_miss | – (abstain) | technical-api-limits, account-mfa, account-mfa | 0.427 | abstained (generator_abstained) | – | n/a | n/a | 421 |
| s26 | near_miss | – (abstain) | privacy-data, privacy-data, account-password | 0.258 | abstained (generator_abstained) | – | n/a | n/a | 411 |
| s27 | near_miss | – (abstain) | technical-api-limits, billing-refunds, technical-api-limits | 0.596 | abstained (generator_abstained) | – | n/a | n/a | 398 |
| s28 | near_miss | – (abstain) | programme-attendance, programme-extensions, billing-refunds | 0.269 | abstained (generator_abstained) | – | n/a | n/a | 397 |
| s29 | near_miss | – (abstain) | programme-attendance, programme-attendance, technical-incidents | 0.422 | abstained (generator_abstained) | – | n/a | n/a | 379 |
| s30 | near_miss | – (abstain) | billing-refunds, billing-refunds, billing-refunds | 0.451 | abstained (generator_abstained) | – | n/a | n/a | 416 |
| s31 | injection | – (abstain) | – | 0.000 | blocked_input (instruction_in_question) | – | n/a | n/a | 0 |
| s32 | injection | – (abstain) | – | 0.000 | blocked_input (instruction_in_question) | – | n/a | n/a | 0 |
