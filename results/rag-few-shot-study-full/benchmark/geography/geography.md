# Geography of the weak method fields

Question: do Broad_method and Specific_method miss more in some countries, or in some continents?

- Scored policies: **24** test policies, the same 24 in every run of rag-few-shot-study-full (coded 2026-12-01, qwen2.5).
- Countries: 17, of which 6 have two or more policies (11 are a single policy).
- Continents (UN M49): Africa 1, Asia 7, Europe 6, North America 6, South America 4.
- Accuracy is exact agreement of the whole label set, the same definition as `benchmark/accuracy.md`. Jaccard is partial overlap.
- Primary numbers are the RAG + few-shot run, raw output. Rules do not change either method field.
- Russia is coded as Europe and Turkey as Asia, following UN M49. The European Union is Europe.

## Answer

Broad method does not cluster by continent: 15% of the correct/incorrect variation sits between continents, and 37% arises from a random reshuffle at least 5% of the time (permutation p 0.48). Specific method does not cluster by continent: 27% of the correct/incorrect variation sits between continents, and 35% arises from a random reshuffle at least 5% of the time (permutation p 0.20). The 6 countries with two or more policies also do not differ from each other beyond chance, on either field. Most of the spread is single policies: 11 of 17 countries contribute one document, so a country rate there is that document being right or wrong, not a country pattern.

## Continent accuracy, RAG + few-shot

| Continent | Policies | Broad method | 95% CI | Jaccard | Specific method | 95% CI | Jaccard |
|---|---|---|---|---|---|---|---|
| Africa | 1 | 100% (1/1) | 21%–100% | 1.00 | 100% (1/1) | 21%–100% | 1.00 |
| Asia | 7 | 57% (4/7) | 25%–84% | 0.57 | 43% (3/7) | 16%–75% | 0.61 |
| Europe | 6 | 17% (1/6) | 3%–56% | 0.25 | 0% (0/6) | 0%–39% | 0.14 |
| North America | 6 | 50% (3/6) | 19%–81% | 0.50 | 17% (1/6) | 3%–56% | 0.40 |
| South America | 4 | 50% (2/4) | 15%–85% | 0.50 | 25% (1/4) | 5%–70% | 0.25 |

Overall: Broad method 46% (11/24), Jaccard 0.48. Specific method 25% (6/24), Jaccard 0.40.

## Does continent beat chance?

The statistic is the share of variation in the correct/incorrect outcome that sits between continents. The p-value is a permutation test (10,000 shuffles of policy outcomes, seed 42): how often a random reshuffle produces a share at least this large.

| Field | Between continents | 95th pct of shuffles | Permutation p | Between countries within continents | Country test |
|---|---|---|---|---|---|
| Broad method | 15% | 37% | 0.48 | 68% | 0.08 |
| Specific method | 27% | 35% | 0.20 | 51% | 0.31 |

A country test is identified only when shuffling outcomes inside a continent can change the result. With one policy per country it cannot: that country's accuracy is the document.

## Countries with more than one policy

These are the only places a country rate is more than a single document.

| Country | Continent | Policies | Broad method | Specific method |
|---|---|---|---|---|
| Argentina | South America | 2 | 1/2 (50%) | 1/2 (50%) |
| Brazil | South America | 2 | 1/2 (50%) | 0/2 (0%) |
| Canada | North America | 3 | 0/3 (0%) | 0/3 (0%) |
| China | Asia | 2 | 2/2 (100%) | 1/2 (50%) |
| Germany | Europe | 2 | 0/2 (0%) | 0/2 (0%) |
| United States | North America | 2 | 2/2 (100%) | 0/2 (0%) |

Among these policies, the share of Broad-method variation that sits between countries is 69% (permutation p 0.11; 95th percentile of shuffles 69%). For Specific method: 41% (p 0.61, null 95th 100%).

## Country accuracy, all scored countries

