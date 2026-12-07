# Updated codebook (v3) vs. original codebook (v2)

- Run: 2026-12-04; model, examples, RAG and token budget as in the study, only the codebook/prompt differs
- Core mean: average over Policy_scope, Value_chain_focus, Instrument_broad, Broad_method, Specific_method, Instrument_type. *Exact*: the whole label set must match. *Jaccard*: partial overlap for the three multi-label fields.
- Test is the independent result (prompt v2 was written from train errors).

## RAG + few-shot

- Policies scored: 25; left out: 56 (row 5: v2: relevant chunks dropped; v3: relevant chunks dropped, row 60: coded in one version only, row 64: coded in one version only, row 73: coded in one version only, row 76: v2: relevant chunks dropped; v3: relevant chunks dropped, row 88: coded in one version only, row 92: coded in one version only, row 99: coded in one version only …)

### Raw model output

| Split | n | Exact v2 | Exact v3 | Change (95% CI) | Jaccard v2 | Jaccard v3 | Change (95% CI) |
|---|---|---|---|---|---|---|---|
| test | 25 | 63% | 57% | -5.3 pp (-11.3 pp to +0.7 pp) | 67% | 62% | -4.3 pp (-9.8 pp to +1.4 pp) |
| all | 25 | 63% | 57% | -5.3 pp (-11.3 pp to +0.7 pp) | 67% | 62% | -4.3 pp (-9.8 pp to +1.4 pp) |

\* the 95% interval of the change does not include 0.

Per field (test, n=25):

| Field | v2 | v3 | Fixed | Broken |
|---|---|---|---|---|
| **Policy_scope** | 96% | 100% | 1 | 0 |
| **Value_chain_focus** | 64% | 72% | 4 | 2 |
| **Instrument_broad** | 80% | 72% | 0 | 2 |
| **Broad_method** | 44% | 32% (Jaccard 0.48 → 0.36) | 0 | 3 |
| **Specific_method** | 28% | 32% (Jaccard 0.42 → 0.47) | 3 | 2 |
| **Instrument_type** | 64% | 36% (Jaccard 0.69 → 0.47) | 0 | 7 |
| Target_type | 64% | 60% | 3 | 4 |
| Target_binding | 24% | 44% | 5 | 0 |
| compliance_market_type | 92% | 88% | 1 | 2 |

Focus (test): Demand and instrument types

| | v2 | v3 |
|---|---|---|
| Demand: expert-coded / predicted | 2 / 0 | 2 / 0 |
| Demand precision | – | – |
| Demand recall | 0% | 0% |
| Demand F1 | – | – |
| Instrument_type exact | 64% | 36% |
| Instrument_type Jaccard | 0.69 | 0.47 |
| Instrument types per policy (experts: 1.1) | 1.7 | 3.2 |

### With the R1/R2 rules

| Split | n | Exact v2 | Exact v3 | Change (95% CI) | Jaccard v2 | Jaccard v3 | Change (95% CI) |
|---|---|---|---|---|---|---|---|
| test | 25 | 66% | 64% | -2.0 pp (-6.7 pp to +2.7 pp) | 69% | 68% | -1.7 pp (-5.7 pp to +2.4 pp) |
| all | 25 | 66% | 64% | -2.0 pp (-6.7 pp to +2.7 pp) | 69% | 68% | -1.7 pp (-5.7 pp to +2.4 pp) |

\* the 95% interval of the change does not include 0.

Per field (test, n=25):

| Field | v2 | v3 | Fixed | Broken |
|---|---|---|---|---|
| **Policy_scope** | 96% | 100% | 1 | 0 |
| **Value_chain_focus** | 76% | 72% | 1 | 2 |
| **Instrument_broad** | 80% | 72% | 0 | 2 |
| **Broad_method** | 44% | 32% (Jaccard 0.48 → 0.36) | 0 | 3 |
| **Specific_method** | 28% | 32% (Jaccard 0.42 → 0.47) | 3 | 2 |
| **Instrument_type** | 72% | 76% (Jaccard 0.73 → 0.78) | 1 | 0 |
| Target_type | 80% | 88% | 2 | 0 |
| Target_binding | 24% | 44% | 5 | 0 |
| compliance_market_type | 92% | 88% | 1 | 2 |

Focus (test): Demand and instrument types

| | v2 | v3 |
|---|---|---|
| Demand: expert-coded / predicted | 2 / 0 | 2 / 0 |
| Demand precision | – | – |
| Demand recall | 0% | 0% |
| Demand F1 | – | – |
| Instrument_type exact | 72% | 76% |
| Instrument_type Jaccard | 0.73 | 0.78 |
| Instrument types per policy (experts: 1.1) | 1.2 | 1.1 |

## How to read this

- The expert coding (gold standard) follows the original codebook. Where v3 changes a convention on purpose (explicit CDR targets → Demand, no title-based coding of NDCs), a lower score can mean the gold standard still follows the old rule. `disagreements.csv` lists every field where v2 and v3 differ, for expert review.
- The R1/R2 rules (NDC → Framework/Regulatory/Cross-cutting/target; Framework → target/Other) code by title, which the v3 codebook advises against; the raw results are the fair test of v3.
- With about 30 test policies, only large changes are distinguishable from noise.
