# Ranking Algorithms

<cite>
**Referenced Files in This Document**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)

## Introduction
This document explains the ranking algorithms used in portfolio construction within the pcmEngine. It focuses on how brands are scored, grouped into portfolio universes, and then ranked with explicit tie-breaking rules. It also documents the greedy selection process that turns rankings into actionable portfolios, along with performance characteristics, memory considerations, and practical guidance for handling edge cases and large datasets.

## Project Structure
The ranking pipeline is part of a larger portfolio construction service. Key modules involved in ranking and selection are:
- Filtering and grouping: prepare universes and eligible sets
- Brand scoring: computes portfolio-fit metrics per brand
- Ranking: sorts brands by score and tie-breaks deterministically
- Greedy selection: constructs final portfolios under budget and concentration constraints

```mermaid
graph TB
FE["Filtering<br/>(core/filtering.py)"]
GR["Grouping<br/>(core/grouping.py)"]
BS["Brand Scoring<br/>(core/brand_scoring.py)"]
RK["Ranking<br/>(core/ranking.py)"]
GS["Greedy Selection<br/>(core/ranking.py)"]
PE["Portfolio Engine<br/>(services/portfolio_engine.py)"]
PE --> FE
FE --> GR
GR --> BS
BS --> RK
RK --> GS
```

**Diagram sources**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

**Section sources**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)

## Core Components
- Filtering and hard exclusions: removes products by category, brand, ASIN, variation family, approval status, and flags; records reasons for rejections.
- Parameter filters: applies min/max ranges per column for products and brands.
- Force includes: re-instates specific ASINs or all products from specific brands despite prior exclusions.
- Grouping: splits eligible products into portfolio universes by category or subcategory; optional universe filtering.
- Brand aggregation and scoring: groups by brand within each universe, prunes small brands, applies brand-level parameter filters, and computes a 6-factor portfolio-fit score.
- Ranking: sorts brands by portfolio-fit score descending with deterministic tie-breaks.
- Greedy selection: iterates the ranked brands and selects each brand if it satisfies budget, concentration, and count constraints.

**Section sources**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

## Architecture Overview
The portfolio construction pipeline is a strict one-pass cascade. Within each portfolio universe, brands are scored and ranked, then greedily selected into a final portfolio.

```mermaid
sequenceDiagram
participant WB as "Workbook"
participant PE as "PortfolioEngine"
participant FL as "Filtering"
participant GP as "Grouping"
participant SC as "Brand Scoring"
participant RK as "Ranking"
participant GD as "Greedy Selection"
WB->>PE : "Parsed workbook + config"
PE->>FL : "Hard exclusions + parameter filters"
FL-->>PE : "Eligible products + reasons"
PE->>GP : "Group by category/subcategory"
GP-->>PE : "Universe partitions"
PE->>SC : "Aggregate by brand, compute 6-factor score"
SC-->>PE : "Brands with scores"
PE->>RK : "Sort by portfolio_fit_score desc"
RK-->>PE : "Ranked brands"
PE->>GD : "Select brands under constraints"
GD-->>PE : "Final portfolio + diagnostics"
```

**Diagram sources**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

## Detailed Component Analysis

### Ranking Criteria and Tie-Breaking
- Primary criterion: portfolio_fit_score (descending).
- Deterministic tie-break sequence (applied in order when scores match to four decimal places):
  1) Higher brand_quality (Bayesian brand score)
  2) Higher eligible_product_count
  3) Higher total_revenue
  4) Lower avg_risk
  5) Alphabetical brand name (final fallback)

These rules ensure stable, predictable ordering across runs and universes.

```mermaid
flowchart TD
Start(["Start"]) --> Score["Compare portfolio_fit_score (4-decimal tolerance)"]
Score --> |Different| Order["Order by score desc"]
Score --> |Equal| TB1["Tie-break: brand_quality desc"]
TB1 --> Done1["Done"]
TB1 --> |Tied| TB2["Tie-break: eligible_product_count desc"]
TB2 --> Done2["Done"]
TB2 --> |Tied| TB3["Tie-break: total_revenue desc"]
TB3 --> Done3["Done"]
TB3 --> |Tied| TB4["Tie-break: avg_risk asc"]
TB4 --> Done4["Done"]
TB4 --> |Tied| TB5["Tie-break: brand_name asc"]
TB5 --> Done5["Done"]
```

**Diagram sources**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)

**Section sources**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

### Greedy Selection Constraints
After ranking, brands are selected in order until constraints are met:
- Budget feasibility: cumulative estimated cost ≤ remaining budget
- Concentration cap: cost/budget ≤ max_concentration
- Maximum number of brands: length(selected) < max_brands
- Rejection reasons recorded for each brand not selected

Selection is performed per universe; universes are processed independently.

**Section sources**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

### Brand Scoring Inputs and Metrics
Within each universe, brands are aggregated and scored using a 6-factor model. Factors include brand quality, consistency, revenue potential, accessibility, breadth, and risk profile. Percentile computations are performed within the universe, not globally.

