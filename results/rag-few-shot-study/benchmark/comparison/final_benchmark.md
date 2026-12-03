# Final benchmark

- Policies: **31**, the same for every run (all policies, test split)
- Runs: `RAG + few-shot`, `RAG only`, `few-shot only`; comparisons are against `RAG + few-shot`
- Run: 2026-12-01; confidence intervals: 95% bootstrap over policies (2000 draws)

## Headline: mean exact agreement over the six core fields

| Run | Core mean | 95% CI | Change vs. RAG + few-shot | 95% CI of change | Fixed | Broken |
|---|---|---|---|---|---|---|
| RAG + few-shot | **65%** | 57%–72% | – | – | – | – |
| RAG only | **48%** | 44%–54% | -16 pp * | -24.2 pp to -8.1 pp | 18 | 48 |
| few-shot only | **67%** | 58%–76% | +3 pp | -3.8 pp to +9.1 pp | 14 | 9 |

\* the 95% CI of the change does not include 0. Fixed/broken: core field results that went wrong → right / right → wrong compared with the reference run.

## Per field: exact agreement

| Field | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|
| **Policy_scope** | 97% | 94% | 97% |
| **Value_chain_focus** | 74% | 74% | 77% |
| **Instrument_broad** | 77% | 45% | 77% |
| Target_type | 81% | 26% | 77% |
| Target_binding | 39% | 3% | 32% |
| compliance_market_type | 94% | 94% | 94% |
| **Broad_method** | 55% | 45% | 55% |
| **Specific_method** | 26% | 23% | 29% |
| **Instrument_type** | 58% | 10% | 68% |
| Years_amended | 81% | 81% | 84% |

Core fields in bold. Multi-label fields: the whole label set must match.

## Per field: macro-F1 (single) and Jaccard / micro-F1 (multi-label)

| Field | Metric | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|---|
| Policy_scope | macro_f1 | 0.95 | 0.88 | 0.95 |
| Value_chain_focus | macro_f1 | 0.53 | 0.37 | 0.43 |
| Instrument_broad | macro_f1 | 0.54 | 0.25 | 0.65 |
| Target_type | macro_f1 | 0.71 | 0.25 | 0.65 |
| Target_binding | macro_f1 | 0.55 | 0.08 | 0.45 |
| compliance_market_type | macro_f1 | 0.49 | 0.49 | 0.49 |
| Broad_method | jaccard | 0.58 | 0.52 | 0.58 |
| Broad_method | micro_f1 | 0.59 | 0.52 | 0.59 |
| Broad_method | macro_f1 | 0.44 | 0.32 | 0.45 |
| Specific_method | jaccard | 0.47 | 0.38 | 0.46 |
| Specific_method | micro_f1 | 0.47 | 0.33 | 0.44 |
| Specific_method | macro_f1 | 0.22 | 0.23 | 0.20 |
| Instrument_type | jaccard | 0.68 | 0.32 | 0.72 |
| Instrument_type | micro_f1 | 0.63 | 0.29 | 0.65 |
| Instrument_type | macro_f1 | 0.49 | 0.31 | 0.52 |
| Years_amended | jaccard | 0.82 | 0.82 | 0.85 |
| Years_amended | micro_f1 | 0.17 | 0.20 | 0.14 |
| Years_amended | macro_f1 | 0.13 | 0.13 | 0.13 |

## Fixed / broken per field (vs. RAG + few-shot)

| Field | RAG only fixed / broken | few-shot only fixed / broken |
|---|---|---|
| Policy_scope | 1 / 2 | 0 / 0 |
| Value_chain_focus | 2 / 2 | 2 / 1 |
| Instrument_broad | 2 / 12 | 2 / 2 |
| Target_type | 1 / 18 | 3 / 4 |
| Target_binding | 0 / 11 | 0 / 2 |
| compliance_market_type | 0 / 0 | 0 / 0 |
| Broad_method | 8 / 11 | 2 / 2 |
| Specific_method | 4 / 5 | 3 / 2 |
| Instrument_type | 1 / 16 | 5 / 2 |
| Years_amended | 0 / 0 | 1 / 0 |

## Systematic error patterns

| Pattern | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|
| Framework coded as Instrument | 1 | 0 | 1 |
| Cross-cutting coded as Demand | 0 | 0 | 0 |
| Other coded as Regulatory instrument | 2 | 1 | 2 |
| Instrument types not in expert coding (total) | 20 | 125 | 16 |
| Instrument types per policy (experts: 1.2) | 1.5 | 4.9 | 1.3 |

## Core mean by input type

| Input | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|
| policy text | 65% (n=31) | 48% (n=31) | 67% (n=31) |

## Core mean by context method (how the document was given to the model)

| Run | RAG | RAG + introduction | RAG + own summary | beginning | full text | rag+short |
|---|---|---|---|---|---|---|
| RAG + few-shot | 71% (n=8) | 65% (n=8) | 56% (n=6) | – | – | 65% (n=9) |
| RAG only | 50% (n=8) | 46% (n=8) | 47% (n=6) | – | – | 50% (n=9) |
| few-shot only | – | – | – | 70% (n=22) | 59% (n=9) | – |

## Output quality

| | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|
| Rows with labels outside the codebook | 4 | 8 | 2 |
| Rows with any validation note | 17 | 14 | 17 |
| Model errors (no answer) | 0 | 0 | 0 |

## CDR_link free text (similarity to the expert sentence)

| Run | n | ROUGE-1 F1 | ROUGE-L F1 | BLEU (corpus) |
|---|---|---|---|---|
| RAG + few-shot | 31 | 0.304 | 0.239 | 4.5 |
| RAG only | 31 | 0.263 | 0.206 | 4.1 |
| few-shot only | 31 | 0.339 | 0.280 | 5.8 |

Word-overlap metrics are only supplementary: the same content can be phrased differently.

## How to read this

- All runs are scored on the same policies against the same expert coding (gold standard).
- The confidence intervals show how much the result could move with a different sample of policies of the same size. A change whose interval includes 0 is not distinguishable from noise.
- Fixed/broken counts show whether a gain is a real shift or errors moving between policies.
- Prompt v2 rules were derived from the train split only; these policies are from the test split.
