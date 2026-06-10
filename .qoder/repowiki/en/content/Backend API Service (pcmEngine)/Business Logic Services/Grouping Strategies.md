# Grouping Strategies

<cite>
**Referenced Files in This Document**
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)
- [test_phase5_grouping.py](file://pcmEngine/tests/test_phase5_grouping.py)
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
This document explains the grouping strategies used to organize products into logical categories for portfolio construction. It covers grouping criteria, hierarchical structures, aggregation methods, and how grouping supports diversification, category constraints, and risk management. It also describes dynamic grouping based on market conditions and portfolio optimization requirements, and demonstrates integration with other business logic components.

## Project Structure
The grouping functionality resides in the core engine and is exercised by service-level logic and tests. The primary grouping logic is implemented in the core module and consumed by the portfolio engine during construction.

```mermaid
graph TB
subgraph "Core"
G["grouping.py<br/>Defines BrandGroup and grouping functions"]
end
subgraph "Services"
PE["portfolio_engine.py<br/>Builds portfolios per universe"]
end
subgraph "Tests"
TG["test_phase5_grouping.py<br/>Validates grouping behavior"]
end
subgraph "Docs"
SPEC["PCM_FILTER_SPECIFICATION_v2.md<br/>Describes universe and presentation modes"]
end
G --> PE
PE --> TG
SPEC --> PE
SPEC --> G
```

**Diagram sources**
- [grouping.py:1-48](file://pcmEngine/src/pcm_engine/core/grouping.py#L1-L48)
- [portfolio_engine.py:330-364](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L330-L364)
- [PCM_FILTER_SPECIFICATION_v2.md:101-142](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L101-L142)
- [test_phase5_grouping.py:1-64](file://pcmEngine/tests/test_phase5_grouping.py#L1-L64)

**Section sources**
- [grouping.py:1-48](file://pcmEngine/src/pcm_engine/core/grouping.py#L1-L48)
- [portfolio_engine.py:330-364](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L330-L364)
- [PCM_FILTER_SPECIFICATION_v2.md:101-142](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L101-L142)
- [test_phase5_grouping.py:1-64](file://pcmEngine/tests/test_phase5_grouping.py#L1-L64)

## Core Components
- BrandGroup: A frozen dataclass representing a grouped brand within a portfolio universe. It aggregates counts, revenue, and risk metrics and includes brand-level scores used downstream for ranking and selection.
- group_products_into_universes: Splits products into portfolio universes by category or subcategory, with optional filtering and fallback to an "Uncategorised" bucket for missing values.
- group_brands_in_universe: Groups products by brand within a universe, precomputing counts, total revenue, and average risk to support efficient scoring and ranking.

These components enable:
- Hierarchical categorization aligned with business taxonomy (category → subcategory).
- Flexible universe selection to balance diversification vs concentration.
- Efficient aggregation for scoring and risk management.

**Section sources**
- [grouping.py:7-25](file://pcmEngine/src/pcm_engine/core/grouping.py#L7-L25)
- [grouping.py:27-48](file://pcmEngine/src/pcm_engine/core/grouping.py#L27-L48)

## Architecture Overview
The grouping pipeline operates at two levels:
- Universe formation: Products are partitioned into universes by category or subcategory.
- Brand-level grouping: Within each universe, products are grouped by brand and aggregated for scoring.

```mermaid
sequenceDiagram
participant Client as "Caller"
participant Engine as "PortfolioEngine"
participant Group as "grouping.py"
participant Brand as "BrandGroup"
Client->>Engine : "Build portfolio with universe level"
Engine->>Group : "group_products_into_universes(products,<br/>portfolio_level, portfolio_filter)"
Group-->>Engine : "universes : dict[name, list[product]]"
loop For each universe
Engine->>Group : "group_brands_in_universe(products_in_universe)"
Group-->>Engine : "brands : list[BrandGroup]"
Engine->>Engine : "Aggregate metrics and compute scores"
end
Engine-->>Client : "Portfolio results per universe"
```

**Diagram sources**
- [portfolio_engine.py:330-364](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L330-L364)
- [grouping.py:27-48](file://pcmEngine/src/pcm_engine/core/grouping.py#L27-L48)

## Detailed Component Analysis

### Universe-Level Grouping
Universe formation partitions products into disjoint sets determined by category or subcategory. The function:
- Selects the grouping key based on the requested portfolio level.
- Assigns products to named universes or to "Uncategorised" if the key is missing.
- Optionally restricts universes to a provided filter list.

```mermaid
flowchart TD
Start(["Start group_products_into_universes"]) --> Init["Initialize empty universes dict"]
Init --> Iterate["Iterate over products"]
Iterate --> KeySel["Select key: 'category' or 'subcategory'"]
KeySel --> HasKey{"Key present and non-empty?"}
HasKey --> |Yes| Bucket["Add product to universes[key]"]
HasKey --> |No| Uncat["Add product to 'Uncategorised' bucket"]
Bucket --> Next["Next product"]
Uncat --> Next
Next --> FilterCheck{"Filter list provided?"}
FilterCheck --> |Yes| ApplyFilter["Keep only filtered universe names"]
FilterCheck --> |No| KeepAll["Keep all universes"]
ApplyFilter --> Done(["Return universes"])
KeepAll --> Done
```

**Diagram sources**
- [grouping.py:27-48](file://pcmEngine/src/pcm_engine/core/grouping.py#L27-L48)
- [test_phase5_grouping.py:9-22](file://pcmEngine/tests/test_phase5_grouping.py#L9-L22)

**Section sources**
- [grouping.py:27-48](file://pcmEngine/src/pcm_engine/core/grouping.py#L27-L48)
- [PCM_FILTER_SPECIFICATION_v2.md:101-110](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L101-L110)
- [test_phase5_grouping.py:9-22](file://pcmEngine/tests/test_phase5_grouping.py#L9-L22)

### Brand-Level Grouping and Aggregation
Within each universe, products are grouped by brand and aggregated to produce:
- Count of eligible products per brand.
- Total estimated revenue.
- Average risk multiplier.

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
- [test_phase5_grouping.py:51-64](file://pcmEngine/tests/test_phase5_grouping.py#L51-L64)

### Integration with Portfolio Construction
The portfolio engine orchestrates universe creation and brand aggregation, then computes portfolio-level summaries and selections. It:
- Iterates over universes produced by the grouping logic.
- Builds results per universe using configuration and scoring parameters.
- Aggregates across universes for summary statistics.

```mermaid
sequenceDiagram
participant PE as "PortfolioEngine"
participant GU as "group_products_into_universes"
participant GB as "group_brands_in_universe"
participant Out as "PortfolioResults"
PE->>GU : "Partition products into universes"
GU-->>PE : "universes"
loop For each universe
PE->>GB : "Group products by brand and aggregate"
GB-->>PE : "BrandGroup list"
PE->>PE : "Compute scores and summaries"
end
PE-->>Out : "Final portfolio results"
```

**Diagram sources**
- [portfolio_engine.py:330-364](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L330-L364)
- [grouping.py:27-48](file://pcmEngine/src/pcm_engine/core/grouping.py#L27-L48)

**Section sources**
- [portfolio_engine.py:330-364](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L330-L364)

### Dynamic Grouping and Market Conditions
Dynamic grouping can be adapted to changing market conditions by:
- Adjusting the portfolio level (category vs subcategory) to shift focus between broad categories and niche segments.
- Applying filters to include or exclude specific universes based on macro trends or constraints.
- Updating aggregation weights and scoring criteria to reflect evolving risk and return expectations.

This flexibility aligns with the specification’s universe and presentation modes, enabling tailored strategies for different market environments.

**Section sources**
- [PCM_FILTER_SPECIFICATION_v2.md:101-142](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L101-L142)

## Dependency Analysis
Grouping depends on product-level attributes and is consumed by the portfolio engine. Tests validate correctness of grouping behavior and aggregations.

```mermaid
graph LR
P["Products"] --> GU["group_products_into_universes"]
GU --> PE["PortfolioEngine"]
GU --> GB["group_brands_in_universe"]
GB --> PE
PE --> R["Portfolio Results"]
T["Unit Tests"] --> GU
T --> GB
```

**Diagram sources**
- [grouping.py:27-48](file://pcmEngine/src/pcm_engine/core/grouping.py#L27-L48)
- [portfolio_engine.py:330-364](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L330-L364)
- [test_phase5_grouping.py:1-64](file://pcmEngine/tests/test_phase5_grouping.py#L1-L64)

**Section sources**
- [grouping.py:27-48](file://pcmEngine/src/pcm_engine/core/grouping.py#L27-L48)
- [portfolio_engine.py:330-364](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L330-L364)
- [test_phase5_grouping.py:1-64](file://pcmEngine/tests/test_phase5_grouping.py#L1-L64)

## Performance Considerations
- Universe formation: Single pass over products with dictionary-based bucketing; O(n) time, O(n) space.
- Brand aggregation: Second pass per universe; overhead proportional to universe size.
- Filtering: Early restriction reduces downstream computation.
- Risk and revenue aggregation: Constant-time per product; suitable for large datasets.
- Recommendations:
  - Pre-filter universes when possible to reduce iteration cost.
  - Cache repeated computations if grouping is reused across runs.
  - Consider streaming or chunked processing for very large workbooks.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing category/subcategory fields:
  - Products without keys are placed under "Uncategorised". Verify data ingestion and column mapping.
- Unexpected universe counts:
  - Confirm portfolio level selection and filter lists. Validate that filters are case-sensitive and exact.
- Incorrect brand aggregations:
  - Ensure numeric fields (revenue, risk) are properly coerced before grouping. Review aggregation logic for edge cases (empty groups, nulls).
- Divergence from expected diversification:
  - Switch universe level (category vs subcategory) or adjust presentation mode to balance concentration vs diversification.

Validation references:
- Universe grouping tests confirm correct bucketing and filtering behavior.
- Brand aggregation tests verify counts, revenue totals, and average risk calculations.

**Section sources**
- [test_phase5_grouping.py:9-22](file://pcmEngine/tests/test_phase5_grouping.py#L9-L22)
- [test_phase5_grouping.py:39-49](file://pcmEngine/tests/test_phase5_grouping.py#L39-L49)
- [test_phase5_grouping.py:51-64](file://pcmEngine/tests/test_phase5_grouping.py#L51-L64)

## Conclusion
The grouping strategy provides a robust foundation for portfolio construction by:
- Defining clear hierarchical universes aligned with business taxonomy.
- Enabling flexible selection of universe granularity to meet diversification and constraint objectives.
- Precomputing essential aggregates to support fast scoring and risk-aware decisions.
- Integrating seamlessly with portfolio construction logic and validated by unit tests.