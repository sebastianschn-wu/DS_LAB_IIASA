# Final benchmark

- Policies: **24**, the same for every run (all policies, test split)
- Runs: `RAG + few-shot + rules`, `RAG + few-shot`, `saved RAG2 + rules`, `saved three-shot`, `saved v1 baseline`; comparisons are against `RAG + few-shot + rules`
- Run: 2026-12-01; confidence intervals: 95% bootstrap over policies (2000 draws)

## Headline: mean exact agreement over the six core fields

| Run | Core mean | 95% CI | Change vs. RAG + few-shot + rules | 95% CI of change | Fixed | Broken |
|---|---|---|---|---|---|---|
| RAG + few-shot + rules | **65%** | 56%–73% | – | – | – | – |
| RAG + few-shot | **62%** | 52%–70% | -3 pp * | -6.9 pp to -0.7 pp | 0 | 5 |
| saved RAG2 + rules | **66%** | 56%–76% | +1 pp | -9.7 pp to +11.1 pp | 17 | 16 |
| saved three-shot | **66%** | 54%–76% | +1 pp | -9.7 pp to +11.1 pp | 20 | 19 |
| saved v1 baseline | **40%** | 32%–47% | -26 pp * | -35.4 pp to -16.0 pp | 11 | 48 |

\* the 95% CI of the change does not include 0. Fixed/broken: core field results that went wrong → right / right → wrong compared with the reference run.

## Per field: exact agreement

| Field | RAG + few-shot + rules | RAG + few-shot | saved RAG2 + rules | saved three-shot | saved v1 baseline |
|---|---|---|---|---|---|
| **Policy_scope** | 96% | 96% | 92% | 79% | 79% |
| **Value_chain_focus** | 75% | 62% | 79% | 54% | 21% |
| **Instrument_broad** | 79% | 79% | 83% | 67% | 75% |
| Target_type | 79% | 62% | 71% | 88% | 12% |
| Target_binding | 21% | 21% | 0% | 38% | 4% |
| compliance_market_type | 92% | 92% | 96% | 96% | 92% |
| **Broad_method** | 46% | 46% | 50% | 71% | 38% |
| **Specific_method** | 25% | 25% | 25% | 58% | 21% |
| **Instrument_type** | 71% | 62% | 67% | 67% | 4% |
| Years_amended | 88% | 88% | 88% | 88% | 83% |

Core fields in bold. Multi-label fields: the whole label set must match.

## Per field: macro-F1 (single) and Jaccard / micro-F1 (multi-label)

| Field | Metric | RAG + few-shot + rules | RAG + few-shot | saved RAG2 + rules | saved three-shot | saved v1 baseline |
|---|---|---|---|---|---|---|
| Policy_scope | macro_f1 | 0.93 | 0.93 | 0.81 | 0.74 | 0.74 |
| Value_chain_focus | macro_f1 | 0.38 | 0.33 | 0.52 | 0.47 | 0.27 |
| Instrument_broad | macro_f1 | 0.69 | 0.69 | 0.57 | 0.33 | 0.64 |
| Target_type | macro_f1 | 0.54 | 0.49 | 0.53 | 0.75 | 0.14 |
| Target_binding | macro_f1 | 0.33 | 0.33 | 0.00 | 0.53 | 0.10 |
| compliance_market_type | macro_f1 | 0.49 | 0.49 | 0.50 | 0.50 | 0.49 |
| Broad_method | jaccard | 0.48 | 0.48 | 0.56 | 0.71 | 0.50 |
| Broad_method | micro_f1 | 0.48 | 0.48 | 0.57 | 0.69 | 0.52 |
| Broad_method | macro_f1 | 0.33 | 0.33 | 0.34 | 0.39 | 0.35 |
| Specific_method | jaccard | 0.40 | 0.40 | 0.33 | 0.68 | 0.30 |
| Specific_method | micro_f1 | 0.38 | 0.38 | 0.26 | 0.62 | 0.21 |
| Specific_method | macro_f1 | 0.18 | 0.18 | 0.17 | 0.26 | 0.21 |
| Instrument_type | jaccard | 0.72 | 0.68 | 0.70 | 0.68 | 0.19 |
| Instrument_type | micro_f1 | 0.69 | 0.55 | 0.71 | 0.65 | 0.20 |
| Instrument_type | macro_f1 | 0.50 | 0.40 | 0.52 | 0.54 | 0.32 |
| Years_amended | jaccard | 0.88 | 0.88 | 0.88 | 0.88 | 0.83 |
| Years_amended | micro_f1 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Years_amended | macro_f1 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

