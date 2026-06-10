# Filtering System

<cite>
**Referenced Files in This Document**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)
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
This document explains the filtering system used by the PCM Engine to enforce exclusion filters, apply parameter range constraints, and produce diagnostic reports. It focuses on:
- Exclusion filters mechanism and hard exclusion application
- Parameter range filtering and validation
- Filter translation from API-level schemas to core filtering structures
- Filter precedence rules and diagnostic reporting
- Practical design patterns, performance optimization, and debugging techniques

## Project Structure
The filtering system spans three primary areas:
- Core filtering logic: applies hard exclusions and numeric parameter ranges
- Schema definitions: defines API-level filter models and validation
- Service integration: translates API filters into core structures and orchestrates filtering

```mermaid
graph TB
subgraph "API Layer"
PF["Portfolio Filters<br/>(schemas/filters.py)"]
end
subgraph "Service Layer"
PE["PortfolioEngine<br/>(services/portfolio_engine.py)"]
end
subgraph "Core Filtering"
CF["ExclusionFilters<br/>(core/filtering.py)"]
PR["ParameterRange<br/>(core/filtering.py)"]
AE["apply_hard_exclusions()<br/>(core/filtering.py)"]
APF["apply_parameter_filters()<br/>(core/filtering.py)"]
end
subgraph "Tests"
T["test_phase4_filtering.py"]
end
PF --> PE
PE --> CF
PE --> PR
CF --> AE
PR --> APF
AE --> T
APF --> T
```

