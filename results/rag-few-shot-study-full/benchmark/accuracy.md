# Accuracy: RAG + few-shot and its control runs

- Run: 2026-12-01
- Scored: **24** of 81 selected policies, the same for every run (test 24, all 24)
- RAG + few-shot: 51 policies not coded yet, 1 without a document (rows 145), 0 model errors (counted as wrong)
- RAG only: 51 policies not coded yet, 1 without a document (rows 145), 0 model errors (counted as wrong)
- few-shot only: 51 policies not coded yet, 1 without a document (rows 145), 0 model errors (counted as wrong)
- Omitted because the token limit was exceeded or RAG found no relevant text: 5 policies (omitted from all runs, so the runs stay comparable)
  - row 5: RAG + few-shot: relevant chunks dropped; RAG only: relevant chunks dropped
  - row 76: RAG + few-shot: relevant chunks dropped; RAG only: relevant chunks dropped
  - row 137: RAG + few-shot: relevant chunks dropped; RAG only: relevant chunks dropped
  - row 203: RAG + few-shot: RAG found no relevant text; RAG only: RAG found no relevant text; few-shot only: context window exceeded, text shortened
  - row 296: few-shot only: context window exceeded, text shortened
- few-shot only, scored policies whose document was longer than the limit (end not read): 9

## Headline: mean exact agreement over the six core fields (95% CI)

| Split | Output | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|---|
| test (n=24) | raw | **62%** (52%–70%) | **51%** (44%–60%) | **52%** (44%–60%) |
| test (n=24) | rules | **65%** (56%–73%) | **63%** (53%–74%) | **60%** (51%–69%) |
| all (n=24) | raw | **62%** (52%–70%) | **51%** (44%–60%) | **52%** (44%–60%) |
| all (n=24) | rules | **65%** (56%–73%) | **63%** (53%–74%) | **60%** (51%–69%) |

## Effect of each part on the core mean of the combined run

| Split | Output | Effect of | Compared with | Change | 95% CI | Fixed | Broken |
|---|---|---|---|---|---|---|---|
| test | raw | adding the examples | RAG only | +10.4 pp | -0.7 pp to +21.5 pp | 34 | 19 |
| test | raw | adding RAG | few-shot only | +9.7 pp * | +4.2 pp to +15.3 pp | 19 | 5 |
| test | rules | adding the examples | RAG only | +2.1 pp | -9.7 pp to +13.9 pp | 20 | 17 |
| test | rules | adding RAG | few-shot only | +4.9 pp | -0.0 pp to +10.4 pp | 9 | 2 |
| all | raw | adding the examples | RAG only | +10.4 pp | -0.7 pp to +21.5 pp | 34 | 19 |
| all | raw | adding RAG | few-shot only | +9.7 pp * | +4.2 pp to +15.3 pp | 19 | 5 |
| all | rules | adding the examples | RAG only | +2.1 pp | -9.7 pp to +13.9 pp | 20 | 17 |
| all | rules | adding RAG | few-shot only | +4.9 pp | -0.0 pp to +10.4 pp | 9 | 2 |

\* the interval does not include 0. Fixed / broken: core fields that went wrong → right / right → wrong in the combined run.

## Test: exact agreement per field

| Field | RAG + few-shot | RAG only | few-shot only | RAG + few-shot + rules | RAG only + rules | few-shot only + rules |
|---|---|---|---|---|---|---|
| **Policy_scope** | 96% | 92% | 96% | 96% | 92% | 96% |
| **Value_chain_focus** | 62% | 67% | 42% | 75% | 79% | 67% |
| **Instrument_broad** | 79% | 67% | 71% | 79% | 75% | 71% |
| Target_type | 62% | 12% | 38% | 79% | 62% | 79% |
| Target_binding | 21% | 0% | 21% | 21% | 0% | 21% |
| compliance_market_type | 92% | 96% | 79% | 92% | 96% | 79% |
| **Broad_method** | 46% | 54% | 50% | 46% | 54% | 50% |
| **Specific_method** | 25% | 17% | 12% | 25% | 17% | 12% |
| **Instrument_type** | 62% | 12% | 42% | 71% | 62% | 67% |
| Years_amended | 88% | 71% | 88% | 88% | 71% | 88% |

## Test: macro-F1 per field

