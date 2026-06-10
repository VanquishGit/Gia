# Business Logic Services

<cite>
**Referenced Files in This Document**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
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
This document details the business logic services that power the portfolio construction system. It explains the brand scoring methodology, ranking algorithms, filtering logic, and data transformation processes. It also covers metadata building, grouping strategies, and type coercion mechanisms, with practical implementation guidance for experienced developers.

## Project Structure
The portfolio construction system is implemented in the pcmEngine module. The core business logic resides under core/, while services orchestrate parsing, scoring, grouping, and exporting. Schemas define typed request/response contracts, and API routes expose endpoints for workbooks and portfolios.

```mermaid
graph TB
subgraph "API Layer"
RPort["routes_portfolios.py"]
RWb["routes_workbooks.py"]
end
subgraph "Services"
Parser["workbook_parser.py"]
Engine["portfolio_engine.py"]
Exporter["xlsx_exporter.py"]
Meta["metadata_builder.py"]
end
subgraph "Core Logic"
Brand["brand_scoring.py"]
Rank["ranking.py"]
Filter["filtering.py"]
Group["grouping.py"]
Coerce["type_coercion.py"]
MapCols["column_mapping.py"]
end
subgraph "Schemas"
Filters["filters.py"]
Portfolio["portfolio.py"]
Requests["requests.py"]
Workbook["workbook.py"]
end
RPort --> Engine
RWb --> Parser
Engine --> Brand
Engine --> Rank
Engine --> Filter
Engine --> Group
Engine --> Coerce
Engine --> Meta
Parser --> MapCols
Exporter --> Engine
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

## Core Components
- Brand Scoring: Computes brand-level scores from product-level metrics using configurable weights and normalization.
- Ranking: Produces ordered lists of brands/products based on score and optional constraints.
- Filtering: Applies multi-dimensional filters to product/brand datasets.
- Grouping: Aggregates data by brand/product attributes for downstream scoring and reporting.
- Type Coercion: Transforms raw input values into expected types for consistent processing.
- Metadata Builder: Constructs enriched metadata for products/brands from parsed inputs.
- Column Mapping: Aligns input columns to canonical schema fields.
- Portfolio Engine: Orchestrates parsing, transformation, scoring, grouping, filtering, ranking, and export.

**Section sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)

## Architecture Overview
The system follows a layered architecture:
- API layer exposes endpoints for workbook ingestion and portfolio retrieval.
- Service layer encapsulates orchestration and domain workflows.
- Core logic implements scoring, ranking, filtering, grouping, and type coercion.
- Schema layer enforces typed contracts for inputs and outputs.
- Export service produces standardized outputs (e.g., Excel).

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_portfolios.py"
participant Engine as "portfolio_engine.py"
participant CoreBrand as "brand_scoring.py"
participant CoreRank as "ranking.py"
participant CoreFilter as "filtering.py"
participant CoreGroup as "grouping.py"
participant CoreCoerce as "type_coercion.py"
participant Meta as "metadata_builder.py"
participant Export as "xlsx_exporter.py"
Client->>API : "POST /portfolios/build"
API->>Engine : "BuildPortfolioRequest"
Engine->>CoreCoerce : "coerce_dataframe()"
CoreCoerce-->>Engine : "typed_df"
Engine->>Meta : "build_metadata(typed_df)"
Meta-->>Engine : "metadata_df"
Engine->>CoreGroup : "group_by_attributes(metadata_df)"
CoreGroup-->>Engine : "grouped_df"
Engine->>CoreBrand : "score_brands(grouped_df)"
CoreBrand-->>Engine : "scores_df"
Engine->>CoreRank : "rank_brands(scores_df)"
CoreRank-->>Engine : "ranked_df"
Engine->>CoreFilter : "apply_filters(ranked_df)"
CoreFilter-->>Engine : "filtered_df"
Engine->>Export : "export_to_excel(filtered_df)"
Export-->>API : "download_url"
API-->>Client : "PortfolioResponse"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Detailed Component Analysis

### Brand Scoring Methodology
Brand scoring aggregates product-level KPIs into brand-level metrics. The process:
- Normalizes individual product metrics to a common scale.
- Applies configurable weights per metric.
- Aggregates by brand to produce composite brand scores.
- Supports min/max bounds and missing value handling.

```mermaid
flowchart TD
Start(["Start"]) --> Load["Load product metrics"]
Load --> Normalize["Normalize metrics"]
Normalize --> Weight["Apply metric weights"]
Weight --> Aggregate["Aggregate by brand"]
Aggregate --> Bounds["Clip to min/max bounds"]
Bounds --> Score(["Brand Scores"])
Score --> End(["End"])
```

**Diagram sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)

**Section sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)

### Ranking Algorithms
Ranking orders brands/products by score with optional constraints:
- Sort by descending score.
- Stable ordering for ties.
- Optional filters applied prior to ranking.
- Supports top-N selection and threshold-based cutoffs.

```mermaid
flowchart TD
A(["Input DataFrame"]) --> B["Apply filters (optional)"]
B --> C["Compute score (if needed)"]
C --> D["Sort by score desc"]
D --> E{"Ties exist?"}
E --> |Yes| F["Stable sort by secondary keys"]
E --> |No| G["Proceed"]
F --> H["Select top-N or threshold"]
G --> H
H --> I(["Ranked Output"])
```

**Diagram sources**
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

**Section sources**
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

### Filtering Logic
Filters operate on typed datasets with support for:
- Multi-value inclusion/exclusion.
- Numeric range filtering.
- String pattern matching.
- Composite logical expressions (AND/OR).
- Null-handling strategies.

```mermaid
flowchart TD
In(["Input Rows"]) --> TypeCheck["Type-check filters"]
TypeCheck --> Apply["Apply inclusion/exclusion"]
Apply --> Range["Apply numeric ranges"]
Range --> Pattern["Apply string patterns"]
Pattern --> Compose["Compose composite conditions"]
Compose --> Out(["Filtered Rows"])
```

**Diagram sources**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

**Section sources**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

### Grouping Strategies
Aggregation groups data by brand/product attributes:
- Single and multi-level grouping.
- Summation, averaging, and concatenation strategies per column.
- Roll-up to parent categories.
- Preservation of metadata during aggregation.

```mermaid
flowchart TD
A(["Input DataFrame"]) --> B["Select group-by columns"]
B --> C["Define aggregation rules"]
C --> D["Perform aggregation"]
D --> E["Attach metadata"]
E --> F(["Grouped DataFrame"])
```

**Diagram sources**
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)

**Section sources**
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)

### Type Coercion Mechanisms
Ensures consistent internal representation:
- Validates and converts strings to numerics, booleans, dates.
- Applies default values for missing entries.
- Logs coercion warnings for suspicious conversions.
- Preserves original values for audit trails.

```mermaid
flowchart TD
A(["Raw DataFrame"]) --> B["Inspect column types"]
B --> C{"Needs coercion?"}
C --> |Yes| D["Convert to target type"]
C --> |No| E["Keep as-is"]
D --> F["Fill missing with defaults"]
E --> F
F --> G(["Typed DataFrame"])
```

**Diagram sources**
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)

**Section sources**
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)

### Metadata Building
Enriches datasets with derived attributes:
- Infers categories and hierarchies from product identifiers.
- Derives computed fields (e.g., ratios, flags).
- Merges external reference data.
- Ensures consistent naming and taxonomy alignment.

```mermaid
flowchart TD
A(["Base DataFrame"]) --> B["Infer categories"]
B --> C["Derive computed fields"]
C --> D["Merge reference data"]
D --> E(["Metadata-enhanced DataFrame"])
```

**Diagram sources**
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)

**Section sources**
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)

### Column Mapping
Aligns input schemas to canonical fields:
- Maps user-defined column names to internal keys.
- Handles partial mappings with defaults.
- Validates required columns and reports missing fields.

```mermaid
flowchart TD
A(["User Columns"]) --> B["Match to canonical keys"]
B --> C{"Missing required?"}
C --> |Yes| D["Report errors"]
C --> |No| E(["Mapped DataFrame"])
```

**Diagram sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)

**Section sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)

### Portfolio Engine Orchestration
Coordinates the end-to-end pipeline:
- Parses workbook inputs.
- Applies type coercion and column mapping.
- Builds metadata and groups data.
- Executes scoring, ranking, and filtering.
- Exports results to Excel.

```mermaid
sequenceDiagram
participant Parser as "workbook_parser.py"
participant Engine as "portfolio_engine.py"
participant Coerce as "type_coercion.py"
participant Map as "column_mapping.py"
participant Meta as "metadata_builder.py"
participant Group as "grouping.py"
participant Brand as "brand_scoring.py"
participant Rank as "ranking.py"
participant Filter as "filtering.py"
participant Export as "xlsx_exporter.py"
Parser->>Engine : "ParsedWorkbook"
Engine->>Map : "map_columns()"
Map-->>Engine : "mapped_df"
Engine->>Coerce : "coerce_dataframe()"
Coerce-->>Engine : "typed_df"
Engine->>Meta : "build_metadata()"
Meta-->>Engine : "metadata_df"
Engine->>Group : "group_by_attributes()"
Group-->>Engine : "grouped_df"
Engine->>Brand : "score_brands()"
Brand-->>Engine : "scores_df"
Engine->>Rank : "rank_brands()"
Rank-->>Engine : "ranked_df"
Engine->>Filter : "apply_filters()"
Filter-->>Engine : "filtered_df"
Engine->>Export : "export_to_excel()"
Export-->>Engine : "result_url"
```

**Diagram sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Dependency Analysis
Key dependencies and coupling:
- Services depend on core logic modules for transformations.
- Schemas enforce contracts between API, services, and core modules.
- Export depends on the final ranked and filtered dataset.
- Minimal coupling via clearly defined interfaces.

```mermaid
graph LR
API["routes_portfolios.py"] --> Engine["portfolio_engine.py"]
API --> Parser["workbook_parser.py"]
Engine --> Brand["brand_scoring.py"]
Engine --> Rank["ranking.py"]
Engine --> Filter["filtering.py"]
Engine --> Group["grouping.py"]
Engine --> Coerce["type_coercion.py"]
Engine --> Meta["metadata_builder.py"]
Parser --> Map["column_mapping.py"]
Export["xlsx_exporter.py"] --> Engine
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Performance Considerations
- Prefer vectorized operations in pandas/numpy for large datasets.
- Cache intermediate results (e.g., grouped aggregations) to avoid recomputation.
- Use categorical dtypes for repeated string attributes to reduce memory.
- Batch export operations to minimize I/O overhead.
- Index frequently filtered columns to accelerate query performance.
- Limit in-memory operations by streaming or chunking where feasible.
- Profile sorting and ranking steps; consider approximate methods for very large datasets.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Type coercion failures: Verify input formats and add explicit conversion rules; log problematic rows for remediation.
- Missing required columns: Ensure column mapping includes all required fields; validate early in the pipeline.
- Empty outputs after filtering: Review filter thresholds and operator precedence; confirm data presence.
- Inconsistent rankings: Confirm tie-breaking criteria and stable sort behavior; normalize scores consistently.
- Export errors: Validate final dataframe shape and column names; check write permissions and file locks.

**Section sources**
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

## Conclusion
The portfolio construction system integrates robust core logic for scoring, ranking, filtering, grouping, and type coercion with a clean service layer and typed schemas. By following the documented patterns and performance recommendations, teams can maintain correctness, scalability, and reliability across diverse datasets and use cases.

[No sources needed since this section summarizes without analyzing specific files]