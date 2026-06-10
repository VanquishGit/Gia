# Brand Scoring Algorithms

<cite>
**Referenced Files in This Document**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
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
10. [Appendices](#appendices)

## Introduction
This document explains the brand scoring algorithms used to evaluate and rank brands for portfolio construction. It details the six-factor scoring methodology, the compute_brand_portfolio_fit function implementation, weight configuration, and Bayesian shrinkage techniques. It also documents the mathematical models behind each factor, normalization processes, aggregation strategies, and provides practical examples for weight adjustment, factor interpretation, and scoring visualization. Finally, it addresses the statistical foundations and performance characteristics of the scoring system.

## Project Structure
The brand scoring pipeline is implemented in the pcmEngine backend and integrates with workbook parsing and portfolio building services. Key modules include:
- Core scoring logic: compute_brand_portfolio_fit and percentile_rank_of
- Data structures: BrandGroup and workbook schemas
- Portfolio engine: orchestration of filtering, grouping, scoring, ranking, and selection
- API routes: endpoints to parse workbooks and build/export portfolios

```mermaid
graph TB
subgraph "API Layer"
Routes["routes_portfolios.py"]
end
subgraph "Services"
Engine["portfolio_engine.py"]
Cache["workbook_cache (referenced)"]
end
subgraph "Core Logic"
Scoring["brand_scoring.py"]
Grouping["grouping.py"]
end
subgraph "Schemas"
WB["workbook.py"]
end
Routes --> Engine
Engine --> Grouping
Engine --> Scoring
Engine --> WB
Engine --> Cache
```

**Diagram sources**
- [routes_portfolios.py:1-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L1-L87)
- [portfolio_engine.py:1-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L1-L386)
- [brand_scoring.py:1-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L1-L125)
- [grouping.py:1-105](file://pcmEngine/src/pcm_engine/core/grouping.py#L1-L105)
- [workbook.py:1-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L1-L102)

**Section sources**
- [routes_portfolios.py:1-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L1-L87)
- [portfolio_engine.py:1-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L1-L386)
- [brand_scoring.py:1-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L1-L125)
- [grouping.py:1-105](file://pcmEngine/src/pcm_engine/core/grouping.py#L1-L105)
- [workbook.py:1-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L1-L102)

## Core Components
- compute_brand_portfolio_fit: Computes six factors and aggregates them into a portfolio fit score using configurable weights.
- percentile_rank_of: Computes within-universe percentile ranks for revenue potential.
- BrandGroup: Immutable dataclass representing aggregated brand metrics and scoring outputs.
- Portfolio engine: Applies filters, groups brands, computes scores, ranks, and selects brands for portfolios.
- API routes: Provide endpoints to parse workbooks and build/export portfolios.

Key implementation references:
- Six-factor computation and aggregation: [brand_scoring.py:28-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L28-L125)
- Percentile rank calculation: [brand_scoring.py:10-25](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L10-L25)
- BrandGroup dataclass: [grouping.py:7-25](file://pcmEngine/src/pcm_engine/core/grouping.py#L7-L25)
- Portfolio engine orchestration: [portfolio_engine.py:213-225](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L213-L225)
- API integration: [routes_portfolios.py:27-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L87)

**Section sources**
- [brand_scoring.py:10-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L10-L125)
- [grouping.py:7-25](file://pcmEngine/src/pcm_engine/core/grouping.py#L7-L25)
- [portfolio_engine.py:213-225](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L213-L225)
- [routes_portfolios.py:27-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L87)

## Architecture Overview
The scoring system operates within a pipeline that:
1. Parses workbook data and caches it.
2. Filters products according to user-defined criteria.
3. Groups eligible products into universes (category/subcategory).
4. Groups products by brand within each universe.
5. Computes brand-level factors and portfolio fit score.
6. Ranks brands and greedily selects a portfolio respecting budget and concentration constraints.
7. Returns results via API endpoints.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Routes as "routes_portfolios.py"
participant Engine as "portfolio_engine.py"
participant Grouping as "grouping.py"
participant Scoring as "brand_scoring.py"
Client->>Routes : POST "/portfolios/build" or "/export"
Routes->>Engine : build_portfolios(...)
Engine->>Engine : apply filters and parameter ranges
Engine->>Grouping : group_brands_in_universe(eligible)
Grouping-->>Engine : list[BrandGroup]
loop For each BrandGroup
Engine->>Scoring : compute_brand_portfolio_fit(...)
Scoring-->>Engine : BrandGroup (with scores)
end
Engine->>Engine : rank_brands + greedy_select
Engine-->>Routes : BuildResponse
Routes-->>Client : JSON or XLSX
```

**Diagram sources**
- [routes_portfolios.py:27-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L87)
- [portfolio_engine.py:213-225](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L213-L225)
- [brand_scoring.py:28-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L28-L125)
- [grouping.py:63-105](file://pcmEngine/src/pcm_engine/core/grouping.py#L63-L105)

## Detailed Component Analysis

### Six-Factor Scoring Methodology
Each brand receives a normalized score per factor, then combined using weighted aggregation. Factors and defaults:
- Brand Quality: 0.30
- Consistency: 0.15
- Revenue Potential: 0.20
- Accessibility: 0.15
- Breadth: 0.10
- Risk Profile: 0.10

Normalization and aggregation:
- All factors are in [0, 1].
- Final score is a weighted sum of factors.

Implementation references:
- Factor computations and aggregation: [brand_scoring.py:38-113](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L38-L113)
- Weight defaults: [portfolio_engine.py:338-345](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L338-L345)
- Blueprint documentation: [PCM_ENGINE_BLUEPRINT.md:1124-1224](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1124-L1224)

**Section sources**
- [brand_scoring.py:38-113](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L38-L113)
- [portfolio_engine.py:338-345](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L338-L345)
- [PCM_ENGINE_BLUEPRINT.md:1124-1224](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1124-L1224)

### Factor Definitions and Mathematical Models

#### Factor 1: Brand Quality
- Purpose: Estimate brand strength using either pre-computed brand_score or Bayesian shrinkage from product scores.
- Computation:
  - If brand_analysis_row["brand_score"] exists, use it.
  - Else, compute shrinkage estimate using product final_score:
    - brand_mean = mean(final_score)
    - brand_var = variance(final_score) if n > 1 else 0
    - global_mean and global_var from universe product scores
    - shrinkage = n / (n + (brand_var / max(global_var, 0.0001)) * 5)
    - brand_quality = shrinkage * brand_mean + (1 − shrinkage) * global_mean
- Normalization: Already in [0, 1] range by design.
- Implementation references:
  - Shrinkage logic: [brand_scoring.py:45-71](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L45-L71)
  - Blueprint rationale: [PCM_ENGINE_BLUEPRINT.md:1134-1148](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1134-L1148)

```mermaid
flowchart TD
Start(["Start Brand Quality"]) --> CheckBrandScore{"brand_analysis_row has brand_score?"}
CheckBrandScore --> |Yes| UseBrandScore["Use brand_score"]
CheckBrandScore --> |No| ComputeProductScores["Collect product final_score"]
ComputeProductScores --> BrandStats["Compute brand_mean, brand_var, n"]
BrandStats --> GlobalStats["Compute global_mean, global_var"]
GlobalStats --> Shrinkage["Compute shrinkage = n/(n + (brand_var/global_var)*5)"]
Shrinkage --> Blend["brand_quality = shrinkage*brand_mean + (1-shrinkage)*global_mean"]
UseBrandScore --> End(["End"])
Blend --> End
```

**Diagram sources**
- [brand_scoring.py:45-71](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L45-L71)
- [PCM_ENGINE_BLUEPRINT.md:1139-1145](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1139-L1145)

**Section sources**
- [brand_scoring.py:45-71](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L45-L71)
- [PCM_ENGINE_BLUEPRINT.md:1134-1148](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1134-L1148)

#### Factor 2: Consistency
- Purpose: Measure reliability of brand performance via standard deviation of product scores.
- Computation:
  - std_dev = brand_analysis_row["std_dev"] if available else stdev(final_score)
  - consistency = 1 − min(std_dev / 0.20, 1)
- Interpretation:
  - std_dev = 0.00 → consistency = 1.00
  - std_dev = 0.10 → consistency = 0.50
  - std_dev ≥ 0.20 → consistency = 0.00
- Implementation references:
  - Consistency calculation: [brand_scoring.py:73-82](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L73-L82)
  - Blueprint interpretation: [PCM_ENGINE_BLUEPRINT.md:1154-1165](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1154-L1165)

```mermaid
flowchart TD
StartC(["Start Consistency"]) --> UseStdDev{"brand_analysis_row has std_dev?"}
UseStdDev --> |Yes| StdDevProvided["Use std_dev"]
UseStdDev --> |No| ComputeStdDev["Compute stdev(final_score)"]
StdDevProvided --> Normalize["consistency = 1 - min(std_dev/0.20, 1)"]
ComputeStdDev --> Normalize
Normalize --> EndC(["End"])
```

**Diagram sources**
- [brand_scoring.py:73-82](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L73-L82)
- [PCM_ENGINE_BLUEPRINT.md:1154-1165](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1154-L1165)

**Section sources**
- [brand_scoring.py:73-82](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L73-L82)
- [PCM_ENGINE_BLUEPRINT.md:1154-1165](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1154-L1165)

#### Factor 3: Revenue Potential
- Purpose: Estimate brand revenue contribution within the universe.
- Computation:
  - brand_revenue = sum(est_revenue)
  - revenue_potential = percentile_rank_of(brand_revenue, all_brand_revenues_in_universe)
- Percentile rank definition:
  - rank = count(values < x) / max(len(values) − 1, 1)
  - Returns 0.5 if n ≤ 1 or all values identical
- Implementation references:
  - Revenue potential: [brand_scoring.py:84-87](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L84-L87)
  - Percentile rank: [brand_scoring.py:10-25](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L10-L25)
  - Blueprint note on within-universe percentile: [PCM_ENGINE_BLUEPRINT.md:1122](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1122)

```mermaid
flowchart TD
StartR(["Start Revenue Potential"]) --> SumRev["Sum est_revenue across brand products"]
SumRev --> CollectUniverse["Collect all brands' total_revenue in universe"]
CollectUniverse --> Rank["percentile_rank_of(total_revenue)"]
Rank --> EndR(["End"])
```

**Diagram sources**
- [brand_scoring.py:84-87](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L84-L87)
- [brand_scoring.py:10-25](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L10-L25)
- [PCM_ENGINE_BLUEPRINT.md:1122](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1122)

**Section sources**
- [brand_scoring.py:84-87](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L84-L87)
- [brand_scoring.py:10-25](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L10-L25)
- [PCM_ENGINE_BLUEPRINT.md:1122](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1122)

#### Factor 4: Accessibility
- Purpose: Measure competitive accessibility via average competition score of products.
- Computation:
  - accessibility = mean(competition_score) over products with valid scores
  - If none, fallback to 0.5
- Implementation references:
  - Accessibility: [brand_scoring.py:89-92](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L89-L92)
  - Blueprint note: [PCM_ENGINE_BLUEPRINT.md:1187-1191](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1187-L1191)

```mermaid
flowchart TD
StartA(["Start Accessibility"]) --> CollectComp["Collect competition_score for products"]
CollectComp --> HasScores{"Any valid scores?"}
HasScores --> |Yes| MeanComp["Mean of scores"]
HasScores --> |No| Fallback["Fallback to 0.5"]
MeanComp --> EndA(["End"])
Fallback --> EndA
```

**Diagram sources**
- [brand_scoring.py:89-92](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L89-L92)
- [PCM_ENGINE_BLUEPRINT.md:1187-1191](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1187-L1191)

**Section sources**
- [brand_scoring.py:89-92](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L89-L92)
- [PCM_ENGINE_BLUEPRINT.md:1187-1191](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1187-L1191)

#### Factor 5: Breadth
- Purpose: Capture sourcing breadth up to a saturation threshold.
- Computation:
  - breadth = min(len(products) / 10.0, 1.0)
- Interpretation:
  - Saturation at 10 products; beyond that, marginal benefit diminishes.
- Implementation references:
  - Breadth: [brand_scoring.py:94-95](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L94-L95)
  - Blueprint rationale: [PCM_ENGINE_BLUEPRINT.md:1197-1201](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1197-L1201)

```mermaid
flowchart TD
StartB(["Start Breadth"]) --> Count["Count eligible products"]
Count --> Saturation["breadth = min(count/10, 1)"]
Saturation --> EndB(["End"])
```

**Diagram sources**
- [brand_scoring.py:94-95](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L94-L95)
- [PCM_ENGINE_BLUEPRINT.md:1197-1201](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1197-L1201)

**Section sources**
- [brand_scoring.py:94-95](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L94-L95)
- [PCM_ENGINE_BLUEPRINT.md:1197-1201](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1197-L1201)

#### Factor 6: Risk Profile
- Purpose: Measure proportion of products without risk penalties.
- Computation:
  - clean_count = count(p where risk_multiplier >= 0.99)
  - risk_profile = clean_count / len(products)
- Implementation references:
  - Risk profile: [brand_scoring.py:97-104](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L97-L104)
  - Blueprint interpretation: [PCM_ENGINE_BLUEPRINT.md:1207-1213](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1207-L1213)

```mermaid
flowchart TD
StartRP(["Start Risk Profile"]) --> Iterate["Iterate products"]
Iterate --> Threshold{"risk_multiplier >= 0.99?"}
Threshold --> |Yes| Increment["Increment clean_count"]
Threshold --> |No| Skip["Skip"]
Increment --> Next["Next product"]
Skip --> Next
Next --> Done{"All products processed?"}
Done --> |No| Iterate
Done --> |Yes| Ratio["risk_profile = clean_count / total"]
Ratio --> EndRP(["End"])
```

**Diagram sources**
- [brand_scoring.py:97-104](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L97-L104)
- [PCM_ENGINE_BLUEPRINT.md:1207-1213](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1207-L1213)

**Section sources**
- [brand_scoring.py:97-104](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L97-L104)
- [PCM_ENGINE_BLUEPRINT.md:1207-1213](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1207-L1213)

### Aggregation Strategy and Weight Configuration
- Aggregation: portfolio_fit = Σ(weights[i] × factor_i)
- Weights are configured in the portfolio engine and applied during scoring:
  - brand_quality: 0.30
  - consistency: 0.15
  - revenue_potential: 0.20
  - accessibility: 0.15
  - breadth: 0.10
  - risk_profile: 0.10
- Implementation references:
  - Aggregation: [brand_scoring.py:106-113](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L106-L113)
  - Weight defaults: [portfolio_engine.py:338-345](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L338-L345)
  - Test expectations: [test_phase5_brand_scoring.py:10-17](file://pcmEngine/tests/test_phase5_brand_scoring.py#L10-L17)

Practical examples of weight adjustment:
- Increase revenue_potential to emphasize top-revenue brands within a universe.
- Increase consistency to favor brands with stable product performance.
- Increase risk_profile to penalize brands with higher risk exposure.

Interpretation tips:
- Scores near 1.0 indicate strong fit; near 0.0 indicates weak fit.
- Use factor residuals to diagnose underperforming drivers (e.g., low breadth despite high revenue potential).

Visualization ideas:
- Bar charts per brand showing factor contributions.
- Scatter plots of revenue_potential vs accessibility.
- Heatmaps of risk_profile across brands.

**Section sources**
- [brand_scoring.py:106-113](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L106-L113)
- [portfolio_engine.py:338-345](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L338-L345)
- [test_phase5_brand_scoring.py:10-17](file://pcmEngine/tests/test_phase5_brand_scoring.py#L10-L17)

### compute_brand_portfolio_fit Function
Responsibilities:
- Compute each factor using the rules above.
- Apply weights to produce portfolio_fit_score.
- Return a new BrandGroup instance with updated fields.

Key steps:
- Brand Quality: use brand_score or Bayesian shrinkage.
- Consistency: compute std_dev and normalize.
- Revenue Potential: percentile rank within universe.
- Accessibility: mean of competition scores.
- Breadth: saturating function of product count.
- Risk Profile: proportion meeting risk threshold.
- Aggregation: weighted sum.

References:
- Function signature and body: [brand_scoring.py:28-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L28-L125)

**Section sources**
- [brand_scoring.py:28-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L28-L125)

### Data Structures and Integration
- BrandGroup: holds brand_name, products, aggregated metrics, and scoring outputs.
- Brand analysis rows: optional pre-computed metrics from workbook Brand Analysis sheet.
- Portfolio engine: orchestrates grouping, scoring, ranking, and selection.

References:
- BrandGroup: [grouping.py:7-25](file://pcmEngine/src/pcm_engine/core/grouping.py#L7-L25)
- Brand analysis schema: [workbook.py:62-66](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L62-L66)
- Engine integration: [portfolio_engine.py:213-225](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L213-L225)

**Section sources**
- [grouping.py:7-25](file://pcmEngine/src/pcm_engine/core/grouping.py#L7-L25)
- [workbook.py:62-66](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L62-L66)
- [portfolio_engine.py:213-225](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L213-L225)

## Dependency Analysis
The scoring system exhibits clear layering:
- API routes depend on portfolio engine.
- Portfolio engine depends on grouping and scoring modules.
- Scoring depends on BrandGroup and statistics utilities.
- Tests validate percentile rank and composite score bounds.

```mermaid
graph LR
Routes["routes_portfolios.py"] --> Engine["portfolio_engine.py"]
Engine --> Grouping["grouping.py"]
Engine --> Scoring["brand_scoring.py"]
Engine --> WB["workbook.py"]
Scoring --> Grouping
```

**Diagram sources**
- [routes_portfolios.py:1-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L1-L87)
- [portfolio_engine.py:1-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L1-L386)
- [brand_scoring.py:1-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L1-L125)
- [grouping.py:1-105](file://pcmEngine/src/pcm_engine/core/grouping.py#L1-L105)
- [workbook.py:1-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L1-L102)

**Section sources**
- [routes_portfolios.py:1-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L1-L87)
- [portfolio_engine.py:1-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L1-L386)
- [brand_scoring.py:1-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L1-L125)
- [grouping.py:1-105](file://pcmEngine/src/pcm_engine/core/grouping.py#L1-L105)
- [workbook.py:1-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L1-L102)

## Performance Considerations
- Computational complexity:
  - Per brand: O(n) for computing means/variances and aggregations.
  - Within-universe percentile rank: O(m) for m brands in the universe.
  - Overall: O(P + B×n + B×log B) where P is product processing, B is number of brands.
- Memory:
  - Stores per-brand product lists and intermediate aggregates.
- Stability:
  - Bayesian shrinkage stabilizes small-sample estimates by borrowing strength from global distribution.
- Practical tips:
  - Pre-compute brand_score and std_dev in the Brand Analysis sheet to avoid recomputation.
  - Use universe grouping to limit percentile computations to relevant sets.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Factor out of range:
  - Verify percentile rank denominator is handled when n ≤ 1.
  - Ensure risk_multiplier fallback to 1.0 when missing.
- Zero variance causing division concerns:
  - Global variance is floored to prevent division by zero.
- Unexpected score drift:
  - Confirm weights are consistent across environments.
  - Validate that brand_analysis_row metrics are present when intended.

Validation references:
- Percentile rank edge cases: [brand_scoring.py:17-22](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L17-L22)
- Global variance floor: [brand_scoring.py:65](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L65)
- Test assertions for bounds: [test_phase5_brand_scoring.py:114-115](file://pcmEngine/tests/test_phase5_brand_scoring.py#L114-L115)

**Section sources**
- [brand_scoring.py:17-22](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L17-L22)
- [brand_scoring.py:65](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L65)
- [test_phase5_brand_scoring.py:114-115](file://pcmEngine/tests/test_phase5_brand_scoring.py#L114-L115)

## Conclusion
The brand scoring system combines robust factor modeling with Bayesian shrinkage and within-universe normalization to produce stable, interpretable portfolio fit scores. By tuning weights and leveraging pre-computed brand metrics, users can tailor the system to strategic priorities while maintaining statistical rigor and computational efficiency.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Integration Details
- Endpoints:
  - POST /api/v1/workbooks/parse
  - POST /api/v1/portfolios/preview
  - POST /api/v1/portfolios/build
  - POST /api/v1/portfolios/export
- Workflow:
  - Parse workbook → cache data → build portfolios → return JSON/XLSX

References:
- API documentation: [routes_portfolios.py:27-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L87)

**Section sources**
- [routes_portfolios.py:27-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L87)