| Field | RAG + few-shot | RAG only | few-shot only | RAG + few-shot + rules | RAG only + rules | few-shot only + rules |
|---|---|---|---|---|---|---|
| **Policy_scope** | 0.93 | 0.81 | 0.93 | 0.93 | 0.81 | 0.93 |
| **Value_chain_focus** | 0.33 | 0.48 | 0.25 | 0.38 | 0.62 | 0.34 |
| **Instrument_broad** | 0.69 | 0.59 | 0.54 | 0.69 | 0.63 | 0.54 |
| Target_type | 0.49 | 0.15 | 0.37 | 0.54 | 0.39 | 0.56 |
| Target_binding | 0.33 | 0.00 | 0.33 | 0.33 | 0.00 | 0.33 |
| compliance_market_type | 0.49 | 0.50 | 0.45 | 0.49 | 0.50 | 0.45 |
| **Broad_method** | 0.33 | 0.26 | 0.39 | 0.33 | 0.26 | 0.39 |
| **Specific_method** | 0.18 | 0.12 | 0.26 | 0.18 | 0.12 | 0.26 |
| **Instrument_type** | 0.40 | 0.38 | 0.30 | 0.50 | 0.47 | 0.47 |
| Years_amended | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

## All: exact agreement per field

| Field | RAG + few-shot | RAG only | few-shot only | RAG + few-shot + rules | RAG only + rules | few-shot only + rules |
|---|---|---|---|---|---|---|
| **Policy_scope** | 96% | 92% | 96% | 96% | 92% | 96% |
| **Value_chain_focus** | 62% | 67% | 42% | 75% | 79% | 67% |
| **Instrument_broad** | 79% | 67% | 71% | 79% | 75% | 71% |
| Target_type | 62% | 12% | 38% | 79% | 62% | 79% |
| Target_binding | 21% | 0% | 21% | 21% | 0% | 21% |
| compliance_market_type | 92% | 96% | 79% | 92% | 96% | 79% |
| **Broad_method** | 46% | 54% | 50% | 46% | 54% | 50% |
| **Specific_method** | 25% | 17% | 12% | 25% | 17% | 12% |
| **Instrument_type** | 62% | 12% | 42% | 71% | 62% | 67% |
| Years_amended | 88% | 71% | 88% | 88% | 71% | 88% |

## All: macro-F1 per field

| Field | RAG + few-shot | RAG only | few-shot only | RAG + few-shot + rules | RAG only + rules | few-shot only + rules |
|---|---|---|---|---|---|---|
| **Policy_scope** | 0.93 | 0.81 | 0.93 | 0.93 | 0.81 | 0.93 |
| **Value_chain_focus** | 0.33 | 0.48 | 0.25 | 0.38 | 0.62 | 0.34 |
| **Instrument_broad** | 0.69 | 0.59 | 0.54 | 0.69 | 0.63 | 0.54 |
| Target_type | 0.49 | 0.15 | 0.37 | 0.54 | 0.39 | 0.56 |
| Target_binding | 0.33 | 0.00 | 0.33 | 0.33 | 0.00 | 0.33 |
| compliance_market_type | 0.49 | 0.50 | 0.45 | 0.49 | 0.50 | 0.45 |
| **Broad_method** | 0.33 | 0.26 | 0.39 | 0.33 | 0.26 | 0.39 |
| **Specific_method** | 0.18 | 0.12 | 0.26 | 0.18 | 0.12 | 0.26 |
| **Instrument_type** | 0.40 | 0.38 | 0.30 | 0.50 | 0.47 | 0.47 |
| Years_amended | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

Core fields in bold. Multi-label fields: the whole label set must match.

## Core mean by document length (all scored policies, raw output)

| Document | n | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|---|
| sent in full (up to 6,000 tokens) | 8 | 60% | 54% | 56% |
| longer, RAG passages | 16 | 62% | 50% | 50% |

## How to read this

- Test is the independent result. Train is optimistic: prompt v2 was written from train errors. "All" mixes both.
- The three runs share policies, cached document text, prompt v2, model and token budget, so a difference to a control run comes from the part that was left out. A change whose interval includes 0 is not distinguishable from noise; with about 32 test policies only large effects are visible.
- All runs may use up to 24,000 tokens of document text. RAG runs get all relevant chunks of the whole document; `few-shot only` gets the first tokens. Documents up to 6,000 tokens are sent in full in every run.
- Omitting rows removes the longest and some unreadable documents, so the scores describe documents that fit and can be read.
- `earlier_runs/` is context, not a controlled comparison: the saved runs differ in prompt, examples, rules, RAG version, and the three-shot run often got the expert summary instead of the document.
