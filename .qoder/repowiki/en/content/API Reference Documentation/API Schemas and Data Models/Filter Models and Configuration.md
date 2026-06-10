# Filter Models and Configuration

<cite>
**Referenced Files in This Document**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)
</cite>

## Update Summary
**Changes Made**
- Updated filter model documentation to include new allowCategories and allowBrands fields
- Added comprehensive coverage of the allow/block filtering paradigm
- Enhanced filter evaluation logic documentation to reflect include/exclude priority rules
- Updated API integration examples to show new filter payload structure
- Added Frontend integration documentation for allow/block filter components

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Allow/Block Filtering Paradigm](#allowblock-filtering-paradigm)
7. [Frontend Integration](#frontend-integration)
8. [Dependency Analysis](#dependency-analysis)
9. [Performance Considerations](#performance-considerations)
10. [Troubleshooting Guide](#troubleshooting-guide)
11. [Conclusion](#conclusion)

## Introduction
This document provides comprehensive documentation for filter models and configuration schemas used in the PCM Engine. It covers filter parameter structures, preset filter configurations, dynamic filter building patterns, filter types, validation rules, serialization formats, and how filters are applied during workbook parsing and portfolio construction. The system now supports an advanced allow/block filtering paradigm with explicit include lists (allowlists) and exclude lists (blocklists) for categories, brands, and other product attributes.

## Project Structure
The filter-related functionality spans several modules with enhanced support for allow/block filtering:
- Schemas define typed filter models and request/response structures with include/exclude fields
- Core filtering logic implements evaluation and composition of filters with priority rules
- Services orchestrate workbook parsing and portfolio construction with filters
- Frontend components provide allow/block filter interfaces
- Tests validate filter behavior and integration points

```mermaid
graph TB
subgraph "Schemas"
F["schemas/filters.py"]
W["schemas/workbook.py"]
R["schemas/requests.py"]
P["schemas/portfolio.py"]
E["schemas/enums.py"]
end
subgraph "Core"
CF["core/filtering.py"]
end
subgraph "Services"
WP["services/workbook_parser.py"]
PE["services/portfolio_engine.py"]
end
subgraph "Frontend"
FR["lib/filter-request.ts"]
ABF["filter-sections/allow-block-filters.tsx"]
end
subgraph "API"
RW["api/routes_workbooks.py"]
end
F --> CF
CF --> WP
CF --> PE
RW --> WP
RW --> PE
FR --> RW
ABF --> FR
W --> RW
R --> RW
P --> PE
E --> F
```

**Diagram sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)

**Section sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)

## Core Components
This section documents the primary filter models and configuration schemas that define how filters are structured, validated, and serialized with the new allow/block paradigm.

- **Filter Parameter Structures**
  - Typed filter models define the shape of filter parameters, including operators, value types, and nesting semantics
  - **New**: Include/exclude fields for categories, brands, ASINs, and other product attributes
  - **New**: Explicit allowlist (`include_*`) and blocklist (`exclude_*`) semantics
  - Enums specify supported filter operators and operand types
  - Request schemas encapsulate filter payloads for API consumption

- **Preset Filter Configurations**
  - Predefined filter sets for common use cases (e.g., brand scoring, ranking, grouping)
  - Configuration templates that combine multiple filter conditions
  - **New**: Allow/block filter presets for controlled product inclusion

- **Dynamic Filter Building Patterns**
  - Composition of filters via logical operators (AND, OR)
  - Runtime evaluation against workbook data and portfolio constructs
  - **New**: Priority-based evaluation with include taking precedence over exclude

- **Validation Rules**
  - Type checking for operands and operators
  - Operator-specific constraints (e.g., single vs. multi-value operators)
  - Cross-field validation for dependent filters
  - **New**: Include/exclude list validation and conflict resolution

- **Serialization Formats**
  - JSON-compatible structures for transport and persistence
  - Schema-driven serialization/deserialization with strict typing
  - **New**: Frontend-to-backend filter payload transformation

**Section sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)

## Architecture Overview
The filter pipeline integrates schemas, core logic, services, and frontend components to evaluate filters during workbook parsing and portfolio construction with the new allow/block paradigm.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_workbooks.py"
participant Parser as "workbook_parser.py"
participant Filters as "core/filtering.py"
participant Engine as "portfolio_engine.py"
Client->>API : "POST /workbooks/{id}/parse with allow/block filter payload"
API->>Parser : "parse_workbook(workbook_id, filters)"
Parser->>Filters : "apply_hard_exclusions(data_rows, include/exclude filters)"
Filters-->>Parser : "filtered_rows with priority rules"
Parser->>Engine : "build_portfolio(filtered_data)"
Engine-->>API : "portfolio_result"
API-->>Client : "response"
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

## Detailed Component Analysis

### Filter Models and Types
Filter models define the structure and constraints for applying conditions to workbook data with the new allow/block paradigm. They support:
- Field-based comparisons (equality, inequality, range)
- Set membership checks (in, not_in)
- Pattern matching (contains, starts_with, ends_with)
- Logical composition (and, or) for complex conditions
- **New**: Explicit include lists (allowlists) and exclude lists (blocklists)

Key characteristics:
- Strongly typed operators and operands
- Nested filter groups for hierarchical logic
- Enumerated operator sets for consistency and validation
- **New**: Include/exclude priority rules with explicit semantics
- Serialization to/from JSON for API compatibility

```mermaid
classDiagram
class PortfolioFilterSet {
+include_categories : list[str] | None
+exclude_categories : list[str] | None
+include_brands : list[str] | None
+exclude_brands : list[str] | None
+include_asins : list[str] | None
+exclude_asins : list[str] | None
+exclude_variation_families : list[str] | None
+exclude_approval_statuses : list[str] | None
+parameter_ranges : list[ParameterRange]
+asin_filters : dict[str, Any] | None
+brand_filters : dict[str, Any] | None
+category_filters : dict[str, Any] | None
}
class ExclusionFilters {
+include_categories : list[str] | None
+include_brands : list[str] | None
+include_asins : list[str] | None
+exclude_categories : list[str]
+exclude_brands : list[str]
+exclude_asins : list[str]
+exclude_variation_families : list[str]
+exclude_approval_statuses : list[str]
+exclude_demand_classes : list[str]
+exclude_flags : list[str]
}
class ParameterRange {
+key : str
+min_value : float | None
+max_value : float | None
}
PortfolioFilterSet --> ExclusionFilters : "converts to"
ExclusionFilters --> ParameterRange : "supports"
```

**Diagram sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

**Section sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

### Filter Evaluation Logic
The core filtering module evaluates filter expressions against data rows with priority rules for the allow/block paradigm. It supports:
- Single-row evaluation with operator dispatch
- Group-level evaluation with short-circuiting
- **New**: Include/exclude priority rules where include takes precedence
- Type coercion and normalization for consistent comparison
- Error handling for invalid operators or operands

```mermaid
flowchart TD
Start(["Evaluate Filter"]) --> CheckInclude{"Include Lists Exist?"}
CheckInclude --> |Yes| CheckIncludeValues{"Include Values Match?"}
CheckInclude --> |No| CheckExclude{"Exclude Lists Match?"}
CheckIncludeValues --> |Yes| Include["Include Product"]
CheckIncludeValues --> |No| Reject["Reject Product"]
CheckExclude --> |Yes| Reject
CheckExclude --> |No| Continue["Continue to Next Check"]
Continue --> CheckNext{"Next Filter Type?"}
CheckNext --> |Yes| CheckExclude
CheckNext --> |No| Include
```

**Diagram sources**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

**Section sources**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

### Workbook Parsing with Filters
During workbook parsing, filters are applied to raw data to produce filtered datasets for downstream processing with the new allow/block paradigm. The parser:
- Loads workbook data and metadata
- **New**: Converts frontend allow/block state to backend filter format
- Compiles filter definitions into executable expressions
- Iterates over rows and applies filter evaluation with priority rules
- Produces filtered datasets for portfolio construction

```mermaid
sequenceDiagram
participant Parser as "workbook_parser.py"
participant Filters as "core/filtering.py"
participant Data as "Workbook Rows"
Parser->>Parser : "load_workbook()"
Parser->>Filters : "apply_hard_exclusions(compiled_filters)"
loop For each row
Parser->>Filters : "evaluate(row, include/exclude rules)"
Filters-->>Parser : "include_row? with priority"
Parser->>Parser : "add_to_filtered_dataset"
end
Parser-->>Parser : "return filtered_dataset"
```

**Diagram sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

### Portfolio Construction with Filters
After filtering, the portfolio engine builds portfolios from filtered data with the new allow/block filtering rules. Filters influence:
- Eligibility criteria for assets with explicit include/exclude logic
- Aggregation boundaries and groupings
- Scoring weights and ranking orders
- **New**: Priority-based asset eligibility based on include/exclude rules

```mermaid
sequenceDiagram
participant Engine as "portfolio_engine.py"
participant Filters as "core/filtering.py"
participant Data as "Filtered Dataset"
Engine->>Engine : "initialize_portfolio_config()"
Engine->>Filters : "apply_hard_exclusions_to_portfolio(data)"
Filters-->>Engine : "eligible_assets with priority rules"
Engine->>Engine : "aggregate_and_score(eligible_assets)"
Engine-->>Engine : "construct_portfolio()"
```

**Diagram sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

### Filter Configuration Examples
Preset configurations demonstrate typical filter setups with the new allow/block paradigm:
- **Brand scoring filters**: Restrict to specific brands using include lists while excluding unwanted categories
- **Ranking filters**: Apply thresholds for sales or rating metrics with controlled inclusion
- **Grouping filters**: Segment data by region or product line with explicit allow/block rules
- **New**: Allow/block filter presets for controlled product inclusion and exclusion

These presets are defined in configuration files and templates, enabling quick deployment with consistent behavior and explicit filtering rules.

**Section sources**
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)

### API Integration and Request Payloads
Filter requests are integrated into workbook parsing APIs with the new allow/block format. The request schemas define:
- **New**: Include/exclude filter payload structure with explicit semantics
- Filter payload structure with allow/block fields
- Validation rules for operator and operand combinations
- **New**: Frontend-to-backend filter transformation functions
- Serialization format for transport

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_workbooks.py"
participant Parser as "workbook_parser.py"
participant Filters as "core/filtering.py"
Client->>API : "POST /workbooks/{id}/parse {include/exclude filters}"
API->>Parser : "parse_workbook(filters)"
Parser->>Filters : "apply_hard_exclusions(data, filters)"
Filters-->>Parser : "filtered_rows with priority rules"
Parser-->>API : "parsed_data"
API-->>Client : "response"
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)

## Allow/Block Filtering Paradigm

### Include vs Exclude Semantics
The new filter system implements a clear allow/block distinction:

**Include Lists (Allowlists)**:
- `include_categories`: Only products in specified categories are allowed
- `include_brands`: Only products from specified brands are allowed  
- `include_asins`: Only specified ASINs are included
- **Behavior**: `None` = allow all, `[]` = allow none, `[items]` = allow subset

**Exclude Lists (Blocklists)**:
- `exclude_categories`: Products in specified categories are blocked
- `exclude_brands`: Products from specified brands are blocked
- `exclude_asins`: Specified ASINs are excluded
- **Behavior**: Always active when present, override include rules

### Priority Rules
The system follows strict priority rules:
1. **Include lists take precedence** over exclude lists
2. **Exclude lists are processed first** for blocking
3. **Include lists act as final gatekeepers** for remaining products
4. **Empty include lists reject all products** (`[]` = no products allowed)

### Filter Application Order
The evaluation order ensures deterministic results:
1. ASIN include/exclude checks
2. Brand include/exclude checks  
3. Category include/exclude checks
4. Variation family exclude checks
5. Approval status exclude checks
6. Demand class exclude checks
7. Flag-based exclude checks

**Section sources**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)

