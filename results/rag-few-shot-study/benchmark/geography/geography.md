# Geography of the weak method fields

Question: do Broad_method and Specific_method miss more in some countries, or in some continents?

- Run: **rag-few-shot-study, 6,000-token run**. Scored policies: **76** (31 test, 45 train), the same policies in every run.
- Countries: 20, of which 20 have two or more policies (0 are a single policy).
- Continents (UN M49): Africa 3, Asia 27, Europe 21, North America 13, Oceania 2, South America 10.
- Accuracy is exact agreement of the whole label set, the same definition as `benchmark/accuracy.md`. Jaccard is partial overlap.
- Primary numbers are the RAG + few-shot run, raw output. Rules do not change either method field.
- Russia is coded as Europe and Turkey as Asia, following UN M49. The European Union is Europe.

## Answer

Broad-method accuracy varies by country. Eleven percent of its correct/incorrect variation sits between continents, which a permutation test does not separate from chance (p = 0.11). Thirty-nine percent sits between countries inside a continent (p = 0.001). The country gaps follow the expert label: Conventional CDR is exact on all 34 policies, Multiple on 7 of 34, and Novel CDR on 0 of 8. Russia is 4/4 and Germany is 0/8, inside the same continent, because Russia's four policies are Conventional CDR and Germany's eight are Multiple or Novel CDR.

Specific-method accuracy varies by continent and by country. Nineteen percent of the variation sits between continents (p = 0.008; p = 0.03 after shared documents are counted once). North America is 0/13 and Europe is 3/21, against Asia 11/27 and South America 5/10. The North America interval (0–23%) and the Asia interval (25–59%) do not overlap. Countries still differ inside continents, though that test is weaker (p = 0.07). North American policies also carry longer specific-method lists (3.2 labels on average), and exact match is 0% once a policy has three or more labels. Mean Jaccard there is still 0.39, so the model often overlaps the set and misses the exact match.

On the 31 test policies alone, neither continent gap clears chance (broad p = 0.63, specific p = 0.16). The results above use all 76 scored policies, 45 of them train.

## Continent accuracy, RAG + few-shot

| Continent | Policies | Broad method | 95% CI | Jaccard | Specific method | 95% CI | Jaccard |
|---|---|---|---|---|---|---|---|
| Africa | 3 | 100% (3/3) | 44%–100% | 1.00 | 67% (2/3) | 21%–94% | 0.83 |
| Asia | 27 | 59% (16/27) | 41%–75% | 0.59 | 41% (11/27) | 25%–59% | 0.64 |
| Europe | 21 | 38% (8/21) | 21%–59% | 0.45 | 14% (3/21) | 5%–35% | 0.31 |
| North America | 13 | 69% (9/13) | 42%–87% | 0.69 | 0% (0/13) | 0%–23% | 0.39 |
| Oceania | 2 | 0% (0/2) | 0%–66% | 0.00 | 0% (0/2) | 0%–66% | 0.08 |
| South America | 10 | 50% (5/10) | 24%–76% | 0.50 | 50% (5/10) | 24%–76% | 0.55 |

Overall: Broad method 54% (41/76), Jaccard 0.56. Specific method 28% (21/76), Jaccard 0.49.

## Does continent beat chance?

The statistic is the share of variation in the correct/incorrect outcome that sits between continents. The p-value is a permutation test (10,000 shuffles of policy outcomes, seed 42): how often a random reshuffle produces a share at least this large.

| Field | Between continents | 95th pct of shuffles | Permutation p | Between countries within continents | Country test |
|---|---|---|---|---|---|
| Broad method | 11% | 14% | 0.11 | 39% | 0.00 |
| Specific method | 19% | 14% | 0.01 | 25% | 0.07 |

A country test is identified only when shuffling outcomes inside a continent can change the result. With one policy per country it cannot: that country's accuracy is the document.

## Countries with more than one policy

These are the only places a country rate is more than a single document.

