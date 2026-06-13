# Filter Sections Modular Architecture

<cite>
**Referenced Files in This Document**
- [README.md](file://GiantsEye/components/portfolio/filter-sections/README.md)
- [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)
- [filter-section-gate.tsx](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx)
- [index.ts](file://GiantsEye/components/portfolio/filter-sections/index.ts)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [filter-metadata.ts](file://GiantsEye/lib/filter-metadata.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [types.ts](file://GiantsEye/lib/types.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
- [filter-multi-select.tsx](file://GiantsEye/components/portfolio/filter-multi-select.tsx)
- [filter-label.tsx](file://GiantsEye/components/ui/filter-label.tsx)
- [button.tsx](file://GiantsEye/components/ui/button.tsx)
- [accordion.tsx](file://GiantsEye/components/ui/accordion.tsx)
- [input.tsx](file://GiantsEye/components/ui/input.tsx)
- [checkbox.tsx](file://GiantsEye/components/ui/checkbox.tsx)
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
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
This document describes the Filter Sections Modular Architecture implemented in the GiantsEye portfolio builder application. The architecture enables dynamic, modular filtering of portfolio data through a structured set of components, contexts, and services. It supports allow/block filtering, multi-select filters, and integrates with backend filtering capabilities in the pcmEngine module. The design emphasizes separation of concerns, reusability, and maintainability across frontend and backend systems.

## Project Structure
The filter architecture spans three primary areas:
- Frontend filter components and contexts in the GiantsEye application
- Shared filter metadata and request builders
- Backend filtering logic and schemas in the pcmEngine module

```mermaid
graph TB
subgraph "GiantsEye Frontend"
FS["Filter Sections<br/>allow-block-filters.tsx<br/>filter-section-gate.tsx"]
FC["FilterContext.tsx"]
FP["filter-panel.tsx"]
RMS["results-panel.tsx"]
FMS["filter-multi-select.tsx"]
UI["UI Components<br/>filter-label.tsx<br/>button.tsx<br/>accordion.tsx"]
end
subgraph "Shared Lib"
FM["filter-metadata.ts"]
FR["filter-request.ts"]
T["types.ts"]
end
subgraph "pcmEngine Backend"
PF["portfolio_engine.py"]
WF["workbook_filter.py"]
SC["schemas/filters.py"]
SP["schemas/portfolio.py"]
SW["schemas/workbook.py"]
end
FS --> FC
FP --> FC
RMS --> FC
FMS --> FC
FC --> FM
FC --> FR
FC --> PF
PF --> WF
PF --> SC
PF --> SP
PF --> SW
UI --> FS
UI --> FP
UI --> RMS
```

**Diagram sources**
- [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)
- [filter-section-gate.tsx](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
- [filter-multi-select.tsx](file://GiantsEye/components/portfolio/filter-multi-select.tsx)
- [filter-metadata.ts](file://GiantsEye/lib/filter-metadata.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [types.ts](file://GiantsEye/lib/types.ts)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

**Section sources**
- [README.md](file://GiantsEye/components/portfolio/filter-sections/README.md)
- [index.ts](file://GiantsEye/components/portfolio/filter-sections/index.ts)

## Core Components
This section outlines the primary building blocks of the filter architecture:

- Allow/Block Filters: Provides user controls for specifying allowed or blocked values across filter categories.
- Filter Section Gate: Manages visibility and activation of filter sections based on current selections.
- Filter Panel: Aggregates filter controls and exposes a unified interface for applying filters.
- Results Panel: Displays filtered results and supports actions like exporting or resetting filters.
- Multi-Select Filter: Enables selection of multiple values within a single filter category.
- Filter Context: Centralized state management for filter selections, metadata, and request construction.
- Filter Metadata: Defines filter categories, types, and validation rules.
- Filter Request Builder: Translates UI selections into backend-compatible filter requests.
- Backend Filtering Services: Implements server-side filtering logic and integrates with schemas.

Key implementation references:
- Filter Sections entry point: [index.ts](file://GiantsEye/components/portfolio/filter-sections/index.ts)
- Allow/Block Filters component: [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)
- Filter Section Gate: [filter-section-gate.tsx](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx)
- Filter Context: [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- Filter Metadata: [filter-metadata.ts](file://GiantsEye/lib/filter-metadata.ts)
- Filter Request Builder: [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- Backend Filtering: [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- Backend Schemas: [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py), [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py), [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

**Section sources**
- [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)
- [filter-section-gate.tsx](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [filter-metadata.ts](file://GiantsEye/lib/filter-metadata.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

## Architecture Overview
The filter architecture follows a layered pattern:
- Presentation Layer: UI components and filter panels render controls and present results.
- State Management: FilterContext coordinates selections and exposes derived state.
- Data Preparation: Filter metadata and request builder translate selections into structured requests.
- Processing Layer: Backend services apply filters against portfolio and workbook data.
- Output Layer: Results panel displays outcomes and supports further actions.

```mermaid
sequenceDiagram
participant UI as "Filter UI"
participant Ctx as "FilterContext"
participant Meta as "Filter Metadata"
participant Req as "Filter Request Builder"
participant BE as "Backend Services"
participant Res as "Results Panel"
UI->>Ctx : "User selects filter values"
Ctx->>Meta : "Validate against metadata"
Ctx->>Req : "Build filter request payload"
Req-->>Ctx : "Structured filter object"
Ctx->>BE : "Submit filter request"
BE-->>Ctx : "Filtered results"
Ctx->>Res : "Render results"
Res-->>UI : "Display outcomes"
```

**Diagram sources**
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [filter-metadata.ts](file://GiantsEye/lib/filter-metadata.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)

## Detailed Component Analysis

### Allow/Block Filters Component
Purpose: Enable users to specify allowed or blocked values for a given filter category. Supports toggling between allow and block modes and updating selections dynamically.

Key behaviors:
- Toggle mode between allow and block
- Add/remove selected values
- Validate selections against metadata
- Notify context of changes

Implementation references:
- Component definition: [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)

```mermaid
classDiagram
class AllowBlockFilters {
+toggleMode()
+addSelection(value)
+removeSelection(value)
+validateSelections()
+onChange()
}
```

**Diagram sources**
- [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)

**Section sources**
- [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)

### Filter Section Gate
Purpose: Control visibility and activation of filter sections based on current selections and metadata availability.

Key behaviors:
- Evaluate whether a section should be visible
- Determine activation state based on selections
- Coordinate with parent filter panel

Implementation references:
- Gate logic: [filter-section-gate.tsx](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx)

```mermaid
flowchart TD
Start(["Gate Evaluation"]) --> HasMeta["Has Metadata Available?"]
HasMeta --> |No| Hide["Hide Section"]
HasMeta --> |Yes| HasSelections["Has Active Selections?"]
HasSelections --> |No| Deactivate["Deactivate Section"]
HasSelections --> |Yes| Activate["Activate Section"]
Hide --> End(["End"])
Deactivate --> End
Activate --> End
```

**Diagram sources**
- [filter-section-gate.tsx](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx)

**Section sources**
- [filter-section-gate.tsx](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx)

### Filter Context
Purpose: Centralized state management for filter selections, metadata, and derived computations. Exposes APIs to update selections, compute requests, and manage reset operations.

Key responsibilities:
- Track active selections per filter category
- Validate selections against metadata
- Build filter requests for backend consumption
- Provide reset and export utilities

Implementation references:
- Context provider: [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- Types and shared types: [types.ts](file://GiantsEye/lib/types.ts)

```mermaid
classDiagram
class FilterContext {
+selections : Map
+metadata : FilterMetadata
+setSelection(category, value)
+clearSelections()
+buildRequest()
+validateSelections()
}
```

**Diagram sources**
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [types.ts](file://GiantsEye/lib/types.ts)

**Section sources**
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [types.ts](file://GiantsEye/lib/types.ts)

### Filter Metadata
Purpose: Define filter categories, types, validation rules, and UI hints. Provides a single source of truth for filter behavior and constraints.

Key responsibilities:
- Define filter categories and types
- Provide validation rules and constraints
- Support UI rendering hints

Implementation references:
- Metadata definitions: [filter-metadata.ts](file://GiantsEye/lib/filter-metadata.ts)

```mermaid
classDiagram
class FilterMetadata {
+categories : Category[]
+getCategory(id)
+validate(values, category)
}
```

**Diagram sources**
- [filter-metadata.ts](file://GiantsEye/lib/filter-metadata.ts)

**Section sources**
- [filter-metadata.ts](file://GiantsEye/lib/filter-metadata.ts)

### Filter Request Builder
Purpose: Translate user selections into a structured request suitable for backend processing. Ensures consistency and completeness of filter payloads.

Key responsibilities:
- Map selections to backend schema
- Apply defaults and constraints
- Serialize request for transport

Implementation references:
- Request builder: [filter-request.ts](file://GiantsEye/lib/filter-request.ts)

```mermaid
flowchart TD
Start(["Build Request"]) --> Collect["Collect Active Selections"]
Collect --> Map["Map to Schema Fields"]
Map --> ApplyDefaults["Apply Defaults and Constraints"]
ApplyDefaults --> Serialize["Serialize Payload"]
Serialize --> End(["Return Request"])
```

**Diagram sources**
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)

**Section sources**
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)

### Backend Filtering Services
Purpose: Apply filters to portfolio and workbook datasets. Integrates with schemas and services to produce filtered results.

Key responsibilities:
- Execute filtering logic
- Validate and transform inputs
- Coordinate with workbook cache and exporters

Implementation references:
- Core filtering: [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- Portfolio engine: [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- Schemas: [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py), [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py), [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

```mermaid
classDiagram
class PortfolioEngine {
+apply_filters(filters)
+process_portfolio()
+export_results()
}
class Filtering {
+filter_dataframe(df, criteria)
+merge_criteria(criterias)
}
PortfolioEngine --> Filtering : "uses"
```

**Diagram sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

**Section sources**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

### UI Components Supporting Filter Sections
Purpose: Provide reusable UI elements for filter labels, buttons, accordions, inputs, and checkboxes that integrate with the filter context.

Key components:
- Filter Label: Displays filter names and counts
- Button: Standardized action triggers
- Accordion: Collapsible sections for filter groups
- Input: Text-based filter inputs
- Checkbox: Boolean or multi-state toggles

Implementation references:
- Filter Label: [filter-label.tsx](file://GiantsEye/components/ui/filter-label.tsx)
- Button: [button.tsx](file://GiantsEye/components/ui/button.tsx)
- Accordion: [accordion.tsx](file://GiantsEye/components/ui/accordion.tsx)
- Input: [input.tsx](file://GiantsEye/components/ui/input.tsx)
- Checkbox: [checkbox.tsx](file://GiantsEye/components/ui/checkbox.tsx)

```mermaid
classDiagram
class FilterLabel {
+label : string
+count : number
}
class Button {
+onClick()
+disabled : boolean
}
class Accordion {
+open : boolean
+onToggle()
}
class Input {
+value : string
+onChange()
}
class Checkbox {
+checked : boolean
+onChange()
}
```

**Diagram sources**
- [filter-label.tsx](file://GiantsEye/components/ui/filter-label.tsx)
- [button.tsx](file://GiantsEye/components/ui/button.tsx)
- [accordion.tsx](file://GiantsEye/components/ui/accordion.tsx)
- [input.tsx](file://GiantsEye/components/ui/input.tsx)
- [checkbox.tsx](file://GiantsEye/components/ui/checkbox.tsx)

**Section sources**
- [filter-label.tsx](file://GiantsEye/components/ui/filter-label.tsx)
- [button.tsx](file://GiantsEye/components/ui/button.tsx)
- [accordion.tsx](file://GiantsEye/components/ui/accordion.tsx)
- [input.tsx](file://GiantsEye/components/ui/input.tsx)
- [checkbox.tsx](file://GiantsEye/components/ui/checkbox.tsx)

## Dependency Analysis
The filter architecture exhibits clear separation of concerns with explicit dependencies:

- Frontend components depend on FilterContext for state and on filter metadata for validation.
- FilterContext depends on filter metadata and request builder to construct backend requests.
- Backend services depend on schemas and filtering logic to process data.
- Exporters and caches depend on processed results for downstream operations.

```mermaid
graph LR
UI["UI Components"] --> Ctx["FilterContext"]
Ctx --> Meta["Filter Metadata"]
Ctx --> Req["Filter Request Builder"]
Req --> BE["Backend Services"]
BE --> Schemas["Schemas"]
BE --> Cache["Workbook Cache"]
BE --> Export["XLSX Exporter"]
```

**Diagram sources**
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [filter-metadata.ts](file://GiantsEye/lib/filter-metadata.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [filter-metadata.ts](file://GiantsEye/lib/filter-metadata.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Performance Considerations
- Minimize unnecessary re-renders by leveraging context updates efficiently and avoiding deep object mutations.
- Batch filter updates to reduce repeated backend calls; debounce rapid successive changes.
- Cache frequently accessed metadata and precomputed selections to avoid redundant computations.
- Optimize backend filtering by indexing and limiting result sets early in the pipeline.
- Use incremental updates for large datasets to improve responsiveness.

## Troubleshooting Guide
Common issues and resolutions:
- Invalid selections: Ensure selections conform to metadata constraints; validate before building requests.
- Empty results: Verify that allow/block filters are not mutually exclusive and that selections are not overly restrictive.
- Performance degradation: Reduce the number of active filters or increase debouncing intervals.
- Backend errors: Confirm filter request schema matches backend expectations and that required fields are populated.

References for debugging:
- Filter validation and constraints: [filter-metadata.ts](file://GiantsEye/lib/filter-metadata.ts)
- Request construction: [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- Backend filtering logic: [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- Backend schemas: [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

**Section sources**
- [filter-metadata.ts](file://GiantsEye/lib/filter-metadata.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

## Conclusion
The Filter Sections Modular Architecture provides a robust, scalable foundation for dynamic filtering in the portfolio builder. By separating concerns across frontend components, context management, metadata, and backend services, the system achieves maintainability, extensibility, and performance. Adhering to the established patterns ensures consistent behavior and simplifies future enhancements.