## Frontend Integration

### Allow/Block Filter Components
The frontend provides intuitive allow/block filter interfaces:

**AllowBlockFiltersSection Component**:
- Multi-select filters for categories, brands, ASINs, variation families, and approval statuses
- Separate allow and exclude controls for each filter type
- Real-time badge counting for active filters
- Gated behind grouping and presentation configuration

**Filter State Management**:
- `allowCategories`, `allowBrands`: Sets of allowed items
- `excludeCategories`, `excludeBrands`: Sets of excluded items  
- Automatic conversion to backend filter format
- Real-time filter count calculation

### Frontend-to-Backend Transformation
The `buildFiltersFromState` function converts frontend filter state to backend format:

```typescript
export function buildFiltersFromState(
  state: PortfolioFilterState
): PortfolioFilterSet {
  return {
    include_categories: resolveIncludeList(
      state.allowCategories,
      allCategories
    ),
    include_brands: resolveIncludeList(state.allowBrands, allBrands),
    exclude_categories: Array.from(state.excludeCategories),
    exclude_brands: Array.from(state.excludeBrands),
    exclude_asins: Array.from(state.excludeAsins),
    // ... other exclude fields
  };
}
```

**Section sources**
- [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)

## Dependency Analysis
Filter models depend on enums for operators and are consumed by core filtering logic, which in turn is used by workbook parsing and portfolio construction services. The API layer coordinates these dependencies with enhanced frontend integration.

