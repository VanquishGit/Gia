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
This document provides comprehensive documentation for filter models and configuration schemas used in the PCM Engine. It covers filter parameter structures, preset filter configurations, dynamic filter building patterns, filter types, validation rules, serialization formats, and how filters are applied during workbook parsing and portfolio construction. The goal is to enable developers and analysts to configure and apply filters effectively across the system.

## Project Structure
The filter-related functionality spans several modules:
- Schemas define typed filter models and request/response structures
- Core filtering logic implements evaluation and composition of filters
- Services orchestrate workbook parsing and portfolio construction with filters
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
subgraph "API"
RW["api/routes_workbooks.py"]
end
F --> CF
CF --> WP
CF --> PE
RW --> WP
RW --> PE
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

## Core Components
This section documents the primary filter models and configuration schemas that define how filters are structured, validated, and serialized.

- Filter Parameter Structures
  - Typed filter models define the shape of filter parameters, including operators, value types, and nesting semantics
  - Enums specify supported filter operators and operand types
  - Request schemas encapsulate filter payloads for API consumption

- Preset Filter Configurations
  - Predefined filter sets for common use cases (e.g., brand scoring, ranking, grouping)
  - Configuration templates that combine multiple filter conditions

- Dynamic Filter Building Patterns
  - Composition of filters via logical operators (AND, OR)
  - Runtime evaluation against workbook data and portfolio constructs

- Validation Rules
  - Type checking for operands and operators
  - Operator-specific constraints (e.g., single vs. multi-value operators)
  - Cross-field validation for dependent filters

- Serialization Formats
  - JSON-compatible structures for transport and persistence
  - Schema-driven serialization/deserialization with strict typing

**Section sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

## Architecture Overview
The filter pipeline integrates schemas, core logic, and services to evaluate filters during workbook parsing and portfolio construction.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_workbooks.py"
participant Parser as "workbook_parser.py"
participant Filters as "core/filtering.py"
participant Engine as "portfolio_engine.py"
Client->>API : "POST /workbooks/{id}/parse with filter payload"
API->>Parser : "parse_workbook(workbook_id, filters)"
Parser->>Filters : "evaluate_filters(data_rows, compiled_filters)"
Filters-->>Parser : "filtered_rows"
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
Filter models define the structure and constraints for applying conditions to workbook data. They support:
- Field-based comparisons (equality, inequality, range)
- Set membership checks (in, not_in)
- Pattern matching (contains, starts_with, ends_with)
- Logical composition (and, or) for complex conditions

Key characteristics:
- Strongly typed operators and operands
- Nested filter groups for hierarchical logic
- Enumerated operator sets for consistency and validation
- Serialization to/from JSON for API compatibility

```mermaid
classDiagram
class FilterModel {
+operator
+field
+values
+filters
+logical_op
}
class OperatorEnum {
+EQUAL
+NOT_EQUAL
+IN
+NOT_IN
+CONTAINS
+STARTS_WITH
+ENDS_WITH
+LESS_THAN
+LESS_EQUAL
+GREATER_THAN
+GREATER_EQUAL
+AND
+OR
}
FilterModel --> OperatorEnum : "uses"
```

**Diagram sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

**Section sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

### Filter Evaluation Logic
The core filtering module evaluates filter expressions against data rows. It supports:
- Single-row evaluation with operator dispatch
- Group-level evaluation with short-circuiting
- Type coercion and normalization for consistent comparison
- Error handling for invalid operators or operands

```mermaid
flowchart TD
Start(["Evaluate Filter"]) --> CheckType{"Is Filter a Group?"}
CheckType --> |Yes| EvalGroup["Evaluate Sub-Filters with Logical Op"]
CheckType --> |No| ApplyOp["Apply Operator to Field Value"]
EvalGroup --> GroupResult{"Result"}
ApplyOp --> Compare["Compare Values with Operator"]
GroupResult --> GroupResult
Compare --> CompareResult{"Result"}
GroupResult --> Return["Return Group Result"]
CompareResult --> Return
```