| Country | Continent | Policies | Broad method | Specific method |
|---|---|---|---|---|
| Argentina | South America | 4 | 3/4 (75%) | 4/4 (100%) |
| Australia | Oceania | 2 | 0/2 (0%) | 0/2 (0%) |
| Brazil | South America | 6 | 2/6 (33%) | 1/6 (17%) |
| Canada | North America | 4 | 1/4 (25%) | 0/4 (0%) |
| China | Asia | 7 | 7/7 (100%) | 5/7 (71%) |
| European Union | Europe | 2 | 1/2 (50%) | 0/2 (0%) |
| France | Europe | 3 | 2/3 (67%) | 1/3 (33%) |
| Germany | Europe | 8 | 0/8 (0%) | 1/8 (12%) |
| India | Asia | 3 | 2/3 (67%) | 1/3 (33%) |
| Indonesia | Asia | 5 | 3/5 (60%) | 3/5 (60%) |
| Italy | Europe | 2 | 1/2 (50%) | 0/2 (0%) |
| Japan | Asia | 2 | 0/2 (0%) | 0/2 (0%) |
| Mexico | North America | 2 | 2/2 (100%) | 0/2 (0%) |
| Republic of Korea | Asia | 3 | 2/3 (67%) | 1/3 (33%) |
| Russia | Europe | 4 | 4/4 (100%) | 1/4 (25%) |
| Saudi Arabia | Asia | 3 | 1/3 (33%) | 1/3 (33%) |
| South Africa | Africa | 3 | 3/3 (100%) | 2/3 (67%) |
| Turkey | Asia | 4 | 1/4 (25%) | 0/4 (0%) |
| United Kingdom | Europe | 2 | 0/2 (0%) | 0/2 (0%) |
| United States | North America | 7 | 6/7 (86%) | 0/7 (0%) |

Among these policies, the share of Broad-method variation that sits between countries is 51% (permutation p 0.00; 95th percentile of shuffles 37%). For Specific method: 45% (p 0.01, null 95th 38%).

## Country accuracy, all scored countries

| Continent | Country | Policies | Broad method | Specific method |
|---|---|---|---|---|
| Africa | South Africa | 3 | 3/3 | 2/3 |
| Asia | China | 7 | 7/7 | 5/7 |
| Asia | India | 3 | 2/3 | 1/3 |
| Asia | Indonesia | 5 | 3/5 | 3/5 |
| Asia | Japan | 2 | 0/2 | 0/2 |
| Asia | Republic of Korea | 3 | 2/3 | 1/3 |
| Asia | Saudi Arabia | 3 | 1/3 | 1/3 |
| Asia | Turkey | 4 | 1/4 | 0/4 |
| Europe | European Union | 2 | 1/2 | 0/2 |
| Europe | France | 3 | 2/3 | 1/3 |
| Europe | Germany | 8 | 0/8 | 1/8 |
| Europe | Italy | 2 | 1/2 | 0/2 |
| Europe | Russia | 4 | 4/4 | 1/4 |
| Europe | United Kingdom | 2 | 0/2 | 0/2 |
| North America | Canada | 4 | 1/4 | 0/4 |
| North America | Mexico | 2 | 2/2 | 0/2 |
| North America | United States | 7 | 6/7 | 0/7 |
| Oceania | Australia | 2 | 0/2 | 0/2 |
| South America | Argentina | 4 | 3/4 | 4/4 |
| South America | Brazil | 6 | 2/6 | 1/6 |

## Same continents in the other two runs

Exact-match accuracy. A continent gap that flips across runs is not a stable geography effect.

