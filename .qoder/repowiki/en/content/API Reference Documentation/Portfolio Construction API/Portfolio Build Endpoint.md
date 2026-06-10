# Portfolio Build Endpoint

<cite>
**Referenced Files in This Document**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- [README.md](file://pcmEngine/README.md)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Endpoint Definition](#endpoint-definition)
3. [Request Schema: BuildRequest](#request-schema-buildrequest)
4. [Response Model: BuildResponse](#response-model-buildresponse)
5. [Portfolio Construction Algorithm](#portfolio-construction-algorithm)
6. [Constraint Satisfaction](#constraint-satisfaction)
7. [Scoring and Ranking](#scoring-and-ranking)
8. [Filter Configuration](#filter-configuration)
9. [Integration Patterns](#integration-patterns)
10. [Examples and Workflows](#examples-and-workflows)
11. [Architecture Overview](#architecture-overview)
12. [Troubleshooting Guide](#troubleshooting-guide)
13. [Conclusion](#conclusion)

## Introduction
This document provides comprehensive API documentation for the POST /portfolios/build endpoint. It explains the BuildRequest schema, portfolio construction algorithm, constraint satisfaction mechanisms, and the BuildResponse model. It also includes practical examples, integration patterns, and architectural insights for automated portfolio construction.

## Endpoint Definition
- Method: POST
- Path: /api/v1/portfolios/build
- Purpose: Construct optimized sourcing portfolios from a cached workbook based on filters, portfolio configuration, and construction parameters.

Key behaviors:
- Validates the presence of a cached workbook via workbook_id.
- Applies hard exclusions and parameter range filters.
- Ranks brands by portfolio fit and greedily selects within budget and concentration constraints.
- Returns a BuildResponse containing per-universe portfolio results, filter summaries, and diagnostics.

**Section sources**
- [routes_portfolios.py:44-58](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L44-L58)
- [main.py:35-37](file://pcmEngine/src/pcm_engine/main.py#L35-L37)

## Request Schema: BuildRequest
BuildRequest extends WorkbookPortfolioRequest and adds no new fields. It is validated against schema version 1.0.

Core fields:
- workbook_id: String identifier for the cached workbook.
- filters: Optional filter set to constrain eligible products.
- portfolio: Portfolio configuration (level and presentation mode).
- construction: Construction parameters controlling budget, discounts, MOQ, and diversification limits.

Validation:
- schema_version must equal "1.0".

**Section sources**
- [requests.py:6-7](file://pcmEngine/src/pcm_engine/schemas/requests.py#L6-L7)
- [portfolio.py:30-41](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L30-L41)

### Portfolio Configuration
- portfolio_level: Enum selecting universe grouping ("category" or "subcategory").
- presentation_mode: Enum controlling whether results are presented at "brand" or "asin" level.

**Section sources**
- [portfolio.py:12-15](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L12-L15)
- [enums.py:6-14](file://pcmEngine/src/pcm_engine/schemas/enums.py#L6-L14)

### Construction Parameters
- budget: Positive float defining total spend per portfolio universe.
- purchase_discount: Non-negative float fraction representing supplier discount applied to cost calculations.
- moq: Minimum order quantity per brand selection.
- max_concentration_pct: Maximum percentage of total cost allocated to a single brand.
- max_asins_per_brand: Optional cap on number of ASINs per selected brand.
- min_brands: Optional minimum number of brands to select.
- max_asins_total: Optional cap on total ASINs across the portfolio.
- min_asins_total: Optional minimum total ASINs across the portfolio.
- max_categories: Optional cap on number of categories represented.
- min_categories: Optional minimum number of categories represented.

Validation ensures bounds and positivity where applicable.

**Section sources**
- [portfolio.py:17-28](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L17-L28)

## Response Model: BuildResponse
BuildResponse aggregates workbook context, filter summary, constructed portfolios, and diagnostics.

Fields:
- workbook_id: Identifier of the source workbook.
- request: Original PortfolioRequest used to produce the response.
- filter_summary: Aggregated counts of total vs. eligible products/brands/categories.
- portfolios: List of PortfolioResult entries, one per universe.
- diagnostics: List of diagnostic entries for informational or warning feedback.

Each PortfolioResult includes:
- portfolio_name: Name of the universe.
- summary: PortfolioSummary aggregating scores, counts, costs, revenue, and budget utilization.
- selected: List of SelectedItem entries (brand-level selections).
- rejected: List of DiagnosticEntry detailing reasons products were excluded.
- warnings: Additional warnings.

Selected items include:
- rank, asin, brand, title, score, estimated_cost, estimated_revenue, products, status, explanation.

PortfolioSummary fields:
- portfolio_name, level, presentation_mode
- portfolio_score, brands_selected, products_covered
- total_estimated_cost, estimated_monthly_revenue
- budget_utilisation_pct, remaining_budget
- avg_risk_multiplier, pct_stable_demand

**Section sources**
- [portfolio.py:104-114](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L104-L114)
- [portfolio.py:86-92](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L86-L92)
- [portfolio.py:58-69](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L58-L69)
- [portfolio.py:71-84](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L71-L84)

## Portfolio Construction Algorithm
The build process follows these steps:

1. **Filter Translation**
   - Convert API filters into core exclusion and parameter-range structures.
   - Separate include lists (allowlists) from exclude lists (blocklists).
   - Translate parameter ranges into core structures keyed by field identifiers.

2. **Universe Generation**
   - Group products into universes based on portfolio_level and optional category include filter.

3. **Brand Scoring**
   - For each universe, group products into brands.
   - Compute brand portfolio fit scores using fixed weights and optional brand analysis metrics.

4. **Ranking and Selection**
   - Rank brands by fit score.
   - Greedily select brands respecting:
     - Budget constraints (discounted MOQ pricing).
     - Max brand concentration.
     - Optional per-brand ASIN caps.

5. **Aggregation and Reporting**
   - Summarize per-universe results, compute portfolio-level metrics, and collect rejection diagnostics.

```mermaid
flowchart TD
Start(["POST /portfolios/build"]) --> GetWorkbook["Load cached workbook by workbook_id"]
GetWorkbook --> Filters["Translate filters to exclusions and parameter ranges"]
Filters --> Universes["Group products into universes by portfolio level"]
Universes --> ScoreBrands["Compute brand portfolio fit scores"]
ScoreBrands --> RankBrands["Rank brands by fit score"]
RankBrands --> GreedySelect["Greedy selection under budget and concentration constraints"]
GreedySelect --> Aggregate["Aggregate selected items and compute summary metrics"]
Aggregate --> BuildResp["Construct BuildResponse with portfolios and filter summary"]
BuildResp --> End(["Return response"])
```

**Diagram sources**
- [portfolio_engine.py:281-385](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L385)
- [portfolio_engine.py:47-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L47-L83)
- [portfolio_engine.py:324-328](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L324-L328)
- [portfolio_engine.py:214-224](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L214-L224)
- [portfolio_engine.py:228-237](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L228-L237)
- [portfolio_engine.py:260-270](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L260-L270)

**Section sources**
- [portfolio_engine.py:281-385](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L385)

## Constraint Satisfaction
The algorithm enforces constraints during selection:

- Budget: Total cost computed using discounted MOQ pricing does not exceed budget.
- Concentration: No single brand exceeds max_concentration_pct of total cost.
- Per-brand limits: Selection respects max_asins_per_brand when configured.
- Category representation: Optional min/max categories can steer diversification.
- ASIN totals: Optional min/max total ASINs ensure portfolio breadth.

These constraints are applied in the greedy selection routine and reflected in the portfolio summary.

**Section sources**
- [portfolio_engine.py:228-237](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L228-L237)
- [portfolio.py:17-28](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L17-L28)

## Scoring and Ranking
- Brand scoring combines fixed weights for brand quality, consistency, revenue potential, accessibility, breadth, and risk profile.
- Brand groups are scored collectively, then ranked to drive selection.
- Final portfolio score is the average of selected brand fit scores.

Note: Scoring weights are currently fixed in the engine and not exposed via ConstructionParameters.

**Section sources**
- [portfolio_engine.py:338-345](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L338-L345)
- [portfolio_engine.py:214-224](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L214-L224)

## Filter Configuration
Filters support:
- Include/exclude categories, brands, ASINs, variation families, and approval statuses.
- Parameter ranges keyed by field_id with optional level and allow_missing semantics.
- Text search filters (query and mode) are reserved for future UI integration.

Filter translation:
- Include lists default to allowing all when None; empty lists block all.
- Exclusions default to empty lists when not provided.

**Section sources**
- [filters.py:38-59](file://pcmEngine/src/pcm_engine/schemas/filters.py#L38-L59)
- [filters.py:19-31](file://pcmEngine/src/pcm_engine/schemas/filters.py#L19-L31)
- [portfolio_engine.py:47-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L47-L83)

## Integration Patterns
Common integration flows:

- Parsing and Building
  - Upload workbook and parse to obtain workbook_id.
  - Call POST /portfolios/build with BuildRequest.
  - Use returned portfolios for downstream decisions or export.

- Preview Workflow
  - Use POST /portfolios/preview to explore results without committing to full build.
  - PreviewResponse truncates rejected diagnostics for quick iteration.

- Export Pipeline
  - After building, call POST /portfolios/export to download an XLSX report.

Automated construction:
- Schedule periodic builds after workbook parsing.
- Parameterize filters and construction parameters per business unit or category.
- Monitor diagnostics and warnings for remediation.

**Section sources**
- [routes_portfolios.py:27-42](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L42)
- [routes_portfolios.py:44-58](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L44-L58)
- [routes_portfolios.py:61-86](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L61-L86)
- [README.md:31-54](file://pcmEngine/README.md#L31-L54)

## Examples and Workflows
Example payload structure (as used in tests):

- workbook_id: Retrieved from workbook parse response.
- filters: Empty parameter_ranges array in basic scenarios.
- portfolio: Level "category", presentation "brand".
- construction: Budget 2000.0, purchase_discount 0.3, moq 10, max_concentration_pct 40.0.

Typical parameter combinations:
- High budget with moderate discount and low MOQ for broad coverage.
- Tight concentration with lower budget for focused brand selection.
- Min/max ASINs and categories to enforce strategic breadth.

Integration pattern:
- Frontend composes BuildRequest from user-selected filters and portfolio settings.
- Backend validates schema version and applies constraints.
- Client consumes BuildResponse to render recommendations and export reports.

**Section sources**
- [test_api_portfolios.py:42-74](file://pcmEngine/tests/test_api_portfolios.py#L42-L74)

## Architecture Overview
The endpoint integrates API routing, workbook caching, portfolio engine, and export services.

```mermaid
graph TB
Client["Client"] --> API["FastAPI App"]
API --> Router["Portfolios Router"]
Router --> Endpoint["POST /portfolios/build"]
Endpoint --> Engine["Portfolio Engine"]
Engine --> CoreFiltering["Core Filtering<br/>Exclusions & Parameter Ranges"]
Engine --> Grouping["Grouping<br/>Products → Brands → Universes"]
Engine --> Scoring["Brand Scoring & Ranking"]
Engine --> Selection["Greedy Selection"]
Engine --> Response["BuildResponse"]
API --> Export["Export Endpoint"]
Export --> Engine2["Portfolio Engine (export)"]
```

**Diagram sources**
- [routes_portfolios.py:44-58](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L44-L58)
- [portfolio_engine.py:281-385](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L385)

**Section sources**
- [main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)

## Troubleshooting Guide
Common issues and resolutions:

- WORKBOOK_NOT_FOUND
  - Cause: workbook_id not present in cache.
  - Resolution: Ensure workbook was parsed and cached prior to building.

- Unsupported schema_version
  - Cause: schema_version differs from "1.0".
  - Resolution: Align request schema_version with server expectations.

- Validation errors in filters
  - Cause: ParameterRange min > max or empty field_id.
  - Resolution: Fix bounds and ensure field_id is non-empty.

- Unexpected empty portfolios
  - Cause: Overly restrictive filters or zero eligible products.
  - Resolution: Relax filters or adjust parameter ranges.

- Budget exceeded or no selection
  - Cause: Constraints too tight for available brands.
  - Resolution: Increase budget, reduce concentration, or adjust per-brand limits.

**Section sources**
- [routes_portfolios.py:16-24](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L16-L24)
- [portfolio.py:36-41](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L36-L41)
- [filters.py:12-16](file://pcmEngine/src/pcm_engine/schemas/filters.py#L12-L16)
- [filters.py:26-30](file://pcmEngine/src/pcm_engine/schemas/filters.py#L26-L30)

## Conclusion
The POST /portfolios/build endpoint provides a robust, schema-driven mechanism to construct sourcing portfolios from workbook data. By combining configurable filters, portfolio settings, and construction parameters with a deterministic selection algorithm, it enables scalable, automated portfolio construction suitable for operational integration and iterative refinement.