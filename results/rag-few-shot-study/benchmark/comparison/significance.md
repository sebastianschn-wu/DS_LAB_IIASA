# Significance of the differences between runs

- Split: test
- Policies coded by every run: 31

## Which policies were coded from the document

| Run | document rows | summary rows |
|---|---|---|
| RAG + few-shot | 31 | 0 |
| RAG only | 31 | 0 |
| few-shot only | 31 | 0 |

Document rows common to every run: **31** of 31 policies that any run read as a document. A link that fails in one run can succeed in another, so the per-run document subsets are not the same policies. Only the common subset is a like-for-like comparison, and the difference in subset size says nothing about the prompt.

## Agreement

### Common document rows (like for like) (n = 31)

| Field | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|
| Policy_scope | 97% | 94% | 97% |
| Value_chain_focus | 74% | 74% | 77% |
| Instrument_broad | 77% | 45% | 77% |
| Target_type | 81% | 26% | 77% |
| Target_binding | 39% | 3% | 32% |
| compliance_market_type | 94% | 94% | 94% |
| Broad_method | 55% | 45% | 55% |
| Specific_method | 26% | 23% | 29% |
| Instrument_type | 58% | 10% | 68% |
| Years_amended | 81% | 81% | 84% |
| **Mean of core fields** | **65%** | **48%** | **67%** |

### All rows, including the summary fallback (n = 31)

| Field | RAG + few-shot | RAG only | few-shot only |
|---|---|---|---|
| Policy_scope | 97% | 94% | 97% |
| Value_chain_focus | 74% | 74% | 77% |
| Instrument_broad | 77% | 45% | 77% |
| Target_type | 81% | 26% | 77% |
| Target_binding | 39% | 3% | 32% |
| compliance_market_type | 94% | 94% | 94% |
| Broad_method | 55% | 45% | 55% |
| Specific_method | 26% | 23% | 29% |
| Instrument_type | 58% | 10% | 68% |
| Years_amended | 81% | 81% | 84% |
| **Mean of core fields** | **65%** | **48%** | **67%** |

## Is the difference real?

b and c are the discordant pairs: policies only one of the two runs got right. p is the exact two-sided binomial test on them.

### McNemar: RAG + few-shot vs RAG only -- all rows (n = 31)

| Field | only RAG + few-shot | only RAG only | p (exact) |
|---|---|---|---|
| Policy_scope | 2 | 1 | 1.000 |
| Value_chain_focus | 2 | 2 | 1.000 |
| Instrument_broad | 12 | 2 | 0.013 |
| Target_type | 18 | 1 | 0.000 |
| Target_binding | 11 | 0 | 0.001 |
| compliance_market_type | 0 | 0 | 1.000 |
| Broad_method | 11 | 8 | 0.648 |
| Specific_method | 5 | 4 | 1.000 |
| Instrument_type | 16 | 1 | 0.000 |
| Years_amended | 0 | 0 | 1.000 |
| **All fields pooled** | **77** | **19** | **0.000** |

### McNemar: RAG + few-shot vs few-shot only -- all rows (n = 31)

| Field | only RAG + few-shot | only few-shot only | p (exact) |
|---|---|---|---|
| Policy_scope | 0 | 0 | 1.000 |
| Value_chain_focus | 1 | 2 | 1.000 |
| Instrument_broad | 2 | 2 | 1.000 |
| Target_type | 4 | 3 | 1.000 |
| Target_binding | 2 | 0 | 0.500 |
| compliance_market_type | 0 | 0 | 1.000 |
| Broad_method | 2 | 2 | 1.000 |
| Specific_method | 2 | 3 | 1.000 |
| Instrument_type | 2 | 5 | 0.453 |
| Years_amended | 0 | 1 | 1.000 |
| **All fields pooled** | **15** | **18** | **0.728** |

### McNemar: RAG only vs few-shot only -- all rows (n = 31)

| Field | only RAG only | only few-shot only | p (exact) |
|---|---|---|---|
| Policy_scope | 1 | 2 | 1.000 |
| Value_chain_focus | 1 | 2 | 1.000 |
| Instrument_broad | 4 | 14 | 0.031 |
| Target_type | 0 | 16 | 0.000 |
| Target_binding | 0 | 9 | 0.004 |
| compliance_market_type | 0 | 0 | 1.000 |
| Broad_method | 7 | 10 | 0.629 |
| Specific_method | 4 | 6 | 0.754 |
| Instrument_type | 1 | 19 | 0.000 |
| Years_amended | 0 | 1 | 1.000 |
| **All fields pooled** | **18** | **79** | **0.000** |

### McNemar: RAG + few-shot vs RAG only -- common document rows (n = 31)

| Field | only RAG + few-shot | only RAG only | p (exact) |
|---|---|---|---|
| Policy_scope | 2 | 1 | 1.000 |
| Value_chain_focus | 2 | 2 | 1.000 |
| Instrument_broad | 12 | 2 | 0.013 |
| Target_type | 18 | 1 | 0.000 |
| Target_binding | 11 | 0 | 0.001 |
| compliance_market_type | 0 | 0 | 1.000 |
| Broad_method | 11 | 8 | 0.648 |
| Specific_method | 5 | 4 | 1.000 |
| Instrument_type | 16 | 1 | 0.000 |
| Years_amended | 0 | 0 | 1.000 |
| **All fields pooled** | **77** | **19** | **0.000** |

### McNemar: RAG + few-shot vs few-shot only -- common document rows (n = 31)

| Field | only RAG + few-shot | only few-shot only | p (exact) |
|---|---|---|---|
| Policy_scope | 0 | 0 | 1.000 |
| Value_chain_focus | 1 | 2 | 1.000 |
| Instrument_broad | 2 | 2 | 1.000 |
| Target_type | 4 | 3 | 1.000 |
| Target_binding | 2 | 0 | 0.500 |
| compliance_market_type | 0 | 0 | 1.000 |
| Broad_method | 2 | 2 | 1.000 |
| Specific_method | 2 | 3 | 1.000 |
| Instrument_type | 2 | 5 | 0.453 |
| Years_amended | 0 | 1 | 1.000 |
| **All fields pooled** | **15** | **18** | **0.728** |

### McNemar: RAG only vs few-shot only -- common document rows (n = 31)

| Field | only RAG only | only few-shot only | p (exact) |
|---|---|---|---|
| Policy_scope | 1 | 2 | 1.000 |
| Value_chain_focus | 1 | 2 | 1.000 |
| Instrument_broad | 4 | 14 | 0.031 |
| Target_type | 0 | 16 | 0.000 |
| Target_binding | 0 | 9 | 0.004 |
| compliance_market_type | 0 | 0 | 1.000 |
| Broad_method | 7 | 10 | 0.629 |
| Specific_method | 4 | 6 | 0.754 |
| Instrument_type | 1 | 19 | 0.000 |
| Years_amended | 0 | 1 | 1.000 |
| **All fields pooled** | **18** | **79** | **0.000** |

