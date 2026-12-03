# Accuracy: RAG + few-shot and its control runs

- Run: 2026-12-01
- Scored: **76** of 81 selected policies, the same for every run (test 31, train 45, all 76)
- RAG + few-shot: 0 policies not coded yet, 5 without a document (rows 108, 145, 146, 187, 266), 0 model errors (counted as wrong)
- RAG only: 0 policies not coded yet, 5 without a document (rows 108, 145, 146, 187, 266), 1 model errors (counted as wrong)
- few-shot only: 0 policies not coded yet, 5 without a document (rows 108, 145, 146, 187, 266), 1 model errors (counted as wrong)

## Headline: mean exact agreement over the six core fields (95% CI)

| Split | Output | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|---|
| test (n=31) | raw | **65%** (57%–72%) | **48%** (44%–54%) | **67%** (58%–76%) |
| test (n=31) | rules | **67%** (60%–75%) | **62%** (53%–70%) | **68%** (59%–76%) |
| train (n=45) | raw | **61%** (54%–69%) | **44%** (39%–50%) | **61%** (54%–67%) |
| train (n=45) | rules | **61%** (54%–69%) | **57%** (50%–64%) | **60%** (54%–67%) |
| all (n=76) | raw | **62%** (57%–68%) | **46%** (42%–50%) | **63%** (58%–69%) |
| all (n=76) | rules | **64%** (58%–69%) | **59%** (53%–64%) | **63%** (58%–68%) |

## Effect of each part on the core mean of the combined run

| Split | Output | Effect of | Compared with | Change | 95% CI | Fixed | Broken |
|---|---|---|---|---|---|---|---|
| test | raw | adding the examples | RAG only | +16.1 pp * | +8.1 pp to +24.2 pp | 48 | 18 |
| test | raw | adding RAG | few-shot only | -2.7 pp | -9.1 pp to +3.8 pp | 9 | 14 |
| test | rules | adding the examples | RAG only | +5.4 pp | -3.8 pp to +15.1 pp | 28 | 18 |
| test | rules | adding RAG | few-shot only | -0.5 pp | -5.4 pp to +4.3 pp | 8 | 9 |
| train | raw | adding the examples | RAG only | +16.7 pp * | +9.3 pp to +23.7 pp | 65 | 20 |
| train | raw | adding RAG | few-shot only | +0.4 pp | -4.4 pp to +4.4 pp | 16 | 15 |
| train | rules | adding the examples | RAG only | +4.1 pp | -2.2 pp to +10.4 pp | 32 | 21 |
| train | rules | adding RAG | few-shot only | +1.1 pp | -3.0 pp to +4.4 pp | 14 | 11 |
| all | raw | adding the examples | RAG only | +16.4 pp * | +10.7 pp to +21.7 pp | 113 | 38 |
| all | raw | adding RAG | few-shot only | -0.9 pp | -4.4 pp to +2.6 pp | 25 | 29 |
| all | rules | adding the examples | RAG only | +4.6 pp | -0.4 pp to +9.6 pp | 60 | 39 |
| all | rules | adding RAG | few-shot only | +0.4 pp | -2.4 pp to +3.3 pp | 22 | 20 |

\* the interval does not include 0. Fixed / broken: core fields that went wrong → right / right → wrong in the combined run.

## Test: exact agreement per field

| Field | RAG + few-shot | RAG only | few-shot only | RAG + few-shot + rules | RAG only + rules | few-shot only + rules |
|---|---|---|---|---|---|---|
| **Policy_scope** | 97% | 94% | 97% | 97% | 94% | 97% |
| **Value_chain_focus** | 74% | 74% | 77% | 74% | 74% | 77% |
| **Instrument_broad** | 77% | 45% | 77% | 77% | 77% | 77% |
| Target_type | 81% | 26% | 77% | 90% | 61% | 87% |
| Target_binding | 39% | 3% | 32% | 39% | 3% | 32% |
| compliance_market_type | 94% | 94% | 94% | 94% | 94% | 94% |
| **Broad_method** | 55% | 45% | 55% | 55% | 45% | 55% |
| **Specific_method** | 26% | 23% | 29% | 26% | 23% | 29% |
| **Instrument_type** | 58% | 10% | 68% | 74% | 58% | 71% |
| Years_amended | 81% | 81% | 84% | 81% | 81% | 84% |

## Test: macro-F1 per field

| Field | RAG + few-shot | RAG only | few-shot only | RAG + few-shot + rules | RAG only + rules | few-shot only + rules |
|---|---|---|---|---|---|---|
| **Policy_scope** | 0.95 | 0.88 | 0.95 | 0.95 | 0.88 | 0.95 |
| **Value_chain_focus** | 0.53 | 0.37 | 0.43 | 0.53 | 0.37 | 0.43 |
| **Instrument_broad** | 0.54 | 0.25 | 0.65 | 0.54 | 0.41 | 0.65 |
| Target_type | 0.71 | 0.25 | 0.65 | 0.76 | 0.40 | 0.73 |
| Target_binding | 0.55 | 0.08 | 0.45 | 0.55 | 0.08 | 0.45 |
| compliance_market_type | 0.49 | 0.49 | 0.49 | 0.49 | 0.49 | 0.49 |
| **Broad_method** | 0.44 | 0.32 | 0.45 | 0.44 | 0.32 | 0.45 |
| **Specific_method** | 0.22 | 0.23 | 0.20 | 0.22 | 0.23 | 0.20 |
| **Instrument_type** | 0.49 | 0.31 | 0.52 | 0.57 | 0.37 | 0.56 |
| Years_amended | 0.13 | 0.13 | 0.13 | 0.13 | 0.13 | 0.13 |