**Diagram sources**
- [filters.py:631-647](file://pcmEngine/src/pcm_engine/schemas/filters.py#L631-L647)
- [portfolio_engine.py:57-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L57-L83)
- [filtering.py:27-196](file://pcmEngine/src/pcm_engine/core/filtering.py#L27-L196)
- [test_phase4_filtering.py:16-46](file://pcmEngine/tests/test_phase4_filtering.py#L16-L46)

**Section sources**
- [filters.py:631-647](file://pcmEngine/src/pcm_engine/schemas/filters.py#L631-L647)
- [portfolio_engine.py:57-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L57-L83)
- [filtering.py:27-196](file://pcmEngine/src/pcm_engine/core/filtering.py#L27-L196)
- [test_phase4_filtering.py:16-46](file://pcmEngine/tests/test_phase4_filtering.py#L16-L46)

## Core Components
- ExclusionFilters: Defines all exclusion lists (categories, brands, ASINs, variation families, approval statuses, demand classes, flags). Empty list means no exclusions.
- ParameterRange: Defines a single numeric constraint with optional min and max bounds.
- apply_hard_exclusions(): Applies hard exclusion checks in a strict precedence order and records the first failure reason per entity.
- apply_parameter_filters(): Applies numeric min/max constraints across top-level and metrics dictionaries.

Key behaviors:
- Hard exclusions short-circuit: the first matching exclusion determines the reason.
- Numeric ranges support missing values via an allow_missing flag.
- Diagnostic reporting tracks per-entity reasons and aggregate counts.

**Section sources**
- [filters.py:631-647](file://pcmEngine/src/pcm_engine/schemas/filters.py#L631-L647)
- [filtering.py:27-196](file://pcmEngine/src/pcm_engine/core/filtering.py#L27-L196)

## Architecture Overview
The filtering pipeline integrates API-level filter definitions with core filtering logic and produces diagnostic summaries.

```mermaid
sequenceDiagram
participant API as "API Request"
participant PE as "PortfolioEngine"
participant CF as "ExclusionFilters"
participant PR as "ParameterRange"
participant AE as "apply_hard_exclusions()"
participant APF as "apply_parameter_filters()"
participant T as "Test/Diagnostics"
API->>PE : "Provide filters (include/exclude lists, ranges)"
PE->>CF : "Construct ExclusionFilters"
PE->>PR : "Translate ranges to CoreParameterRange"
PE->>AE : "Run hard exclusions"
AE-->>PE : "eligible, rejected"
PE->>APF : "Apply numeric ranges"
APF-->>PE : "filtered products"
PE->>T : "Return results + diagnostics (optional)"
```

**Diagram sources**
- [portfolio_engine.py:57-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L57-L83)
- [filtering.py:27-196](file://pcmEngine/src/pcm_engine/core/filtering.py#L27-L196)
- [test_phase4_filtering.py:16-46](file://pcmEngine/tests/test_phase4_filtering.py#L16-L46)

## Detailed Component Analysis

### ExclusionFilters and Hard Exclusion Application
Hard exclusions are applied in a strict precedence order. The first match determines the reason and halts further checks for that entity.

```mermaid
flowchart TD
Start(["Start apply_hard_exclusions"]) --> Init["Initialize eligible/rejected lists"]
Init --> Loop["For each product"]
Loop --> CheckASIN{"Exclude ASIN?"}
CheckASIN --> |Yes| RejectASIN["Reject EXCLUDED_ASIN"] --> Next
CheckASIN --> |No| CheckBrand{"Exclude Brand?"}
CheckBrand --> |Yes| RejectBrand["Reject EXCLUDED_BRAND"] --> Next
CheckBrand --> |No| CheckCategory{"Exclude Category?"}
CheckCategory --> |Yes| RejectCat["Reject EXCLUDED_CATEGORY"] --> Next
CheckCategory --> |No| CheckVariation{"Exclude Variation Family?"}
CheckVariation --> |Yes| RejectVar["Reject EXCLUDED_VARIATION_FAMILY"] --> Next
CheckVariation --> |No| CheckApproval{"Exclude Approval Status?"}
CheckApproval --> |Yes| RejectApp["Reject EXCLUDED_APPROVAL_STATUS"] --> Next
CheckApproval --> |No| CheckDemand{"Exclude Demand Class?"}
CheckDemand --> |Yes| RejectDem["Reject EXCLUDED_DEMAND_CLASS"] --> Next
CheckDemand --> |No| CheckFlag{"Any Flag True?"}
CheckFlag --> |Yes| RejectFlag["Reject EXCLUDED_FLAG"] --> Next
CheckFlag --> |No| Eligible["Mark eligible"] --> Next
Next --> Loop
Loop --> Done(["Return eligible, rejected"])
```

**Diagram sources**
- [filtering.py:157-185](file://pcmEngine/src/pcm_engine/core/filtering.py#L157-L185)

Implementation highlights:
- Precedence order ensures deterministic outcomes.
- RejectionReason and RejectedEntity capture the first failing filter and details.
- Flags are checked via boolean presence of flag keys.

Validation and translation:
- API-level include/exclude lists are translated into ExclusionFilters.
- Missing include lists default to allowing all; explicit empty exclude lists disable specific categories.

**Section sources**
- [filtering.py:157-185](file://pcmEngine/src/pcm_engine/core/filtering.py#L157-L185)
- [portfolio_engine.py:57-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L57-L83)

### Parameter Range Filtering
Numeric constraints are applied after hard exclusions. Values are looked up in both top-level and nested metrics dictionaries.

```mermaid
flowchart TD
StartPF(["Start apply_parameter_filters"]) --> InitPF["Initialize filtered/rejected lists"]
InitPF --> LoopPF["For each product and range"]
LoopPF --> Lookup["Lookup value in product or metrics"]
Lookup --> AllowMissing{"allow_missing?"}
AllowMissing --> |True| Skip["Skip missing values"] --> NextPF
AllowMissing --> |False| Bounds{"Within bounds?"}
Bounds --> |No| RejectPF["Reject out-of-range"] --> NextPF
Bounds --> |Yes| Keep["Keep product"] --> NextPF
NextPF --> LoopPF
LoopPF --> DonePF(["Return filtered, rejected"])
```

**Diagram sources**
- [filtering.py:188-196](file://pcmEngine/src/pcm_engine/core/filtering.py#L188-L196)

Validation and behavior:
- Ranges support None for open-ended bounds.
- allow_missing controls whether missing values cause rejections or skips.
- Metrics dictionary is supported for nested numeric fields.

**Section sources**
- [filtering.py:188-196](file://pcmEngine/src/pcm_engine/core/filtering.py#L188-L196)

### Filter Translation from API to Core
The service layer converts API-level filters into core structures for processing.

```mermaid
sequenceDiagram
participant API as "API Filters"
participant PE as "PortfolioEngine"
participant CF as "ExclusionFilters"
participant PR as "CoreParameterRange"
API->>PE : "include/exclude lists + parameter_ranges"
PE->>CF : "Build ExclusionFilters (None -> allow all)"
PE->>PR : "Map each range to CoreParameterRange"
CF-->>PE : "Ready for apply_hard_exclusions"
PR-->>PE : "Ready for apply_parameter_filters"
```

**Diagram sources**
- [portfolio_engine.py:57-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L57-L83)
- [filters.py:631-647](file://pcmEngine/src/pcm_engine/schemas/filters.py#L631-L647)

Behavioral notes:
- Include lists default to allowing all when None.
- Exclude lists default to empty when None, meaning no blocks.
- Ranges are translated by mapping field identifiers to canonical keys.

**Section sources**
- [portfolio_engine.py:57-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L57-L83)

### Diagnostic Reporting and Exclusion Tracking
Exclusion tracking captures:
- Per-entity: the first failing filter causing exclusion
- Aggregate: counts per filter excluding entities

```mermaid
classDiagram
class ExclusionRecord {
+string entity_id
+string entity_type
+string excluded_by
+string filter_value
+string actual_value
}
class ExclusionSummary {
+dict~string, int~ counts
}
class FilterResult {
+string[] eligible_asins
+string[] eligible_brands
+string[] eligible_categories
+ExclusionSummary exclusion_summary
+ExclusionRecord[] exclusions
+dict filter_summary
}
FilterResult --> ExclusionSummary : "has"
FilterResult --> ExclusionRecord : "optional"
```

**Diagram sources**
- [PCM_FILTER_SPECIFICATION_v2.md:1022-1045](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L1022-L1045)

Guidance:
- Full diagnostics (per-entity records) are opt-in via diagnostics flag.
- Live count updates rely on aggregate summaries to keep payloads small.

**Section sources**
- [PCM_FILTER_SPECIFICATION_v2.md:1015-1047](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L1015-L1047)

## Dependency Analysis
The filtering system exhibits clean separation of concerns:
- API schemas define filter shapes and defaults
- Service layer translates and orchestrates
- Core filtering enforces rules and produces diagnostics

```mermaid
graph LR
API["schemas/filters.py"] --> PE["services/portfolio_engine.py"]
PE --> CF["core/filtering.py (ExclusionFilters)"]
PE --> PR["core/filtering.py (ParameterRange)"]
CF --> AE["apply_hard_exclusions()"]
PR --> APF["apply_parameter_filters()"]
AE --> T["test_phase4_filtering.py"]
APF --> T
```

**Diagram sources**
- [filters.py:631-647](file://pcmEngine/src/pcm_engine/schemas/filters.py#L631-L647)
- [portfolio_engine.py:57-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L57-L83)
- [filtering.py:27-196](file://pcmEngine/src/pcm_engine/core/filtering.py#L27-L196)
- [test_phase4_filtering.py:16-46](file://pcmEngine/tests/test_phase4_filtering.py#L16-L46)

**Section sources**
- [filters.py:631-647](file://pcmEngine/src/pcm_engine/schemas/filters.py#L631-L647)
- [portfolio_engine.py:57-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L57-L83)
- [filtering.py:27-196](file://pcmEngine/src/pcm_engine/core/filtering.py#L27-L196)
- [test_phase4_filtering.py:16-46](file://pcmEngine/tests/test_phase4_filtering.py#L16-L46)

## Performance Considerations
- Short-circuit evaluation: Hard exclusions stop checking after the first match, minimizing per-entity work.
- List membership checks: Prefer sets for large exclude lists to reduce lookup cost.
- Numeric ranges: Cache resolved metric paths if repeated lookups are expensive.
- Diagnostics: Disable per-entity records in production to reduce payload sizes; rely on aggregate summaries.
- Early termination: If early-exclusion criteria are strong, pre-filter large datasets to reduce downstream processing.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Unexpected exclusions
  - Verify precedence: ASIN-level exclusions take priority over brand/category. Confirm the first failing filter by reviewing diagnostics.
  - Check flag keys: Ensure boolean flags exist under the exact names configured.
- Missing values in numeric ranges
  - Decide on allow_missing semantics. If missing values should pass, enable allow_missing; otherwise, they will be rejected.
- Empty include lists
  - Remember that None means “allow all,” while [] means “allow none.” Confirm intended behavior in the service translation.
- Debugging steps
  - Enable diagnostics to inspect per-entity reasons and filter summaries.
  - Use targeted unit tests to isolate hard exclusion precedence and numeric range behavior.

Relevant references:
- Hard exclusion precedence and rejection reasons
- Numeric range application and allow_missing behavior
- Diagnostic opt-in and summary aggregation

**Section sources**
- [filtering.py:157-185](file://pcmEngine/src/pcm_engine/core/filtering.py#L157-L185)
- [filtering.py:188-196](file://pcmEngine/src/pcm_engine/core/filtering.py#L188-L196)
- [PCM_FILTER_SPECIFICATION_v2.md:1015-1047](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L1015-L1047)

## Conclusion
The filtering system combines deterministic hard exclusions with flexible numeric ranges, driven by validated API schemas and translated into efficient core structures. By understanding precedence, validation semantics, and diagnostic reporting, teams can design robust filters, optimize performance, and troubleshoot effectively.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Filter Design Patterns
- Use include lists sparingly; prefer explicit exclude lists for safer defaults.
- Model numeric constraints as bounded ranges; avoid complex expressions.
- Centralize flag definitions and ensure consistent boolean naming.
- Keep diagnostics opt-in for production to minimize overhead.

[No sources needed since this section provides general guidance]

### Example Scenarios (paths only)
- Hard exclusion precedence test: [test_phase4_filtering.py:16-46](file://pcmEngine/tests/test_phase4_filtering.py#L16-L46)
- API filter schema definition: [filters.py:631-647](file://pcmEngine/src/pcm_engine/schemas/filters.py#L631-L647)
- Service translation to core structures: [portfolio_engine.py:57-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L57-L83)
- Diagnostic reporting model: [PCM_FILTER_SPECIFICATION_v2.md:1022-1045](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md#L1022-L1045)