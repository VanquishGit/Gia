# Filtering System

<cite>
**Referenced Files in This Document**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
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
This document describes the filtering system that applies business rules and constraints to product data within the portfolio construction engine. It explains filter categories, evaluation order, and how filters interact with scoring and ranking. It also covers filter validation, error handling, debugging approaches, and performance optimization techniques for large datasets.

## Project Structure
The filtering system spans backend Python core logic, Pydantic schemas, and a React-based frontend that constructs filter requests and displays live counts.

```mermaid
graph TB
FE_FilterPanel["Filter Panel (React)<br/>filter-panel.tsx"] --> FE_Context["Filter Context<br/>FilterContext.tsx"]
FE_Context --> API_Preview["Preview API<br/>POST /api/workbook/{id}/filter-count"]
API_Preview --> Service_PortfolioEngine["Portfolio Engine<br/>portfolio_engine.py"]
Service_PortfolioEngine --> Core_Filtering["Core Filtering<br/>filtering.py"]
Service_PortfolioEngine --> Core_Grouping["Core Grouping<br/>grouping.py"]
Service_PortfolioEngine --> Core_Ranking["Core Ranking<br/>ranking.py"]
Service_PortfolioEngine --> Core_Scoring["Core Brand Scoring<br/>brand_scoring.py"]
Core_Filtering --> Schemas_Filters["Filter Schemas<br/>filters.py"]
```

**Diagram sources**
- [filter-panel.tsx:310-657](file://GiantsEye/components/portfolio/filter-panel.tsx#L310-L657)
- [FilterContext.tsx:365-441](file://GiantsEye/contexts/FilterContext.tsx#L365-L441)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [filtering.py:70-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L186)
- [filters.py:38-59](file://pcmEngine/src/pcm_engine/schemas/filters.py#L38-L59)

**Section sources**
- [ARCHITECTURE.md:13-32](file://pcmEngine/docs/ARCHITECTURE.md#L13-L32)
- [ARCHITECTURE.md:123-139](file://pcmEngine/docs/ARCHITECTURE.md#L123-L139)

## Core Components
- Hard exclusion filters: include/exclude lists for categories, brands, ASINs, plus flags and categorical attributes.
- Parameter range filters: numeric min/max constraints across product metrics.
- Filter translation and orchestration: converting frontend/backend filter payloads into core structures and applying them in a strict cascade.
- Diagnostics and summaries: tracking rejections and computing filter impact.

**Section sources**
- [filtering.py:20-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L20-L186)
- [filters.py:8-59](file://pcmEngine/src/pcm_engine/schemas/filters.py#L8-L59)
- [portfolio_engine.py:47-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L47-L83)

## Architecture Overview
The filtering pipeline is a deterministic, single-pass cascade operating at three levels: category, brand, and ASIN. Category-level filters define universes; brand-level filters refine within those universes; ASIN-level filters finalize the eligible set. Numeric parameter filters are applied after hard exclusions.

```mermaid
sequenceDiagram
participant FE as "Frontend UI"
participant API as "Preview API"
participant PE as "PortfolioEngine"
participant CF as "Core Filtering"
participant CG as "Core Grouping"
participant CS as "Core Scoring"
participant CR as "Core Ranking"
FE->>API : "POST filter-count"
API->>PE : "PortfolioRequest"
PE->>CF : "apply_hard_exclusions()"
CF-->>PE : "eligible, rejected"
PE->>CF : "apply_parameter_filters()"
CF-->>PE : "eligible, rejected"
PE->>CG : "group_brands_in_universe()"
CG-->>PE : "BrandGroups"
PE->>CS : "compute_brand_portfolio_fit()"
CS-->>PE : "scored BrandGroups"
PE->>CR : "rank_brands() + greedy_select()"
CR-->>PE : "selected items"
PE-->>API : "BuildResponse (filter_summary)"
API-->>FE : "Live counts"
```

**Diagram sources**
- [portfolio_engine.py:172-278](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L172-L278)
- [filtering.py:70-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L186)
- [filtering.py:188-251](file://pcmEngine/src/pcm_engine/core/filtering.py#L188-L251)

## Detailed Component Analysis

### Hard Exclusion Filters
- Include lists act as allowlists; None means allow-all, [] means allow-none.
- Exclude lists act as blocklists; higher-level filters take precedence.
- Evaluation order (first-failing logic):
  1) ASIN include/exclude
  2) Brand include/exclude
  3) Category include/exclude
  4) Variation family exclude
  5) Approval status exclude
  6) Demand class exclude
  7) Flag exclude (first matching flag wins)

