# Brand Scoring Engine

<cite>
**Referenced Files in This Document**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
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
This document describes the brand scoring engine that computes a six-factor portfolio fit score for brands. It explains the methodology behind each factor, the mathematical formulas, normalization techniques, weight configurations, input data requirements, and how the resulting scores integrate into the broader portfolio construction pipeline. Practical examples illustrate score calculations, weight adjustment scenarios, and performance optimization strategies.

## Project Structure
The brand scoring engine resides in the pcmEngine Python package and integrates with the portfolio construction service and API layer. Key modules include:
- Core scoring and aggregation logic
- Brand grouping and ranking
- Filtering and selection
- Portfolio building and API integration
- Data schemas and workbook parsing

```mermaid
graph TB
subgraph "API Layer"
Routes["routes_portfolios.py"]
end
subgraph "Services"
Parser["workbook_parser.py"]
Engine["portfolio_engine.py"]
end
subgraph "Core"
Scoring["brand_scoring.py"]
Grouping["grouping.py"]
Ranking["ranking.py"]
Filters["filtering.py"]
end
subgraph "Schemas"
WB["workbook.py"]
Portf["portfolio.py"]
Enums["enums.py"]
Req["requests.py"]
end
Routes --> Engine
Engine --> Filters
Engine --> Grouping
Engine --> Scoring
Engine --> Ranking
Parser --> Engine
Engine --> Portf
Engine --> WB
Engine --> Enums
Routes --> Req
```