| Continent | Broad, RAG + few-shot | Broad, RAG only | Broad, few-shot only | Specific, RAG + few-shot | Specific, RAG only | Specific, few-shot only |
|---|---|---|---|---|---|---|
| Africa (n=3) | 100% | 0% | 100% | 67% | 33% | 67% |
| Asia (n=27) | 59% | 37% | 56% | 41% | 19% | 22% |
| Europe (n=21) | 38% | 29% | 48% | 14% | 10% | 29% |
| North America (n=13) | 69% | 46% | 69% | 0% | 15% | 0% |
| Oceania (n=2) | 0% | 50% | 50% | 0% | 0% | 0% |
| South America (n=10) | 50% | 30% | 30% | 50% | 20% | 30% |

## Other core fields by continent

Exact match, RAG + few-shot. Included so a continent that is simply hard to code is visible next to the method fields.

| Continent | Policy scope | Value chain focus | Instrument broad | Broad method | Specific method | Instrument type |
|---|---|---|---|---|---|---|
| Africa | 100% | 33% | 67% | 100% | 67% | 67% |
| Asia | 93% | 81% | 74% | 59% | 41% | 59% |
| Europe | 86% | 90% | 71% | 38% | 14% | 48% |
| North America | 92% | 92% | 69% | 69% | 0% | 69% |
| Oceania | 100% | 50% | 50% | 0% | 0% | 0% |
| South America | 70% | 60% | 50% | 50% | 50% | 60% |

## Gold label sets

Exact match gets harder as the expert set gets larger. If a continent has more multi-label policies, its accuracy can look worse for that reason.

| Field | Gold labels | Policies | Exact match |
|---|---|---|---|
| Broad method | 1 | 72 | 57% (41/72) |
| Broad method | 2 | 4 | 0% (0/4) |
| Specific method | 1 | 41 | 44% (18/41) |
| Specific method | 2 | 16 | 19% (3/16) |
| Specific method | 3 | 9 | 0% (0/9) |
| Specific method | 4 | 8 | 0% (0/8) |
| Specific method | 6 | 1 | 0% (0/1) |
| Specific method | 9 | 1 | 0% (0/1) |

| Continent | Mean gold Broad labels | Mean gold Specific labels |
|---|---|---|
| Africa | 1.00 | 1.33 |
| Asia | 1.00 | 1.96 |
| Europe | 1.19 | 1.38 |
| North America | 1.00 | 3.23 |
| Oceania | 1.00 | 2.50 |
| South America | 1.00 | 1.40 |

## Expert Broad_method label

Exact match, RAG + few-shot. A continent gap can be the mix of labels rather than the place.

| Expert label | Policies | Exact match |
|---|---|---|
| Conventional CDR | 34 | 100% (34/34) |
| Multiple | 34 | 21% (7/34) |
| Novel CDR | 4 | 0% (0/4) |
| Novel CDR; Enabling infrastructure | 4 | 0% (0/4) |

## Test policies only

The same continent permutation, restricted to the test split.

| Field | Policies | Exact match | Between continents | Permutation p |
|---|---|---|---|---|
| Broad method | 31 | 55% | 13% | 0.63 |
| Specific method | 31 | 26% | 26% | 0.16 |

## One row per source document

Shared documents collapsed from 76 policy rows to 69 documents. The continent permutation is rerun on the document means.

| Field | Between continents | Permutation p |
|---|---|---|
| Broad method | 13% | 0.10 |
| Specific method | 17% | 0.03 |

## Shared documents

Rows that share a source document are not independent country observations.

- Group DOC-02: European Union row 61; France row 133; Italy row 167; Germany row 292
- Group DOC-03: Canada row 115; Canada row 116
- Group DOC-04: European Union row 60; France row 131; Italy row 165; Germany row 290

## How to read this

- The Wilson intervals are wide because most continents and almost every country have a handful of policies. Overlapping intervals mean the plot does not show a reliable gap.
- The country permutation is unidentified when each country contributes one policy: reshuffling inside the continent does not change the country-level sum of squares.
- Policies without a readable document are already omitted, in every run. Train rows are in the scored set; the test-only permutation is reported beside the full one.
- Rows that share a source document are collapsed to one observation in the document check, so one text coded for several countries is not counted several times.
