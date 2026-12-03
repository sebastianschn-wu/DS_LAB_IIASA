# Significance of the differences between runs

- Split: test
- Policies coded by every run: 24

## Which policies were coded from the document

| Run | document rows | summary rows |
|---|---|---|
| RAG + few-shot | 24 | 0 |
| RAG only | 24 | 0 |
| few-shot only | 24 | 0 |

Document rows common to every run: **24** of 24 policies that any run read as a document. A link that fails in one run can succeed in another, so the per-run document subsets are not the same policies. Only the common subset is a like-for-like comparison, and the difference in subset size says nothing about the prompt.

## Agreement

### Common document rows (like for like) (n = 24)

| Field | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|
| Policy_scope | 96% | 92% | 96% |
| Value_chain_focus | 62% | 67% | 42% |
| Instrument_broad | 79% | 67% | 71% |
| Target_type | 62% | 12% | 38% |
| Target_binding | 21% | 0% | 21% |
| compliance_market_type | 92% | 96% | 79% |
| Broad_method | 46% | 54% | 50% |
| Specific_method | 25% | 17% | 12% |
| Instrument_type | 62% | 12% | 42% |
| Years_amended | 88% | 71% | 88% |
| **Mean of core fields** | **62%** | **51%** | **52%** |

### All rows, including the summary fallback (n = 24)

| Field | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|
| Policy_scope | 96% | 92% | 96% |
| Value_chain_focus | 62% | 67% | 42% |
| Instrument_broad | 79% | 67% | 71% |
| Target_type | 62% | 12% | 38% |
| Target_binding | 21% | 0% | 21% |
| compliance_market_type | 92% | 96% | 79% |
| Broad_method | 46% | 54% | 50% |
| Specific_method | 25% | 17% | 12% |
| Instrument_type | 62% | 12% | 42% |
| Years_amended | 88% | 71% | 88% |
| **Mean of core fields** | **62%** | **51%** | **52%** |

## Is the difference real?

b and c are the discordant pairs: policies only one of the two runs got right. p is the exact two-sided binomial test on them.

### McNemar: RAG + few-shot vs RAG only -- all rows (n = 24)

| Field | only RAG + few-shot | only RAG only | p (exact) |
|---|---|---|---|
| Policy_scope | 2 | 1 | 1.000 |
| Value_chain_focus | 5 | 6 | 1.000 |
| Instrument_broad | 4 | 1 | 0.375 |
| Target_type | 12 | 0 | 0.000 |
| Target_binding | 5 | 0 | 0.062 |
| compliance_market_type | 0 | 1 | 1.000 |
| Broad_method | 8 | 10 | 0.815 |
| Specific_method | 3 | 1 | 0.625 |
| Instrument_type | 12 | 0 | 0.000 |
| Years_amended | 4 | 0 | 0.125 |
| **All fields pooled** | **55** | **20** | **0.000** |

### McNemar: RAG + few-shot vs few-shot only -- all rows (n = 24)

| Field | only RAG + few-shot | only few-shot only | p (exact) |
|---|---|---|---|
| Policy_scope | 0 | 0 | 1.000 |
| Value_chain_focus | 7 | 2 | 0.180 |
| Instrument_broad | 2 | 0 | 0.500 |
| Target_type | 7 | 1 | 0.070 |
| Target_binding | 1 | 1 | 1.000 |
| compliance_market_type | 4 | 1 | 0.375 |
| Broad_method | 1 | 2 | 1.000 |
| Specific_method | 3 | 0 | 0.250 |
| Instrument_type | 6 | 1 | 0.125 |
| Years_amended | 0 | 0 | 1.000 |
| **All fields pooled** | **31** | **8** | **0.000** |

### McNemar: RAG only vs few-shot only -- all rows (n = 24)

| Field | only RAG only | only few-shot only | p (exact) |
|---|---|---|---|
| Policy_scope | 1 | 2 | 1.000 |
| Value_chain_focus | 9 | 3 | 0.146 |
| Instrument_broad | 2 | 3 | 1.000 |
| Target_type | 0 | 6 | 0.031 |
| Target_binding | 0 | 5 | 0.062 |
| compliance_market_type | 4 | 0 | 0.125 |
| Broad_method | 9 | 8 | 1.000 |
| Specific_method | 2 | 1 | 1.000 |
| Instrument_type | 0 | 7 | 0.016 |
| Years_amended | 0 | 4 | 0.125 |
| **All fields pooled** | **27** | **39** | **0.175** |

### McNemar: RAG + few-shot vs RAG only -- common document rows (n = 24)

| Field | only RAG + few-shot | only RAG only | p (exact) |
|---|---|---|---|
| Policy_scope | 2 | 1 | 1.000 |
| Value_chain_focus | 5 | 6 | 1.000 |
| Instrument_broad | 4 | 1 | 0.375 |
| Target_type | 12 | 0 | 0.000 |
| Target_binding | 5 | 0 | 0.062 |
| compliance_market_type | 0 | 1 | 1.000 |
| Broad_method | 8 | 10 | 0.815 |
| Specific_method | 3 | 1 | 0.625 |
| Instrument_type | 12 | 0 | 0.000 |
| Years_amended | 4 | 0 | 0.125 |
| **All fields pooled** | **55** | **20** | **0.000** |

### McNemar: RAG + few-shot vs few-shot only -- common document rows (n = 24)

| Field | only RAG + few-shot | only few-shot only | p (exact) |
|---|---|---|---|
| Policy_scope | 0 | 0 | 1.000 |
| Value_chain_focus | 7 | 2 | 0.180 |
| Instrument_broad | 2 | 0 | 0.500 |
| Target_type | 7 | 1 | 0.070 |
| Target_binding | 1 | 1 | 1.000 |
| compliance_market_type | 4 | 1 | 0.375 |
| Broad_method | 1 | 2 | 1.000 |
| Specific_method | 3 | 0 | 0.250 |
| Instrument_type | 6 | 1 | 0.125 |
| Years_amended | 0 | 0 | 1.000 |
| **All fields pooled** | **31** | **8** | **0.000** |

### McNemar: RAG only vs few-shot only -- common document rows (n = 24)

| Field | only RAG only | only few-shot only | p (exact) |
|---|---|---|---|
| Policy_scope | 1 | 2 | 1.000 |
| Value_chain_focus | 9 | 3 | 0.146 |
| Instrument_broad | 2 | 3 | 1.000 |
| Target_type | 0 | 6 | 0.031 |
| Target_binding | 0 | 5 | 0.062 |
| compliance_market_type | 4 | 0 | 0.125 |
| Broad_method | 9 | 8 | 1.000 |
| Specific_method | 2 | 1 | 1.000 |
| Instrument_type | 0 | 7 | 0.016 |
| Years_amended | 0 | 4 | 0.125 |
| **All fields pooled** | **27** | **39** | **0.175** |

