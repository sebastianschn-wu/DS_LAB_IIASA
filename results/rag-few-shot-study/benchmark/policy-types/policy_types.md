# Policy types and the weak method fields

Question: do Broad_method and Specific_method miss more in some CDR policy types than in others?

- Run: **rag-few-shot-study, 6,000-token run**. Scored policies: **76** (31 test, 45 train).
- Types: the 31 CDR policy categories in `src/scripts/cdr-categories/categories.py`, one category per policy, in five groups. Assigned from the title, the expert CDR link and the expert coding, not from the model output.
- Accuracy is exact agreement of the whole label set. Jaccard is partial overlap.
- Primary numbers are the RAG + few-shot run, raw output. Rules do not change either method field.

## Answer

The five groups are a coarse cut. Broad method does not separate them beyond chance (10% of the variation, p = 0.08). Specific method does (15%, p = 0.02; p = 0.04 when a shared document is counted once). Sixty of the 76 policies are targets and strategies, so the other groups are three to six policies each.

The categories inside those groups do separate, on both fields (broad p = 0.015, specific p = 0.005). Inside targets and strategies, land strategies are exact on both fields (4/4), and each of those policies has one conventional method. REDD+ plans are 3/3 on broad method and 2/3 on specific method. Adaptation, biodiversity and desertification plans are 4/4 on broad method and 0/4 on specific method: the broad label is Conventional CDR, and the model changes one method in the specific set. NDCs, 36 policies, are 17/36 on broad method and 7/36 on specific method. Economy-wide strategies are 4/9 and 1/9. Twenty-three of the 36 NDCs, and 7 of the 9 economy-wide strategies, have the expert broad label Multiple, which the earlier geography note found exact on only 7 of 34 policies.

Outside that group, the small categories sit at the extremes. MRV and accounting rules are 2/2 on both fields. Public purchasing and contracts for difference are 0/2 on both, and compliance markets are 0/2 on both. On the 31 test policies alone, the group gap does not clear chance (broad p = 0.36, specific p = 0.10).

## Accuracy by group, RAG + few-shot

| Group | Policies | Broad method | 95% CI | Jaccard | Specific method | 95% CI | Jaccard |
|---|---|---|---|---|---|---|---|
| A. Targets and strategies | 60 | 55% (33/60) | 42%–67% | 0.56 | 23% (14/60) | 14%–35% | 0.47 |
| B. Financial measures | 6 | 67% (4/6) | 30%–90% | 0.75 | 50% (3/6) | 19%–81% | 0.64 |
| C. Carbon markets | 3 | 0% (0/3) | 0%–56% | 0.00 | 0% (0/3) | 0%–56% | 0.00 |
| D. Regulation and safeguards | 4 | 25% (1/4) | 5%–70% | 0.38 | 25% (1/4) | 5%–70% | 0.44 |
| E. Measurement, information and integrity | 3 | 100% (3/3) | 44%–100% | 1.00 | 100% (3/3) | 44%–100% | 1.00 |

Overall: Broad method 54% (41/76), Jaccard 0.56. Specific method 28% (21/76), Jaccard 0.49.

## Does policy type beat chance?

The statistic is the share of variation in the correct/incorrect outcome that sits between the five groups, and between categories inside a group. Permutation test, 10,000 shuffles, seed 42.

| Field | Between groups | 95th pct of shuffles | Permutation p | Between categories within groups | Category test |
|---|---|---|---|---|---|
| Broad method | 10% | 11% | 0.08 | 28% | 0.01 |
| Specific method | 15% | 12% | 0.02 | 35% | 0.00 |

## Categories with at least two policies

| Group | Category | Policies | Broad method | Specific method | Expert Conventional CDR | Expert Multiple |
|---|---|---|---|---|---|---|
| A. Targets and strategies | NDCs | 36 | 17/36 (47%) | 7/36 (19%) | 13/36 | 23/36 |
| A. Targets and strategies | Economy-wide strategies | 9 | 4/9 (44%) | 1/9 (11%) | 2/9 | 7/9 |
| A. Targets and strategies | Dedicated CDR strategies | 2 | 1/2 (50%) | 0/2 (0%) | 0/2 | 2/2 |
| A. Targets and strategies | Land strategies | 4 | 4/4 (100%) | 4/4 (100%) | 4/4 | 0/4 |
| A. Targets and strategies | REDD+ and forest conservation plans | 3 | 3/3 (100%) | 2/3 (67%) | 3/3 | 0/3 |
| A. Targets and strategies | Adaptation, biodiversity, desertification plans | 4 | 4/4 (100%) | 0/4 (0%) | 4/4 | 0/4 |
| B. Financial measures | Planting and restoration funding | 2 | 2/2 (100%) | 1/2 (50%) | 2/2 | 0/2 |
| B. Financial measures | Public purchasing and CfDs | 2 | 0/2 (0%) | 0/2 (0%) | 0/2 | 0/2 |
| C. Carbon markets | Compliance markets and carbon taxes | 2 | 0/2 (0%) | 0/2 (0%) | 0/2 | 1/2 |
| E. Measurement, information and integrity | MRV and accounting rules | 2 | 2/2 (100%) | 2/2 (100%) | 2/2 | 0/2 |

Among categories with two or more policies, the share of Broad-method variation that sits between categories is 28% (permutation p 0.01). For Specific method: 39% (p 0.00).

## One row per source document

Shared documents collapsed from 76 policy rows to 69 documents.

| Field | Between groups | Permutation p |
|---|---|---|
| Broad method | 12% | 0.07 |
| Specific method | 14% | 0.04 |

## Test policies only

| Field | Policies | Exact match | Between groups | Permutation p |
|---|---|---|---|---|
| Broad method | 31 | 55% | 15% | 0.36 |
| Specific method | 31 | 26% | 24% | 0.10 |

## Categories with one scored policy

| Group | Category | Broad method | Specific method |
|---|---|---|---|
| A | Industry and CCUS strategies | 0/1 | 0/1 |
| A | Biomass and mineral input strategies | 0/1 | 0/1 |
| B | Farmer support and ecosystem payments | 1/1 | 1/1 |
| B | Research, development, demonstration | 1/1 | 1/1 |
| C | Crediting and certification | 0/1 | 0/1 |
| D | CO2 capture, transport and storage rules | 0/1 | 1/1 |
| D | Forest, soil, peat and nature protection | 1/1 | 0/1 |
| D | Rules for CDR at sea | 0/1 | 0/1 |
| D | Soil input rules | 0/1 | 0/1 |
| E | Technical assistance and catalogues | 1/1 | 1/1 |

## How to read this

- Targets and strategies hold most of the 76 policies, and NDCs hold most of that group. The other four groups are a handful of policies each, so their bars have wide intervals.
- A category was assigned from the expert sheet. The accuracy is still the model's method labels against those experts, so the comparison is which policy types the model codes correctly.
- Conventional CDR was exact on every policy in the geography analysis of this run. A category that is mostly Conventional CDR will look accurate for that reason.