```mermaid
flowchart TD
Start(["Product"]) --> CheckASIN["ASIN in exclude list?<br/>or not in include list?"]
CheckASIN --> |Yes| RejectASIN["Reject: EXCLUDED_ASIN"]
CheckASIN --> |No| CheckBrand["Brand in exclude list?<br/>or not in include list?"]
CheckBrand --> |Yes| RejectBrand["Reject: EXCLUDED_BRAND"]
CheckBrand --> |No| CheckCat["Category in exclude list?<br/>or not in include list?"]
CheckCat --> |Yes| RejectCat["Reject: EXCLUDED_CATEGORY"]
CheckCat --> |No| CheckVF["Variation family in exclude list?"]
CheckVF --> |Yes| RejectVF["Reject: EXCLUDED_VARIATION_FAMILY"]
CheckVF --> |No| CheckApproval["Approval status in exclude list?"]
CheckApproval --> |Yes| RejectApproval["Reject: EXCLUDED_APPROVAL_STATUS"]
CheckApproval --> |No| CheckDemand["Demand class in exclude list?"]
CheckDemand --> |Yes| RejectDemand["Reject: EXCLUDED_DEMAND_CLASS"]
CheckDemand --> |No| CheckFlags["Any enabled flag true?"]
CheckFlags --> |Yes| RejectFlag["Reject: EXCLUDED_FLAG"]
CheckFlags --> |No| Keep["Keep product"]
```

**Diagram sources**
- [filtering.py:70-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L186)