**Diagram sources**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

**Section sources**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

### Workbook Parsing with Filters
During workbook parsing, filters are applied to raw data to produce filtered datasets for downstream processing. The parser:
- Loads workbook data and metadata
- Compiles filter definitions into executable expressions
- Iterates over rows and applies filter evaluation
- Produces filtered datasets for portfolio construction

```mermaid
sequenceDiagram
participant Parser as "workbook_parser.py"
participant Filters as "core/filtering.py"
participant Data as "Workbook Rows"
Parser->>Parser : "load_workbook()"
Parser->>Filters : "compile_filters(filter_models)"
loop For each row
Parser->>Filters : "evaluate(row, compiled_filters)"
Filters-->>Parser : "include_row?"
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
After filtering, the portfolio engine builds portfolios from filtered data. Filters influence:
- Eligibility criteria for assets
- Aggregation boundaries and groupings
- Scoring weights and ranking orders

```mermaid
sequenceDiagram
participant Engine as "portfolio_engine.py"
participant Filters as "core/filtering.py"
participant Data as "Filtered Dataset"
Engine->>Engine : "initialize_portfolio_config()"
Engine->>Filters : "apply_filters_to_portfolio(data)"
Filters-->>Engine : "eligible_assets"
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
Preset configurations demonstrate typical filter setups:
- Brand scoring filters: restrict to specific brands and categories
- Ranking filters: apply thresholds for sales or rating metrics
- Grouping filters: segment data by region or product line

These presets are defined in configuration files and templates, enabling quick deployment with consistent behavior.

**Section sources**
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)

### API Integration and Request Payloads
Filter requests are integrated into workbook parsing APIs. The request schemas define:
- Filter payload structure
- Validation rules for operator and operand combinations
- Serialization format for transport

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_workbooks.py"
participant Parser as "workbook_parser.py"
participant Filters as "core/filtering.py"
Client->>API : "POST /workbooks/{id}/parse {filters : ...}"
API->>Parser : "parse_workbook(filters)"
Parser->>Filters : "evaluate_filters(data, filters)"
Filters-->>Parser : "filtered_rows"
Parser-->>API : "parsed_data"
API-->>Client : "response"
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

## Dependency Analysis
Filter models depend on enums for operators and are consumed by core filtering logic, which in turn is used by workbook parsing and portfolio construction services. The API layer coordinates these dependencies.

```mermaid
graph TB
E["schemas/enums.py"] --> F["schemas/filters.py"]
F --> CF["core/filtering.py"]
CF --> WP["services/workbook_parser.py"]
CF --> PE["services/portfolio_engine.py"]
RQ["schemas/requests.py"] --> RW["api/routes_workbooks.py"]
RW --> WP
RW --> PE
```

**Diagram sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

**Section sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

## Performance Considerations
- Prefer indexed or pre-filtered datasets to reduce evaluation overhead
- Use AND clauses to narrow candidate sets early
- Avoid expensive pattern matching operators on large datasets
- Cache compiled filter expressions when evaluating the same filters repeatedly
- Minimize nested filter groups to reduce recursive evaluation depth

## Troubleshooting Guide
Common issues and resolutions:
- Invalid operator or operand combination: Verify operator support and operand types against enum definitions
- Empty or unexpected results: Confirm filter logic aligns with data types and null handling
- Performance degradation: Review filter complexity and consider simplifying nested conditions
- Serialization errors: Ensure filter payloads conform to request schemas and use supported operators

Validation and test coverage:
- Unit tests validate filter evaluation correctness and edge cases
- Integration tests confirm filter application during workbook parsing and portfolio construction

**Section sources**
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)

## Conclusion
Filter models and configuration schemas provide a robust foundation for applying targeted conditions across workbook parsing and portfolio construction. By leveraging typed operators, structured schemas, and efficient evaluation logic, the system enables precise data processing while maintaining performance and reliability. Proper configuration and validation ensure predictable outcomes for downstream analytics and reporting.