**Diagram sources**
- [routes_portfolios.py:1-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L1-L87)
- [portfolio_engine.py:1-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L1-L386)
- [brand_scoring.py:1-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L1-L125)
- [grouping.py:1-105](file://pcmEngine/src/pcm_engine/core/grouping.py#L1-L105)
- [ranking.py:1-100](file://pcmEngine/src/pcm_engine/core/ranking.py#L1-L100)
- [filtering.py:1-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L1-L252)
- [workbook_parser.py:1-361](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L1-L361)
- [workbook.py:1-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L1-L102)
- [portfolio.py:1-114](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L1-L114)
- [enums.py:1-27](file://pcmEngine/src/pcm_engine/schemas/enums.py#L1-L27)
- [requests.py:1-16](file://pcmEngine/src/pcm_engine/schemas/requests.py#L1-L16)

**Section sources**
- [routes_portfolios.py:1-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L1-L87)
- [portfolio_engine.py:1-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L1-L386)
- [brand_scoring.py:1-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L1-L125)
- [grouping.py:1-105](file://pcmEngine/src/pcm_engine/core/grouping.py#L1-L105)
- [ranking.py:1-100](file://pcmEngine/src/pcm_engine/core/ranking.py#L1-L100)
- [filtering.py:1-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L1-L252)
- [workbook_parser.py:1-361](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L1-L361)
- [workbook.py:1-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L1-L102)
- [portfolio.py:1-114](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L1-L114)
- [enums.py:1-27](file://pcmEngine/src/pcm_engine/schemas/enums.py#L1-L27)
- [requests.py:1-16](file://pcmEngine/src/pcm_engine/schemas/requests.py#L1-L16)

## Core Components
This section documents the six factors used to compute the brand portfolio fit score, including formulas, normalization, and weight configurations.

- Factor 1: Brand Quality
  - Purpose: Measure brand strength using either a pre-computed brand score or Bayesian shrinkage from product-level final scores.
  - Inputs:
    - brand_analysis_row metrics (optional): brand_score
    - brand_products: list of product dicts with final_score
    - all_brands_in_universe: list of BrandGroup for global variance estimation
  - Formula:
    - If brand_analysis_row provides brand_score: use it directly.
    - Else: compute Bayesian shrinkage toward global mean using product-level variance and global universe variance.
  - Normalization: Scaled to 0–1 via shrinkage; bounded by global variance floor.
  - Weight: 0.30

- Factor 2: Consistency
  - Purpose: Measure intra-brand score stability using standard deviation of product final scores.
  - Inputs:
    - brand_analysis_row metrics (optional): std_dev
    - brand_products: list of product dicts with final_score
  - Formula:
    - If std_dev provided: use it.
    - Else: compute population standard deviation of product final_score values.
    - consistency = 1 − min(std_dev / 0.20, 1)
  - Normalization: Linearly scaled against threshold 0.20; capped at 1.
  - Weight: 0.15

- Factor 3: Revenue Potential (within-universe)
  - Purpose: Rank a brand’s total estimated revenue against other brands in the same universe.
  - Inputs:
    - brand_products: list of product dicts with est_revenue
    - all_brands_in_universe: list of BrandGroup with total_revenue
  - Formula:
    - brand_revenue = sum(est_revenue across products)
    - revenue_potential = percentile_rank_of(brand_revenue, [bg.total_revenue for bg in universes])
  - Normalization: Percentile rank over all brands in the universe.
  - Weight: 0.20

- Factor 4: Accessibility
  - Purpose: Measure competition score across products to infer market accessibility.
  - Inputs:
    - brand_products: list of product dicts with competition_score
  - Formula:
    - Clean and convert competition_score entries to floats.
    - accessibility = mean(competition_score) across products; defaults to 0.5 if empty.
  - Normalization: Mean of normalized scores; typical range depends on upstream metric definition.
  - Weight: 0.15

- Factor 5: Breadth
  - Purpose: Penalize small brand coverage; reward larger product breadth.
  - Inputs:
    - brand_products: list of products
  - Formula:
    - breadth = min(count_products / 10.0, 1.0)
  - Normalization: Scaled linearly to cap at 1.0.
  - Weight: 0.10

- Factor 6: Risk Profile
  - Purpose: Capture proportion of products meeting a “clean” risk threshold.
  - Inputs:
    - brand_products: list of product dicts with risk_multiplier
  - Formula:
    - Count clean products where risk_multiplier >= 0.99.
    - risk_profile = clean_count / total_products; defaults to 0 if empty.
  - Normalization: Proportion in [0, 1].
  - Weight: 0.10

- Combined Score
  - portfolio_fit = Σ(weight_i × factor_i) across i ∈ {quality, consistency, revenue_potential, accessibility, breadth, risk_profile}
  - Bounds: The weighted sum is computed from normalized factor values; the result is in [0, 1].

- Weight Configuration
  - brand_quality: 0.30
  - consistency: 0.15
  - revenue_potential: 0.20
  - accessibility: 0.15
  - breadth: 0.10
  - risk_profile: 0.10

- Tie-Break Rules (for ranking)
  - Primary: portfolio_fit_score (rounded to 4 decimals)
  - Secondary: brand_quality (rounded to 4 decimals)
  - Tertiary: eligible_product_count
  - Quaternary: total_revenue (rounded to 4 decimals)
  - Quinary: avg_risk
  - Senary: brand_name (alphabetical)

**Section sources**
- [brand_scoring.py:10-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L10-L125)
- [ranking.py:9-31](file://pcmEngine/src/pcm_engine/core/ranking.py#L9-L31)
- [test_phase5_brand_scoring.py:10-17](file://pcmEngine/tests/test_phase5_brand_scoring.py#L10-L17)
- [test_phase5_brand_scoring.py:32-116](file://pcmEngine/tests/test_phase5_brand_scoring.py#L32-L116)

## Architecture Overview
The brand scoring engine participates in a multi-stage pipeline:
- Data ingestion and parsing
- Hard and parameter filtering
- Brand grouping and aggregation
- Factor computation and portfolio fit scoring
- Ranking and greedy selection constrained by budget and concentration
- Portfolio summary and result packaging

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_portfolios.py"
participant Engine as "portfolio_engine.py"
participant Filter as "filtering.py"
participant Group as "grouping.py"
participant Score as "brand_scoring.py"
participant Rank as "ranking.py"
Client->>API : POST /portfolios/build
API->>Engine : build_portfolios(workbook_products, request)
Engine->>Filter : apply_hard_exclusions()
Filter-->>Engine : (eligible, rejected)
Engine->>Filter : apply_parameter_filters()
Filter-->>Engine : (eligible_2, rejected_2)
Engine->>Group : group_brands_in_universe(eligible_2)
Group-->>Engine : list[BrandGroup]
loop For each BrandGroup
Engine->>Score : compute_brand_portfolio_fit(...)
Score-->>Engine : BrandGroup with factor scores and portfolio_fit
end
Engine->>Rank : rank_brands(scored_brands)
Rank-->>Engine : ranked list
Engine->>Engine : greedy_select(ranked, constraints)
Engine-->>API : PortfolioResult
API-->>Client : BuildResponse
```

**Diagram sources**
- [routes_portfolios.py:27-58](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L58)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [filtering.py:70-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L186)
- [grouping.py:63-105](file://pcmEngine/src/pcm_engine/core/grouping.py#L63-L105)
- [brand_scoring.py:28-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L28-L125)
- [ranking.py:9-100](file://pcmEngine/src/pcm_engine/core/ranking.py#L9-L100)

## Detailed Component Analysis

### Brand Scoring Methodology
This component computes six normalized factors and combines them with fixed weights to produce a portfolio fit score per brand.

```mermaid
flowchart TD
Start(["Start compute_brand_portfolio_fit"]) --> CheckBrandScore["Brand analysis provides brand_score?"]
CheckBrandScore --> |Yes| UseBrandScore["Use brand_score as brand_quality"]
CheckBrandScore --> |No| ComputeBayes["Compute Bayesian shrinkage from product final_score<br/>vs global universe variance"]
ComputeBayes --> BrandQuality["brand_quality = shrinkage-weighted global_mean + (1-shrinkage)*brand_mean"]
UseBrandScore --> ComputeConsistency["Compute std_dev of product final_score<br/>or use provided std_dev"]
BrandQuality --> ComputeConsistency
ComputeConsistency --> Consistency["consistency = 1 - min(std_dev/0.20, 1)"]
Consistency --> RevenuePotential["brand_revenue = sum(est_revenue)<br/>revenue_potential = percentile_rank(brand_revenue, all_brands)"]
RevenuePotential --> Accessibility["accessibility = mean(competition_score) across products"]
Accessibility --> Breadth["breadth = min(count_products/10.0, 1.0)"]
Breadth --> RiskProfile["risk_profile = clean_count/total_products<br/>(clean when risk_multiplier >= 0.99)"]
RiskProfile --> Combine["portfolio_fit = Σ(weight_i * factor_i)"]
Combine --> End(["Return updated BrandGroup"])
```

**Diagram sources**
- [brand_scoring.py:28-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L28-L125)

**Section sources**
- [brand_scoring.py:10-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L10-L125)

### BrandGroup Data Model
BrandGroup aggregates product-level data and stores computed factor scores and portfolio fit.

```mermaid
classDiagram
class BrandGroup {
+string brand_name
+dict[] products
+int eligible_product_count
+float total_revenue
+float avg_risk
+float brand_quality
+float consistency
+float revenue_potential
+float accessibility
+float breadth
+float risk_profile
+float portfolio_fit_score
}
```

**Diagram sources**
- [grouping.py:7-25](file://pcmEngine/src/pcm_engine/core/grouping.py#L7-L25)

**Section sources**
- [grouping.py:7-25](file://pcmEngine/src/pcm_engine/core/grouping.py#L7-L25)

### Ranking and Selection
Brands are ranked using deterministic tie-break rules and then greedily selected subject to budget and concentration constraints.

```mermaid
flowchart TD
A["List of BrandGroup with portfolio_fit_score"] --> Sort["Sort by tie-break keys:<br/>1) -round(portfolio_fit_score,4)<br/>2) -round(brand_quality,4)<br/>3) -eligible_product_count<br/>4) -round(total_revenue,4)<br/>5) avg_risk<br/>6) brand_name"]
Sort --> Greedy["Greedy selection:<br/>- Budget feasibility<br/>- Max brands<br/>- Brand concentration limit"]
Greedy --> Output["Selected brands + rejected reasons"]
```

**Diagram sources**
- [ranking.py:9-100](file://pcmEngine/src/pcm_engine/core/ranking.py#L9-L100)

**Section sources**
- [ranking.py:9-100](file://pcmEngine/src/pcm_engine/core/ranking.py#L9-L100)

### Portfolio Construction Pipeline Integration
The portfolio engine orchestrates filtering, grouping, scoring, ranking, and selection, then builds a structured result.

```mermaid
sequenceDiagram
participant Builder as "build_portfolios"
participant Filter as "apply_hard_exclusions/apply_parameter_filters"
participant Group as "group_brands_in_universe"
participant Score as "compute_brand_portfolio_fit"
participant Rank as "rank_brands"
participant Select as "greedy_select"
Builder->>Filter : Apply exclusions and parameter ranges
Filter-->>Builder : Eligible products + rejected diagnostics
Builder->>Group : Group products by brand
Group-->>Builder : List of BrandGroup
loop For each BrandGroup
Builder->>Score : Compute six factors and portfolio_fit
Score-->>Builder : Updated BrandGroup
end
Builder->>Rank : Sort by tie-break rules
Rank-->>Builder : Ranked list
Builder->>Select : Greedy selection under constraints
Select-->>Builder : Selected + rejected
Builder-->>Builder : Build PortfolioResult summary
```

**Diagram sources**
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [filtering.py:70-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L252)
- [grouping.py:63-105](file://pcmEngine/src/pcm_engine/core/grouping.py#L63-L105)
- [brand_scoring.py:28-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L28-L125)
- [ranking.py:9-100](file://pcmEngine/src/pcm_engine/core/ranking.py#L9-L100)

**Section sources**
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)

## Dependency Analysis
Key dependencies and coupling:
- portfolio_engine.py depends on filtering, grouping, brand_scoring, and ranking modules.
- brand_scoring.py depends on grouping.BrandGroup and uses statistical functions.
- API routes depend on portfolio_engine and workbook cache.
- Schemas define request/response contracts and enumerations used across modules.

```mermaid
graph LR
Routes["routes_portfolios.py"] --> Engine["portfolio_engine.py"]
Engine --> Filters["filtering.py"]
Engine --> Grouping["grouping.py"]
Engine --> Scoring["brand_scoring.py"]
Engine --> Ranking["ranking.py"]
Engine --> Schemas["portfolio.py"]
Engine --> Enums["enums.py"]
Engine --> WB["workbook.py"]
Routes --> Requests["requests.py"]
```

**Diagram sources**
- [routes_portfolios.py:1-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L1-L87)
- [portfolio_engine.py:1-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L1-L386)
- [brand_scoring.py:1-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L1-L125)
- [grouping.py:1-105](file://pcmEngine/src/pcm_engine/core/grouping.py#L1-L105)
- [ranking.py:1-100](file://pcmEngine/src/pcm_engine/core/ranking.py#L1-L100)
- [filtering.py:1-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L1-L252)
- [portfolio.py:1-114](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L1-L114)
- [enums.py:1-27](file://pcmEngine/src/pcm_engine/schemas/enums.py#L1-L27)
- [workbook.py:1-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L1-L102)
- [requests.py:1-16](file://pcmEngine/src/pcm_engine/schemas/requests.py#L1-L16)

**Section sources**
- [portfolio_engine.py:1-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L1-L386)
- [brand_scoring.py:1-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L1-L125)
- [grouping.py:1-105](file://pcmEngine/src/pcm_engine/core/grouping.py#L1-L105)
- [ranking.py:1-100](file://pcmEngine/src/pcm_engine/core/ranking.py#L1-L100)
- [filtering.py:1-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L1-L252)
- [portfolio.py:1-114](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L1-L114)
- [enums.py:1-27](file://pcmEngine/src/pcm_engine/schemas/enums.py#L1-L27)
- [workbook.py:1-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L1-L102)
- [requests.py:1-16](file://pcmEngine/src/pcm_engine/schemas/requests.py#L1-L16)

## Performance Considerations
- Statistical computations:
  - Standard deviation and percentile rank are O(n) per brand/universe; avoid repeated passes by computing once per BrandGroup.
  - Global variance estimation uses aggregated universe scores; ensure efficient iteration over BrandGroup collections.
- Memory and caching:
  - Brand analysis lookup is O(1) dictionary-based; maintain compact BrandGroup instances to reduce overhead.
  - Consider memoizing percentile rank for repeated universe comparisons.
- Selection constraints:
  - Greedy selection iterates through sorted brands; early termination occurs when budget/concentration limits are hit.
- API throughput:
  - Batch processing of universes; minimize redundant schema conversions and diagnostics generation.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing brand_score or std_dev:
  - The engine falls back to computing brand_quality via Bayesian shrinkage and std_dev from product final_score. Verify product final_score availability.
- Empty product sets:
  - breadth and risk_profile default to 0; accessibility defaults to 0.5; ensure product-level fields are populated.
- Zero or near-zero global variance:
  - Global variance is floored to a small positive value to prevent division instability during shrinkage; confirm sufficient diversity in product final_score across the universe.
- Budget exhaustion or concentration limits:
  - Adjust construction parameters (budget, purchase_discount, moq, max_concentration_pct) to accommodate brand selection.
- Data type mismatches:
  - Ensure numeric fields (final_score, est_revenue, competition_score, risk_multiplier, bb_price) are convertible to float; otherwise, they are treated as zero or ignored.

**Section sources**
- [brand_scoring.py:44-71](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L44-L71)
- [brand_scoring.py:74-92](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L74-L92)
- [brand_scoring.py:97-104](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L97-L104)
- [ranking.py:33-99](file://pcmEngine/src/pcm_engine/core/ranking.py#L33-L99)

## Conclusion
The brand scoring engine applies a robust, six-factor methodology to evaluate brands for portfolio construction. By combining Bayesian shrinkage, consistency measures, revenue percentiles, accessibility metrics, breadth scaling, and risk profiling, it produces a normalized portfolio fit score that drives deterministic ranking and selection. The modular design enables clear separation of concerns and straightforward extension for weight adjustments or new factors.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Input Data Requirements
- Required product fields:
  - asin, final_score, est_revenue, competition_score, risk_multiplier, bb_price (for cost estimation)
- Optional brand analysis fields:
  - brand_score, std_dev (used to override internal computations)
- Workbook parsing:
  - Recognizes “🏆 Ranked Products” or “Ranked Products” sheet; “📈 Brand Analysis” or “Brand Analysis” sheet for brand metrics.

**Section sources**
- [workbook_parser.py:29-38](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L29-L38)
- [workbook_parser.py:169-172](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L169-L172)
- [workbook.py:43-66](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L43-L66)

### Scoring Thresholds and Interpretation
- Factor bounds:
  - brand_quality: 0–1 (shrinkage-normalized)
  - consistency: 0–1 (linearly scaled by std_dev/0.20)
  - revenue_potential: 0–1 (percentile rank)
  - accessibility: depends on competition_score distribution
  - breadth: 0–1 (min(count/10, 1))
  - risk_profile: 0–1 (proportion clean)
- Combined score:
  - portfolio_fit_score: 0–1; higher is preferred.
- Tie-breaking:
  - Deterministic ordering ensures reproducible rankings.

**Section sources**
- [brand_scoring.py:82](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L82)
- [brand_scoring.py:95](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L95)
- [brand_scoring.py:106-113](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L106-L113)
- [ranking.py:9-31](file://pcmEngine/src/pcm_engine/core/ranking.py#L9-L31)

### Practical Examples and Weight Adjustment Scenarios
- Example verification:
  - Tests demonstrate percentile rank calculations and factor computations for two brands, validating expected outcomes for revenue_potential, accessibility, breadth, and risk_profile.
- Weight adjustment:
  - To emphasize consistency, increase consistency weight and decrease others accordingly while maintaining sum-to-one constraints.
  - To favor revenue leaders, increase revenue_potential weight; to diversify risk, increase risk_profile weight.

**Section sources**
- [test_phase5_brand_scoring.py:24-116](file://pcmEngine/tests/test_phase5_brand_scoring.py#L24-L116)

### API and Request Contracts
- Endpoints:
  - POST /portfolios/preview
  - POST /portfolios/build
  - POST /portfolios/export
- Request schema:
  - PortfolioRequest extends WorkbookPortfolioRequest with filters, portfolio configuration, and construction parameters.
- Response schema:
  - BuildResponse includes filter summary, portfolios, and diagnostics.

**Section sources**
- [routes_portfolios.py:27-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L87)
- [portfolio.py:30-114](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L30-L114)
- [requests.py:6-16](file://pcmEngine/src/pcm_engine/schemas/requests.py#L6-L16)