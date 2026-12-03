# Final benchmark

- Policies: **31**, the same for every run (all policies, test split)
- Runs: `RAG + few-shot + rules`, `RAG + few-shot`, `saved RAG2 + rules`, `saved three-shot`, `saved v1 baseline`; comparisons are against `RAG + few-shot + rules`
- Run: 2026-12-01; confidence intervals: 95% bootstrap over policies (2000 draws)

## Headline: mean exact agreement over the six core fields

| Run | Core mean | 95% CI | Change vs. RAG + few-shot + rules | 95% CI of change | Fixed | Broken |
|---|---|---|---|---|---|---|
| RAG + few-shot + rules | **67%** | 60%–75% | – | – | – | – |
| RAG + few-shot | **65%** | 57%–72% | -3 pp * | -5.4 pp to -0.5 pp | 0 | 5 |
| saved RAG2 + rules | **63%** | 56%–72% | -4 pp | -13.4 pp to +4.8 pp | 15 | 22 |
| saved three-shot | **62%** | 53%–72% | -5 pp | -12.9 pp to +2.7 pp | 19 | 28 |
| saved v1 baseline | **38%** | 31%–45% | -29 pp * | -37.6 pp to -21.0 pp | 11 | 65 |

\* the 95% CI of the change does not include 0. Fixed/broken: core field results that went wrong → right / right → wrong compared with the reference run.

## Per field: exact agreement

| Field | RAG + few-shot + rules | RAG + few-shot | saved RAG2 + rules | saved three-shot | saved v1 baseline |
|---|---|---|---|---|---|
| **Policy_scope** | 97% | 97% | 94% | 81% | 77% |
| **Value_chain_focus** | 74% | 74% | 77% | 55% | 26% |
| **Instrument_broad** | 77% | 77% | 84% | 61% | 71% |
| Target_type | 90% | 81% | 68% | 90% | 13% |
| Target_binding | 39% | 39% | 0% | 39% | 6% |
| compliance_market_type | 94% | 94% | 94% | 94% | 90% |
| **Broad_method** | 55% | 55% | 39% | 65% | 29% |
| **Specific_method** | 26% | 26% | 26% | 48% | 23% |
| **Instrument_type** | 74% | 58% | 61% | 65% | 3% |
| Years_amended | 81% | 81% | 84% | 87% | 81% |

Core fields in bold. Multi-label fields: the whole label set must match.

## Per field: macro-F1 (single) and Jaccard / micro-F1 (multi-label)

| Field | Metric | RAG + few-shot + rules | RAG + few-shot | saved RAG2 + rules | saved three-shot | saved v1 baseline |
|---|---|---|---|---|---|---|
| Policy_scope | macro_f1 | 0.95 | 0.95 | 0.88 | 0.77 | 0.73 |
| Value_chain_focus | macro_f1 | 0.53 | 0.53 | 0.47 | 0.47 | 0.33 |
| Instrument_broad | macro_f1 | 0.54 | 0.54 | 0.57 | 0.30 | 0.59 |
| Target_type | macro_f1 | 0.76 | 0.71 | 0.52 | 0.77 | 0.15 |
| Target_binding | macro_f1 | 0.55 | 0.55 | 0.00 | 0.53 | 0.14 |
| compliance_market_type | macro_f1 | 0.49 | 0.49 | 0.49 | 0.49 | 0.48 |
| Broad_method | jaccard | 0.58 | 0.58 | 0.47 | 0.66 | 0.42 |
| Broad_method | micro_f1 | 0.59 | 0.59 | 0.49 | 0.66 | 0.45 |
| Broad_method | macro_f1 | 0.44 | 0.44 | 0.30 | 0.46 | 0.32 |
| Specific_method | jaccard | 0.47 | 0.47 | 0.35 | 0.62 | 0.33 |
| Specific_method | micro_f1 | 0.47 | 0.47 | 0.28 | 0.58 | 0.24 |
| Specific_method | macro_f1 | 0.22 | 0.22 | 0.18 | 0.32 | 0.23 |
| Instrument_type | jaccard | 0.77 | 0.68 | 0.67 | 0.67 | 0.17 |
| Instrument_type | micro_f1 | 0.74 | 0.63 | 0.62 | 0.65 | 0.20 |
| Instrument_type | macro_f1 | 0.57 | 0.49 | 0.54 | 0.53 | 0.25 |
| Years_amended | jaccard | 0.82 | 0.82 | 0.85 | 0.87 | 0.82 |
| Years_amended | micro_f1 | 0.17 | 0.17 | 0.22 | 0.25 | 0.18 |
| Years_amended | macro_f1 | 0.13 | 0.13 | 0.13 | 0.13 | 0.13 |