## Fixed / broken per field (vs. RAG + few-shot + rules)

| Field | RAG + few-shot fixed / broken | saved RAG2 + rules fixed / broken | saved three-shot fixed / broken | saved v1 baseline fixed / broken |
|---|---|---|---|---|
| Policy_scope | 0 / 0 | 1 / 2 | 0 / 4 | 0 / 4 |
| Value_chain_focus | 0 / 3 | 2 / 1 | 3 / 8 | 3 / 16 |
| Instrument_broad | 0 / 0 | 3 / 2 | 0 / 3 | 1 / 2 |
| Target_type | 0 / 4 | 1 / 3 | 4 / 2 | 1 / 17 |
| Target_binding | 0 / 0 | 0 / 5 | 4 / 0 | 0 / 4 |
| compliance_market_type | 0 / 0 | 1 / 0 | 1 / 0 | 1 / 1 |
| Broad_method | 0 / 0 | 8 / 7 | 8 / 2 | 5 / 7 |
| Specific_method | 0 / 0 | 2 / 2 | 8 / 0 | 2 / 3 |
| Instrument_type | 0 / 2 | 1 / 2 | 1 / 2 | 0 / 16 |
| Years_amended | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 1 |

## Systematic error patterns

| Pattern | RAG + few-shot + rules | RAG + few-shot | saved RAG2 + rules | saved three-shot | saved v1 baseline |
|---|---|---|---|---|---|
| Framework coded as Instrument | 1 | 1 | 0 | 5 | 5 |
| Cross-cutting coded as Demand | 0 | 0 | 0 | 6 | 14 |
| Other coded as Regulatory instrument | 2 | 2 | 0 | 2 | 2 |
| Instrument types not in expert coding (total) | 9 | 23 | 8 | 10 | 164 |
| Instrument types per policy (experts: 1.0) | 1.1 | 1.7 | 1.1 | 1.1 | 7.7 |

## Core mean by input type

| Input | RAG + few-shot + rules | RAG + few-shot | saved RAG2 + rules | saved three-shot | saved v1 baseline |
|---|---|---|---|---|---|
| document (first loop) | – | – | – | 62% (n=8) | – |
| policy text | 65% (n=24) | 62% (n=24) | 66% (n=24) | – | 40% (n=24) |
| expert summary (first loop) | – | – | – | 68% (n=16) | – |

## Core mean by context method (how the document was given to the model)

| Run | RAG | RAG + introduction | RAG + own summary | full text | keyword excerpt | n/a | rag+full |
|---|---|---|---|---|---|---|---|
| RAG + few-shot + rules | 69% (n=6) | 75% (n=6) | 54% (n=4) | – | – | – | 60% (n=8) |
| RAG + few-shot | 61% (n=6) | 69% (n=6) | 54% (n=4) | – | – | – | 60% (n=8) |
| saved RAG2 + rules | 81% (n=6) | 75% (n=6) | 54% (n=4) | 54% (n=8) | – | – | – |
| saved three-shot | – | – | – | – | – | 66% (n=24) | – |
| saved v1 baseline | – | – | – | 50% (n=8) | 34% (n=16) | – | – |

## Output quality

| | RAG + few-shot + rules | RAG + few-shot | saved RAG2 + rules | saved three-shot | saved v1 baseline |
|---|---|---|---|---|---|
| Rows with labels outside the codebook | 6 | 6 | 8 | 1 | 3 |
| Rows with any validation note | 18 | 18 | 14 | 13 | 6 |
| Model errors (no answer) | 0 | 0 | 0 | 0 | 0 |

## CDR_link free text (similarity to the expert sentence)

| Run | n | ROUGE-1 F1 | ROUGE-L F1 | BLEU (corpus) |
|---|---|---|---|---|
| RAG + few-shot + rules | 24 | 0.299 | 0.236 | 3.8 |
| RAG + few-shot | 24 | 0.299 | 0.236 | 3.8 |
| saved RAG2 + rules | 24 | 0.249 | 0.198 | 4.1 |
| saved three-shot | 24 | 0.586 | 0.556 | 38.8 |
| saved v1 baseline | 24 | 0.267 | 0.208 | 5.0 |

Word-overlap metrics are only supplementary: the same content can be phrased differently.

## How to read this

- All runs are scored on the same policies against the same expert coding (gold standard).
- The confidence intervals show how much the result could move with a different sample of policies of the same size. A change whose interval includes 0 is not distinguishable from noise.
- Fixed/broken counts show whether a gain is a real shift or errors moving between policies.
- Prompt v2 rules were derived from the train split only; these policies are from the test split.