```mermaid
graph TB
E["schemas/enums.py"] --> F["schemas/filters.py"]
F --> CF["core/filtering.py"]
CF --> WP["services/workbook_parser.py"]
CF --> PE["services/portfolio_engine.py"]
RQ["schemas/requests.py"] --> RW["api/routes_workbooks.py"]
RW --> WP
RW --> PE
FR["lib/filter-request.ts"] --> RW
ABF["filter-sections/allow-block-filters.tsx"] --> FR
```

**Diagram sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)

**Section sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)

## Performance Considerations
- **Include lists optimization**: `None` values indicate "allow all" and bypass filtering
- **Empty include lists**: `[]` values efficiently reject all products without iteration
- **Prefer include lists for large allowlists**: More efficient than extensive exclude lists
- **Use AND clauses strategically**: Narrow candidate sets early with include filters
- **Avoid expensive pattern matching**: On large datasets with include/exclude combinations
- **Cache compiled filter expressions**: When evaluating the same filters repeatedly
- **Minimize nested filter groups**: Reduce recursive evaluation depth in complex scenarios

## Troubleshooting Guide
Common issues and resolutions with the new allow/block paradigm:

**Filter Logic Issues**:
- **Include list overrides exclude unexpectedly**: Verify include list is not `None` (which allows all)
- **Empty include list rejects everything**: Remember `[]` means "allow none"
- **Conflicting allow/block rules**: Include takes precedence over exclude
- **Case sensitivity issues**: Brand filtering is case-insensitive, categories are case-insensitive

**Performance Issues**:
- **Large exclude lists slow performance**: Consider using include lists instead
- **Complex nested conditions**: Simplify filter logic to improve evaluation speed
- **Memory usage with large filter sets**: Monitor filter size and optimize filter strategies

**Serialization and API Issues**:
- **Invalid filter payload format**: Ensure proper include/exclude field structure
- **Frontend-to-backend transformation errors**: Verify filter state conversion functions
- **Missing filter fields**: Include all required filter fields in API requests

**Validation and Test Coverage**:
- Unit tests validate filter evaluation correctness with include/exclude priority rules
- Integration tests confirm filter application during workbook parsing and portfolio construction
- **New**: Tests cover empty include list behavior and priority rule enforcement

**Section sources**
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

## Conclusion
Filter models and configuration schemas provide a robust foundation for applying targeted conditions across workbook parsing and portfolio construction with the new allow/block paradigm. The explicit include/exclude distinction enables precise control over product inclusion while maintaining performance and reliability. By leveraging typed operators, structured schemas, efficient evaluation logic with priority rules, and comprehensive frontend integration, the system enables sophisticated data processing while ensuring predictable outcomes for downstream analytics and reporting. The new allow/block filtering approach provides clearer semantics and more intuitive control over product selection processes.