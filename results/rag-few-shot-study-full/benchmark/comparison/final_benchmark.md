# Final benchmark

- Policies: **24**, the same for every run (all policies, test split)
- Runs: `RAG + few-shot`, `RAG only`, `few-shot only`; comparisons are against `RAG + few-shot`
- Run: 2026-12-01; confidence intervals: 95% bootstrap over policies (2000 draws)

## Headline: mean exact agreement over the six core fields

| Run | Core mean | 95% CI | Change vs. RAG + few-shot | 95% CI of change | Fixed | Broken |
|---|---|---|---|---|---|---|
| RAG + few-shot | **62%** | 52%–70% | – | – | – | – |
| RAG only | **51%** | 44%–60% | -10 pp | -21.5 pp to +0.7 pp | 19 | 34 |
| few-shot only | **52%** | 44%–60% | -10 pp * | -15.3 pp to -4.2 pp | 5 | 19 |

\* the 95% CI of the change does not include 0. Fixed/broken: core field results that went wrong → right / right → wrong compared with the reference run.

## Per field: exact agreement

| Field | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|
| **Policy_scope** | 96% | 92% | 96% |
| **Value_chain_focus** | 62% | 67% | 42% |
| **Instrument_broad** | 79% | 67% | 71% |
| Target_type | 62% | 12% | 38% |
| Target_binding | 21% | 0% | 21% |
| compliance_market_type | 92% | 96% | 79% |
| **Broad_method** | 46% | 54% | 50% |
| **Specific_method** | 25% | 17% | 12% |
| **Instrument_type** | 62% | 12% | 42% |
| Years_amended | 88% | 71% | 88% |

Core fields in bold. Multi-label fields: the whole label set must match.

## Per field: macro-F1 (single) and Jaccard / micro-F1 (multi-label)

| Field | Metric | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|---|
| Policy_scope | macro_f1 | 0.93 | 0.81 | 0.93 |
| Value_chain_focus | macro_f1 | 0.33 | 0.48 | 0.25 |
| Instrument_broad | macro_f1 | 0.69 | 0.59 | 0.54 |
| Target_type | macro_f1 | 0.49 | 0.15 | 0.37 |
| Target_binding | macro_f1 | 0.33 | 0.00 | 0.33 |
| compliance_market_type | macro_f1 | 0.49 | 0.50 | 0.45 |
| Broad_method | jaccard | 0.48 | 0.54 | 0.54 |
| Broad_method | micro_f1 | 0.48 | 0.51 | 0.56 |
| Broad_method | macro_f1 | 0.33 | 0.26 | 0.39 |
| Specific_method | jaccard | 0.40 | 0.25 | 0.34 |
| Specific_method | micro_f1 | 0.38 | 0.20 | 0.36 |
| Specific_method | macro_f1 | 0.18 | 0.12 | 0.26 |
| Instrument_type | jaccard | 0.68 | 0.34 | 0.51 |
| Instrument_type | micro_f1 | 0.55 | 0.31 | 0.44 |
| Instrument_type | macro_f1 | 0.40 | 0.38 | 0.30 |
| Years_amended | jaccard | 0.88 | 0.71 | 0.88 |
| Years_amended | micro_f1 | 0.00 | 0.00 | 0.00 |
| Years_amended | macro_f1 | 0.00 | 0.00 | 0.00 |

## Fixed / broken per field (vs. RAG + few-shot)

| Field | RAG only fixed / broken | few-shot only fixed / broken |
|---|---|---|
| Policy_scope | 1 / 2 | 0 / 0 |
| Value_chain_focus | 6 / 5 | 2 / 7 |
| Instrument_broad | 1 / 4 | 0 / 2 |
| Target_type | 0 / 12 | 1 / 7 |
| Target_binding | 0 / 5 | 1 / 1 |
| compliance_market_type | 1 / 0 | 1 / 4 |
| Broad_method | 10 / 8 | 2 / 1 |
| Specific_method | 1 / 3 | 0 / 3 |
| Instrument_type | 0 / 12 | 1 / 6 |
| Years_amended | 0 / 4 | 0 / 0 |

## Systematic error patterns

| Pattern | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|
| Framework coded as Instrument | 1 | 0 | 1 |
| Cross-cutting coded as Demand | 0 | 2 | 2 |
| Other coded as Regulatory instrument | 2 | 3 | 4 |
| Instrument types not in expert coding (total) | 23 | 94 | 31 |
| Instrument types per policy (experts: 1.0) | 1.7 | 4.8 | 2.0 |

## Core mean by input type

| Input | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|
| policy text | 62% (n=24) | 51% (n=24) | 52% (n=24) |

## Core mean by context method (how the document was given to the model)

| Run | RAG | RAG + introduction | RAG + own summary | beginning | full text | rag+full |
|---|---|---|---|---|---|---|
| RAG + few-shot | 61% (n=6) | 69% (n=6) | 54% (n=4) | – | – | 60% (n=8) |
| RAG only | 64% (n=6) | 47% (n=6) | 33% (n=4) | – | – | 54% (n=8) |
| few-shot only | – | – | – | 44% (n=9) | 57% (n=15) | – |

## Output quality

| | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|
| Rows with labels outside the codebook | 6 | 8 | 2 |
| Rows with any validation note | 18 | 14 | 17 |
| Model errors (no answer) | 0 | 0 | 0 |

## CDR_link free text (similarity to the expert sentence)

| Run | n | ROUGE-1 F1 | ROUGE-L F1 | BLEU (corpus) |
|---|---|---|---|---|
| RAG + few-shot | 24 | 0.299 | 0.236 | 3.8 |
| RAG only | 24 | 0.247 | 0.196 | 4.6 |
| few-shot only | 24 | 0.308 | 0.255 | 5.2 |

Word-overlap metrics are only supplementary: the same content can be phrased differently.

## How to read this

- All runs are scored on the same policies against the same expert coding (gold standard).
- The confidence intervals show how much the result could move with a different sample of policies of the same size. A change whose interval includes 0 is not distinguishable from noise.
- Fixed/broken counts show whether a gain is a real shift or errors moving between policies.
- Prompt v2 rules were derived from the train split only; these policies are from the test split.