## Train: exact agreement per field

| Field | RAG + few-shot | RAG only | few-shot only | RAG + few-shot + rules | RAG only + rules | few-shot only + rules |
|---|---|---|---|---|---|---|
| **Policy_scope** | 82% | 87% | 84% | 82% | 87% | 84% |
| **Value_chain_focus** | 84% | 87% | 76% | 84% | 87% | 76% |
| **Instrument_broad** | 62% | 51% | 69% | 62% | 76% | 69% |
| Target_type | 71% | 29% | 64% | 73% | 53% | 71% |
| Target_binding | 24% | 7% | 29% | 24% | 7% | 29% |
| compliance_market_type | 98% | 98% | 98% | 98% | 98% | 98% |
| **Broad_method** | 53% | 27% | 53% | 53% | 27% | 53% |
| **Specific_method** | 29% | 11% | 18% | 29% | 11% | 18% |
| **Instrument_type** | 56% | 4% | 64% | 58% | 58% | 62% |
| Years_amended | 89% | 82% | 87% | 89% | 82% | 87% |

## Train: macro-F1 per field

| Field | RAG + few-shot | RAG only | few-shot only | RAG + few-shot + rules | RAG only + rules | few-shot only + rules |
|---|---|---|---|---|---|---|
| **Policy_scope** | 0.56 | 0.67 | 0.65 | 0.56 | 0.67 | 0.65 |
| **Value_chain_focus** | 0.61 | 0.68 | 0.51 | 0.61 | 0.68 | 0.51 |
| **Instrument_broad** | 0.31 | 0.28 | 0.36 | 0.31 | 0.40 | 0.36 |
| Target_type | 0.61 | 0.28 | 0.54 | 0.62 | 0.41 | 0.58 |
| Target_binding | 0.37 | 0.13 | 0.41 | 0.37 | 0.13 | 0.41 |
| compliance_market_type | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 |
| **Broad_method** | 0.31 | 0.26 | 0.39 | 0.31 | 0.26 | 0.39 |
| **Specific_method** | 0.34 | 0.17 | 0.25 | 0.34 | 0.17 | 0.25 |
| **Instrument_type** | 0.38 | 0.25 | 0.42 | 0.25 | 0.36 | 0.32 |
| Years_amended | 0.33 | 0.22 | 0.22 | 0.33 | 0.22 | 0.22 |

## All: exact agreement per field

| Field | RAG + few-shot | RAG only | few-shot only | RAG + few-shot + rules | RAG only + rules | few-shot only + rules |
|---|---|---|---|---|---|---|
| **Policy_scope** | 88% | 89% | 89% | 88% | 89% | 89% |
| **Value_chain_focus** | 80% | 82% | 76% | 80% | 82% | 76% |
| **Instrument_broad** | 68% | 49% | 72% | 68% | 76% | 72% |
| Target_type | 75% | 28% | 70% | 80% | 57% | 78% |
| Target_binding | 30% | 5% | 30% | 30% | 5% | 30% |
| compliance_market_type | 96% | 96% | 96% | 96% | 96% | 96% |
| **Broad_method** | 54% | 34% | 54% | 54% | 34% | 54% |
| **Specific_method** | 28% | 16% | 22% | 28% | 16% | 22% |
| **Instrument_type** | 57% | 7% | 66% | 64% | 58% | 66% |
| Years_amended | 86% | 82% | 86% | 86% | 82% | 86% |

## All: macro-F1 per field

| Field | RAG + few-shot | RAG only | few-shot only | RAG + few-shot + rules | RAG only + rules | few-shot only + rules |
|---|---|---|---|---|---|---|
| **Policy_scope** | 0.78 | 0.77 | 0.81 | 0.78 | 0.77 | 0.81 |
| **Value_chain_focus** | 0.57 | 0.52 | 0.47 | 0.57 | 0.52 | 0.47 |
| **Instrument_broad** | 0.42 | 0.27 | 0.52 | 0.42 | 0.41 | 0.52 |
| Target_type | 0.65 | 0.27 | 0.59 | 0.68 | 0.42 | 0.64 |
| Target_binding | 0.44 | 0.11 | 0.43 | 0.44 | 0.11 | 0.43 |
| compliance_market_type | 0.33 | 0.33 | 0.33 | 0.33 | 0.33 | 0.33 |
| **Broad_method** | 0.38 | 0.28 | 0.44 | 0.38 | 0.28 | 0.44 |
| **Specific_method** | 0.30 | 0.18 | 0.23 | 0.30 | 0.18 | 0.23 |
| **Instrument_type** | 0.36 | 0.22 | 0.43 | 0.36 | 0.33 | 0.39 |
| Years_amended | 0.28 | 0.19 | 0.20 | 0.28 | 0.19 | 0.20 |

Core fields in bold. Multi-label fields: the whole label set must match.

## Core mean by document length (all scored policies, raw output)

| Document | n | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|---|
| within the token budget | 16 | 55% | 51% | 49% |
| longer than the token budget | 60 | 64% | 45% | 67% |

## How to read this

- Test is the independent result. Train is optimistic: prompt v2 was written from train errors. "All" mixes both.
- The three runs share policies, cached document text, prompt v2, model and token budget, so a difference to a control run comes from the part that was left out. A change whose interval includes 0 is not distinguishable from noise; with about 32 test policies only large effects are visible.
- `few-shot only` gets the first tokens of the document up to the same budget. For documents within the budget it sees the full text, while the RAG runs see about half of it.
- `earlier_runs/` is context, not a controlled comparison: the saved runs differ in prompt, examples, rules, RAG version, and the three-shot run often got the expert summary instead of the document.