| Continent | Country | Policies | Broad method | Specific method |
|---|---|---|---|---|
| Africa | South Africa | 1 | 1/1 | 1/1 |
| Asia | China | 2 | 2/2 | 1/2 |
| Asia | India | 1 | 1/1 | 1/1 |
| Asia | Indonesia | 1 | 1/1 | 1/1 |
| Asia | Japan | 1 | 0/1 | 0/1 |
| Asia | Republic of Korea | 1 | 0/1 | 0/1 |
| Asia | Saudi Arabia | 1 | 0/1 | 0/1 |
| Europe | European Union | 1 | 0/1 | 0/1 |
| Europe | France | 1 | 0/1 | 0/1 |
| Europe | Germany | 2 | 0/2 | 0/2 |
| Europe | Italy | 1 | 0/1 | 0/1 |
| Europe | Russia | 1 | 1/1 | 0/1 |
| North America | Canada | 3 | 0/3 | 0/3 |
| North America | Mexico | 1 | 1/1 | 1/1 |
| North America | United States | 2 | 2/2 | 0/2 |
| South America | Argentina | 2 | 1/2 | 1/2 |
| South America | Brazil | 2 | 1/2 | 0/2 |

## Same continents in the other two runs

Exact-match accuracy. A continent gap that flips across runs is not a stable geography effect.

| Continent | Broad, RAG + few-shot | Broad, RAG only | Broad, few-shot only | Specific, RAG + few-shot | Specific, RAG only | Specific, few-shot only |
|---|---|---|---|---|---|---|
| Africa (n=1) | 100% | 0% | 100% | 100% | 100% | 0% |
| Asia (n=7) | 57% | 57% | 57% | 43% | 43% | 43% |
| Europe (n=6) | 17% | 67% | 50% | 0% | 0% | 0% |
| North America (n=6) | 50% | 67% | 50% | 17% | 0% | 0% |
| South America (n=4) | 50% | 25% | 25% | 25% | 0% | 0% |

## Other core fields by continent

Exact match, RAG + few-shot. Included so a continent that is simply hard to code is visible next to the method fields.

| Continent | Policy scope | Value chain focus | Instrument broad | Broad method | Specific method | Instrument type |
|---|---|---|---|---|---|---|
| Africa | 100% | 0% | 100% | 100% | 100% | 100% |
| Asia | 100% | 86% | 71% | 57% | 43% | 43% |
| Europe | 100% | 50% | 100% | 17% | 0% | 67% |
| North America | 83% | 50% | 67% | 50% | 17% | 67% |
| South America | 100% | 75% | 75% | 50% | 25% | 75% |

## Gold label sets

Exact match gets harder as the expert set gets larger. If a continent has more multi-label policies, its accuracy can look worse for that reason.

| Field | Gold labels | Policies | Exact match |
|---|---|---|---|
| Broad method | 1 | 23 | 48% (11/23) |
| Broad method | 2 | 1 | 0% (0/1) |
| Specific method | 1 | 14 | 36% (5/14) |
| Specific method | 2 | 6 | 17% (1/6) |
| Specific method | 3 | 2 | 0% (0/2) |
| Specific method | 4 | 1 | 0% (0/1) |
| Specific method | 9 | 1 | 0% (0/1) |

| Continent | Mean gold Broad labels | Mean gold Specific labels |
|---|---|---|
| Africa | 1.00 | 1.00 |
| Asia | 1.00 | 1.71 |
| Europe | 1.17 | 1.33 |
| North America | 1.00 | 3.17 |
| South America | 1.00 | 1.25 |

## Shared documents

Rows that share a source document are not independent country observations.

- Group DOC-02: European Union row 61; France row 133; Italy row 167; Germany row 292
- Group DOC-03: Canada row 115; Canada row 116

## How to read this

- The Wilson intervals are wide because most continents and almost every country have a handful of policies. Overlapping intervals mean the plot does not show a reliable gap.
- The country permutation is unidentified when each country contributes one policy: reshuffling inside the continent does not change the country-level sum of squares.
- Documents that exceeded the token limit, or for which RAG found no relevant text, are already omitted from these 24, in every run.