## Fixed / broken per field (vs. RAG + few-shot + rules)

| Field | RAG + few-shot fixed / broken | saved RAG2 + rules fixed / broken | saved three-shot fixed / broken | saved v1 baseline fixed / broken |
|---|---|---|---|---|
| Policy_scope | 0 / 0 | 1 / 2 | 0 / 5 | 0 / 6 |
| Value_chain_focus | 0 / 0 | 3 / 2 | 3 / 9 | 4 / 19 |
| Instrument_broad | 0 / 0 | 3 / 1 | 0 / 5 | 2 / 4 |
| Target_type | 0 / 3 | 0 / 7 | 2 / 2 | 0 / 24 |
| Target_binding | 0 / 0 | 0 / 12 | 1 / 1 | 0 / 10 |
| compliance_market_type | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 1 |
| Broad_method | 0 / 0 | 5 / 10 | 7 / 4 | 4 / 12 |
| Specific_method | 0 / 0 | 2 / 2 | 9 / 2 | 1 / 2 |
| Instrument_type | 0 / 5 | 1 / 5 | 0 / 3 | 0 / 22 |
| Years_amended | 0 / 0 | 1 / 0 | 2 / 0 | 1 / 1 |

## Systematic error patterns

| Pattern | RAG + few-shot + rules | RAG + few-shot | saved RAG2 + rules | saved three-shot | saved v1 baseline |
|---|---|---|---|---|---|
| Framework coded as Instrument | 1 | 1 | 0 | 6 | 7 |
| Cross-cutting coded as Demand | 0 | 0 | 0 | 8 | 17 |
| Other coded as Regulatory instrument | 2 | 2 | 0 | 3 | 3 |
| Instrument types not in expert coding (total) | 8 | 20 | 19 | 12 | 209 |
| Instrument types per policy (experts: 1.2) | 1.1 | 1.5 | 1.4 | 1.1 | 7.6 |

## Core mean by input type

| Input | RAG + few-shot + rules | RAG + few-shot | saved RAG2 + rules | saved three-shot | saved v1 baseline |
|---|---|---|---|---|---|
| document (first loop) | – | – | – | 61% (n=9) | – |
| policy text | 67% (n=31) | 65% (n=31) | 63% (n=31) | – | 38% (n=31) |
| expert summary (first loop) | – | – | – | 63% (n=22) | – |

## Core mean by context method (how the document was given to the model)

| Run | RAG | RAG + introduction | RAG + own summary | full text | keyword excerpt | n/a | rag+short |
|---|---|---|---|---|---|---|---|
| RAG + few-shot + rules | 79% (n=8) | 65% (n=8) | 58% (n=6) | – | – | – | 65% (n=9) |
| RAG + few-shot | 71% (n=8) | 65% (n=8) | 56% (n=6) | – | – | – | 65% (n=9) |
| saved RAG2 + rules | 75% (n=8) | 69% (n=8) | 53% (n=6) | 56% (n=9) | – | – | – |
| saved three-shot | – | – | – | – | – | 62% (n=31) | – |
| saved v1 baseline | – | – | – | 46% (n=9) | 35% (n=22) | – | – |

## Output quality

| | RAG + few-shot + rules | RAG + few-shot | saved RAG2 + rules | saved three-shot | saved v1 baseline |
|---|---|---|---|---|---|
| Rows with labels outside the codebook | 4 | 4 | 10 | 1 | 6 |
| Rows with any validation note | 17 | 17 | 17 | 14 | 10 |
| Model errors (no answer) | 0 | 0 | 0 | 0 | 0 |

## CDR_link free text (similarity to the expert sentence)

| Run | n | ROUGE-1 F1 | ROUGE-L F1 | BLEU (corpus) |
|---|---|---|---|---|
| RAG + few-shot + rules | 31 | 0.304 | 0.239 | 4.5 |
| RAG + few-shot | 31 | 0.304 | 0.239 | 4.5 |
| saved RAG2 + rules | 31 | 0.264 | 0.211 | 4.8 |
| saved three-shot | 31 | 0.622 | 0.593 | 43.8 |
| saved v1 baseline | 31 | 0.267 | 0.210 | 4.2 |

Word-overlap metrics are only supplementary: the same content can be phrased differently.

## How to read this

- All runs are scored on the same policies against the same expert coding (gold standard).
- The confidence intervals show how much the result could move with a different sample of policies of the same size. A change whose interval includes 0 is not distinguishable from noise.
- Fixed/broken counts show whether a gain is a real shift or errors moving between policies.
- Prompt v2 rules were derived from the train split only; these policies are from the test split.