Weights for the 6-factor score are maintained in the service layer and influence the final portfolio_fit_score calculation.

```mermaid
flowchart TD
U["Universe (category/subcategory)"] --> Agg["Aggregate by brand"]
Agg --> Prune["Prune small brands"]
Prune --> BrandFilters["Apply brand-level parameter filters"]
BrandFilters --> Factors["Compute 6-factor metrics"]
Factors --> Score["Compute portfolio_fit_score"]
Score --> Output["Brand with metrics"]
```

**Diagram sources**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

**Section sources**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

### Portfolio Universe Boundaries and Presentation Modes
Universes are defined by category or subcategory. Presentation mode controls whether results are shown at brand or ASIN level. These decisions shape the scope of ranking and selection.

```mermaid
graph LR
C["Category Universe"] -- "presentation=Brand" --> RB["Ranked Brands"]
C -- "presentation=ASIN" --> RA["Ranked ASINs"]
S["Subcategory Universe"] -- "presentation=Brand" --> SB["Ranked Brands"]
S -- "presentation=ASIN" --> SA["Ranked ASINs"]
```

**Diagram sources**
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)

**Section sources**
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)

### Implementation Details: Sorting Function
The ranking function:
- Rounds scores to four decimals to avoid floating-point instability
- Uses a composite sort key tuple with descending and ascending components as appropriate
- Returns a new sorted list without modifying input order externally

Key behaviors:
- Stable under repeated runs due to deterministic tie-breaks
- Efficient O(n log n) sort time and linear extra space for the returned list

**Section sources**
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

### Implementation Details: Greedy Selector
The greedy selector:
- Iterates brands in pre-ranked order
- Computes estimated cost per brand and checks budget, concentration, and count constraints
- Records rejection reasons and continues
- Operates per universe independently

**Section sources**
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

### Examples of Ranking Scenarios
- Scenario A: Category + Brand presentation
  - Universe: root category
  - Presentation: brand-level ranking
  - Outcome: ranked list of brands per category
- Scenario B: Subcategory + ASIN presentation
  - Universe: subcategory
  - Presentation: ASIN-level ranking within each subcategory
  - Outcome: ranked ASINs per subcategory
- Scenario C: Tight budget and concentration caps
  - Greedy stops early; rejection reasons capture budget/concentration violations
- Scenario D: Many ties at high score
  - Deterministic tie-breaks resolve order via brand_quality, product count, revenue, risk, and name

These scenarios illustrate how universe definition, presentation mode, and constraints jointly determine the final portfolio composition.

**Section sources**
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

## Dependency Analysis
The ranking pipeline depends on:
- Filtering and grouping for universe preparation
- Brand scoring for metrics computation
- Greedy selection for portfolio assembly
- Schema definitions for configuration and inputs

```mermaid
graph TB
F["filtering.py"] --> G["grouping.py"]
G --> S["brand_scoring.py"]
S --> R["ranking.py"]
R --> R2["ranking.py (greedy)"]
P["portfolio_engine.py"] --> F
P --> G
P --> S
P --> R
P --> R2
```

**Diagram sources**
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

**Section sources**
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

## Performance Considerations
- Sorting complexity: O(n log n) per universe; typical universes are moderate-sized (dozens to hundreds of brands).
- Memory: Sorting returns a new list; memory overhead is linear in the number of brands per universe.
- Greedy scan: O(n) per universe; negligible compared to sorting.
- Data locality: All operations are in-memory lists of dictionaries; minimal I/O.
- Scalability: For very large universes, consider:
  - Pre-aggregating metrics to reduce per-brand computation
  - Using a heap-based selection if only top-k is needed
  - Parallelizing universe processing across threads/processes

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and remedies:
- Empty or near-empty universes
  - Symptom: Few eligible brands; warnings suggest relaxing filters or budgets.
  - Action: Broaden category/brand/ASIN filters; adjust minimum thresholds.
- Ties persist across all tie-breaks
  - Symptom: Deterministic alphabetical ordering final tie-break.
  - Action: Adjust scoring weights or introduce additional tie-break criteria upstream.
- Budget underutilization
  - Symptom: Low portfolio coverage despite many candidates.
  - Action: Increase budget or relax concentration caps; review force-includes.
- Force-includes violate constraints
  - Symptom: Rejection reasons indicate budget/concentration limits.
  - Action: Review force-include list and adjust construction parameters.

Validation and tests:
- Unit tests exercise ranking behavior and tie-breaking rules.
- Integration tests cover end-to-end pipeline including filtering, grouping, scoring, ranking, and selection.

**Section sources**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

## Conclusion
The ranking algorithm in pcmEngine is designed for determinism, simplicity, and scalability. By sorting brands using a robust portfolio-fit score and a strict tie-break sequence, and then applying a straightforward greedy selection under budget and concentration constraints, the system produces consistent, interpretable portfolios. The modular pipeline enables clear diagnostics and easy tuning of constraints and scoring weights.