**Section sources**
- [filtering.py:28-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L28-L186)
- [test_phase4_filtering.py:16-184](file://pcmEngine/tests/test_phase4_filtering.py#L16-L184)

### Parameter Range Filters
- Numeric constraints applied to top-level keys or nested metrics.
- Missing values handled by allow_missing flag; otherwise treated as missing-critical-data.
- First failing range stops evaluation for that product.
- Supports min-only and max-only ranges.

```mermaid
flowchart TD
Start(["Product"]) --> Lookup["Lookup key in product or metrics"]
Lookup --> Found{"Value found?"}
Found --> |No| AllowMiss{"allow_missing?"}
AllowMiss --> |Yes| NextRange["Skip to next range"]
AllowMiss --> |No| RejectMissing["Reject: MISSING_CRITICAL_DATA"]
Found --> |Yes| Coerce["Coerce to float"]
Coerce --> Valid{"Numeric?"}
Valid --> |No| RejectMissing
Valid --> CheckMin["min_value set and value < min?"]
CheckMin --> |Yes| RejectMin["Reject: FAILED_PARAMETER_FILTER"]
CheckMin --> |No| CheckMax["max_value set and value > max?"]
CheckMax --> |Yes| RejectMax["Reject: FAILED_PARAMETER_FILTER"]
CheckMax --> |No| NextRange
NextRange --> End(["Done"])
```

**Diagram sources**
- [filtering.py:188-251](file://pcmEngine/src/pcm_engine/core/filtering.py#L188-L251)

**Section sources**
- [filtering.py:188-251](file://pcmEngine/src/pcm_engine/core/filtering.py#L188-L251)
- [test_phase4_filtering.py:217-282](file://pcmEngine/tests/test_phase4_filtering.py#L217-L282)

### Filter Translation and Orchestration
- Frontend state is transformed into a canonical filter payload.
- Backend translates filters into core structures and applies them per universe.
- Diagnostics collect first-failing reasons for rejections.

```mermaid
sequenceDiagram
participant UI as "Filter Panel"
participant Ctx as "Filter Context"
participant Req as "PortfolioRequest"
participant PE as "PortfolioEngine"
participant CF as "Core Filtering"
UI->>Ctx : "User edits filters"
Ctx->>Req : "Build request payload"
Req->>PE : "PortfolioRequest"
PE->>PE : "_translate_filters()"
PE->>CF : "apply_hard_exclusions()"
CF-->>PE : "eligible, rejected"
PE->>CF : "apply_parameter_filters()"
CF-->>PE : "eligible, rejected"
PE->>PE : "Aggregate diagnostics"
```

**Diagram sources**
- [FilterContext.tsx:365-441](file://GiantsEye/contexts/FilterContext.tsx#L365-L441)
- [filter-panel.tsx:310-657](file://GiantsEye/components/portfolio/filter-panel.tsx#L310-L657)
- [portfolio_engine.py:47-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L47-L83)
- [portfolio_engine.py:172-278](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L172-L278)

**Section sources**
- [portfolio_engine.py:47-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L47-L83)
- [portfolio_engine.py:172-278](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L172-L278)

### Filter Categories and Logical Operators
- Include/Exclude lists: allowlists and blocklists at category, brand, and ASIN levels.
- Flags: boolean flags that cause immediate exclusion when true.
- Numeric ranges: min/max constraints with optional missing-value handling.
- Text search: contains/exact/mode selection (schema supports this).
- Multi-select enums: category, brand, approval status, etc.
- Boolean include/exclude toggles: include/exclude/any semantics.

**Section sources**
- [filters.py:8-59](file://pcmEngine/src/pcm_engine/schemas/filters.py#L8-L59)
- [PCM_FILTER_SPECIFICATION_v2.md:81-96](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L81-L96)

### Filter Precedence and Conflict Resolution
- Higher-level filters always take precedence over lower-level ones.
- Category-level filters define universes; brand-level filters refine within those universes; ASIN-level filters finalize eligibility.
- Include lists are processed before exclude lists; if both are present, exclude takes priority.
- First-failing filter is recorded for diagnostics.

**Section sources**
- [PCM_FILTER_SPECIFICATION_v2.md:54-80](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L54-L80)
- [PCM_FILTER_SPECIFICATION_v2.md:400-472](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L400-L472)
- [filtering.py:70-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L186)

### Interaction with Scoring and Ranking
- After filtering, brands are grouped within each universe and scored.
- Brand-level scoring uses immutable metrics computed from the full dataset.
- Final selection uses greedy selection constrained by budget and diversification parameters.

**Section sources**
- [portfolio_engine.py:210-238](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L210-L238)
- [PCM_FILTER_SPECIFICATION_v2.md:442-472](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L442-L472)

### Examples of Common Filter Configurations
- Include specific categories and brands, exclude specific ASINs and approval statuses.
- Enforce price and sales thresholds using numeric ranges.
- Exclude flagged products and variation families.
- Combine category-level and ASIN-level filters for focused universes.

**Section sources**
- [test_phase4_filtering.py:16-184](file://pcmEngine/tests/test_phase4_filtering.py#L16-L184)
- [test_phase4_filtering.py:217-282](file://pcmEngine/tests/test_phase4_filtering.py#L217-L282)

### Custom Filter Development
- Add new numeric fields to the schema with appropriate validators.
- Extend the filter translation to map new UI controls to core structures.
- Ensure missing-value handling aligns with business expectations.
- Add diagnostics and consider performance characteristics for large datasets.

**Section sources**
- [filters.py:19-31](file://pcmEngine/src/pcm_engine/schemas/filters.py#L19-L31)
- [portfolio_engine.py:47-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L47-L83)

## Dependency Analysis
The filtering system integrates tightly with the portfolio engine and relies on immutable metrics to maintain determinism.

```mermaid
graph LR
FE["Filter Panel<br/>filter-panel.tsx"] --> CTX["Filter Context<br/>FilterContext.tsx"]
CTX --> REQ["PortfolioRequest<br/>portfolio_engine.py"]
REQ --> PE["PortfolioEngine<br/>portfolio_engine.py"]
PE --> CF["Core Filtering<br/>filtering.py"]
PE --> CG["Core Grouping<br/>grouping.py"]
PE --> CS["Core Scoring<br/>brand_scoring.py"]
PE --> CR["Core Ranking<br/>ranking.py"]
CF --> SCH["Filter Schemas<br/>filters.py"]
```

**Diagram sources**
- [filter-panel.tsx:310-657](file://GiantsEye/components/portfolio/filter-panel.tsx#L310-L657)
- [FilterContext.tsx:365-441](file://GiantsEye/contexts/FilterContext.tsx#L365-L441)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [filtering.py:70-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L186)
- [filters.py:38-59](file://pcmEngine/src/pcm_engine/schemas/filters.py#L38-L59)

**Section sources**
- [ARCHITECTURE.md:171-196](file://pcmEngine/docs/ARCHITECTURE.md#L171-L196)

## Performance Considerations
- Single-pass cascade prevents recomputation and maintains deterministic performance.
- Immutable metrics eliminate re-aggregation costs and reduce complexity.
- Large-cardinality multi-selects are fetched lazily to avoid large payloads.
- Filter impact diagnostics help users identify the most restrictive filters quickly.
- Numeric coercion and early exits minimize unnecessary work.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Use the filter impact endpoint to identify the bottleneck filter causing zero results.
- Inspect diagnostics for first-failing reasons to understand why products were excluded.
- Validate numeric ranges and missing-value handling to prevent unexpected rejections.
- Confirm include/exclude list semantics and case sensitivity for text fields.
- Verify that category-level filters are not inadvertently excluding all brands/ASINs.

**Section sources**
- [PCM_FILTER_SPECIFICATION_v2.md:1465-1487](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L1465-L1487)
- [test_phase4_filtering.py:252-282](file://pcmEngine/tests/test_phase4_filtering.py#L252-L282)

## Conclusion
The filtering system enforces a strict, deterministic cascade across category, brand, and ASIN levels while supporting rich filter types and robust diagnostics. Its design prioritizes performance, clarity, and maintainability, enabling users to efficiently construct portfolios tailored to their business needs.