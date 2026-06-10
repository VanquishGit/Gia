# Metadata Builder Service

<cite>
**Referenced Files in This Document**
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [main.py](file://pcmEngine/src/pcm_engine/main.py)
- [config.py](file://pcmEngine/src/pcm_engine/config.py)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
- [api.md](file://pcmEngine/docs/api.md)
- [testing.md](file://pcmEngine/docs/testing.md)
- [README.md](file://pcmEngine/README.md)
- [TODO_PHASE3_WORK.md](file://pcmEngine/TODO_PHASE3_WORK.md)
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
This document describes the Metadata Builder Service responsible for constructing comprehensive product metadata from raw data sources within the PCM Engine ecosystem. It explains extraction processes, enrichment strategies, quality control mechanisms, and the metadata schema. It also covers attribute definitions, relationship mappings, custom attribute development, integration with external data sources, performance optimization for large-scale processing, and error handling for incomplete or inconsistent data.

## Project Structure
The Metadata Builder Service resides in the PCM Engine Python package under the services module. It integrates with core processing modules (column mapping, type coercion, filtering, grouping, ranking, brand scoring), schemas for typed requests and responses, and API routes that expose workbook and portfolio operations.

```mermaid
graph TB
subgraph "PCM Engine Services"
MB["metadata_builder.py"]
PE["portfolio_engine.py"]
WC["workbook_cache.py"]
WP["workbook_parser.py"]
XE["xlsx_exporter.py"]
end
subgraph "Core Modules"
CM["column_mapping.py"]
TC["type_coercion.py"]
FL["filtering.py"]
GR["grouping.py"]
RK["ranking.py"]
BS["brand_scoring.py"]
end
subgraph "Schemas"
PR["portfolio.py"]
WR["workbook.py"]
RS["requests.py"]
EN["enums.py"]
end
subgraph "API"
RW["routes_workbooks.py"]
RP["routes_portfolios.py"]
MAIN["main.py"]
CFG["config.py"]
end
MB --> CM
MB --> TC
MB --> FL
MB --> GR
MB --> RK
MB --> BS
RW --> MB
RP --> MB
MAIN --> RW
MAIN --> RP
CFG --> MAIN
```

**Diagram sources**
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [main.py](file://pcmEngine/src/pcm_engine/main.py)
- [config.py](file://pcmEngine/src/pcm_engine/config.py)

**Section sources**
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
- [README.md](file://pcmEngine/README.md)

## Core Components
- Metadata Builder Service: Orchestrates extraction, enrichment, and quality control to produce standardized product metadata.
- Core Processing Modules: Provide column mapping, type coercion, filtering, grouping, ranking, and brand scoring capabilities.
- Schemas: Define typed request/response structures and enumerations for consistent data contracts.
- API Routes: Expose endpoints for workbook ingestion and portfolio operations that trigger metadata building.
- Configuration: Centralized settings for runtime behavior and environment-specific tuning.

Key responsibilities:
- Transform raw inputs into structured metadata using column mappings and type coercion.
- Enrich metadata via filtering, grouping, ranking, and brand scoring.
- Validate and normalize attributes to ensure quality and consistency.
- Integrate with external data sources and caches for performance and completeness.

**Section sources**
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)

## Architecture Overview
The Metadata Builder Service sits at the center of the pipeline, receiving workbook data through API routes, applying core transformations, and emitting enriched metadata consumed by downstream components such as portfolio engines and exporters.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_workbooks.py"
participant MB as "metadata_builder.py"
participant Core as "core modules"
participant Cache as "workbook_cache.py"
Client->>API : "POST /workbooks/import"
API->>MB : "build_metadata(workbook_payload)"
MB->>Core : "apply column_mapping()"
Core-->>MB : "mapped_columns"
MB->>Core : "apply type_coercion()"
Core-->>MB : "coerced_types"
MB->>Core : "apply filtering()"
Core-->>MB : "filtered_rows"
MB->>Core : "apply grouping()"
Core-->>MB : "grouped_data"
MB->>Core : "apply ranking()"
Core-->>MB : "ranked_data"
MB->>Core : "apply brand_scoring()"
Core-->>MB : "scored_data"
MB->>Cache : "store processed workbook"
Cache-->>MB : "ack"
MB-->>API : "enriched metadata"
API-->>Client : "201 Created / 200 OK"
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

## Detailed Component Analysis

### Metadata Builder Service
The Metadata Builder Service coordinates the end-to-end process of transforming raw data into enriched, standardized product metadata. It integrates with core modules for mapping, coercion, filtering, grouping, ranking, and scoring, and interacts with workbook caching for persistence and retrieval.

Key responsibilities:
- Extract raw workbook data from API payloads.
- Apply column mapping to align raw fields to canonical metadata attributes.
- Coerce types to ensure consistent data types across the dataset.
- Filter out invalid or incomplete rows.
- Group products by relevant dimensions for aggregation.
- Rank products within groups.
- Score brands for quality signals.
- Persist processed workbooks and return enriched metadata.

```mermaid
flowchart TD
Start(["Start build_metadata"]) --> Load["Load workbook payload"]
Load --> MapCols["Apply column mapping"]
MapCols --> CoerceTypes["Coerce types"]
CoerceTypes --> ValidateRows{"Validate rows"}
ValidateRows --> |Invalid| DropRow["Drop row"]
ValidateRows --> |Valid| Continue["Continue"]
DropRow --> NextRow["Next row"]
Continue --> FilterStep["Filter rows"]
FilterStep --> GroupStep["Group by dimensions"]
GroupStep --> RankStep["Rank within groups"]
RankStep --> ScoreStep["Brand scoring"]
ScoreStep --> CacheStore["Store in cache"]
CacheStore --> Output["Return enriched metadata"]
NextRow --> ValidateRows
```

**Diagram sources**
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

**Section sources**
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)

### Metadata Schema and Attribute Definitions
The metadata schema defines the structure and semantics of product metadata. It includes:
- Product identifiers (e.g., ASIN, SKU).
- Brand and category attributes.
- Pricing and availability fields.
- Dimensions and attributes for filtering and grouping.
- Enumerations for categorical fields (e.g., statuses, categories).

Attribute definitions:
- Canonical names for each attribute derived from column mapping.
- Required vs optional flags per attribute.
- Allowed value sets for enumerated attributes.
- Data type constraints enforced by type coercion.

Relationship mappings:
- Hierarchical relationships between categories and brands.
- Product-to-brand associations.
- Aggregation relationships for grouping and ranking.

```mermaid
erDiagram
PRODUCT {
string asin
string sku
string brand_name
float price
boolean in_stock
string category
string subcategory
}
BRAND {
string brand_name
string country_origin
enum brand_status
}
CATEGORY {
string category
string subcategory
string department
}
PRODUCT }o--|| BRAND : "belongs_to"
PRODUCT }o--|| CATEGORY : "classified_as"
```

**Diagram sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

**Section sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

### Extraction and Enrichment Strategies
Extraction:
- Column mapping transforms raw workbook columns into canonical metadata attributes.
- Type coercion ensures consistent data types for numeric, date, and categorical fields.

Enrichment:
- Filtering removes invalid or missing critical fields.
- Grouping aggregates products by brand and category for downstream analysis.
- Ranking assigns scores within groups to prioritize products.
- Brand scoring incorporates quality signals (e.g., sales velocity, stock health).

Quality control:
- Validation checks enforce required attributes and acceptable value ranges.
- Normalization standardizes text fields and categorical values.
- Deduplication and reconciliation resolve inconsistencies across sources.

**Section sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)

### Custom Attribute Development
To add new attributes:
- Extend the metadata schema with new fields in the workbook and portfolio schemas.
- Add mapping rules in column mapping to derive the new attribute from raw columns.
- Define type coercion rules for the new attribute.
- Incorporate validation and normalization logic.
- Update enrichment steps to compute derived metrics if needed.
- Add tests to verify behavior across scenarios.

Integration with external data sources:
- Fetch external datasets (e.g., pricing, inventory) and join on product identifiers.
- Cache external data to reduce latency and improve throughput.
- Apply incremental updates to avoid reprocessing unchanged records.

**Section sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [TODO_PHASE3_WORK.md](file://pcmEngine/TODO_PHASE3_WORK.md)

### API Workflows
Endpoints:
- Import workbook: Accepts raw workbook payload, triggers metadata building, and returns enriched metadata.
- Portfolio operations: Use built metadata to compute portfolios and rankings.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_portfolios.py"
participant MB as "metadata_builder.py"
participant Core as "core modules"
Client->>API : "GET /portfolios/{id}"
API->>MB : "retrieve metadata for portfolio"
MB->>Core : "apply grouping/ranking"
Core-->>MB : "aggregated results"
MB-->>API : "portfolio metadata"
API-->>Client : "Portfolio JSON"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

## Dependency Analysis
The Metadata Builder Service depends on core modules for data transformation and on schemas for typed contracts. API routes depend on the service to fulfill requests. Configuration controls runtime behavior.

```mermaid
graph LR
MB["metadata_builder.py"] --> CM["column_mapping.py"]
MB --> TC["type_coercion.py"]
MB --> FL["filtering.py"]
MB --> GR["grouping.py"]
MB --> RK["ranking.py"]
MB --> BS["brand_scoring.py"]
RW["routes_workbooks.py"] --> MB
RP["routes_portfolios.py"] --> MB
MB --> WR["workbook.py"]
MB --> PR["portfolio.py"]
MB --> EN["enums.py"]
MAIN["main.py"] --> RW
MAIN --> RP
CFG["config.py"] --> MAIN
```

**Diagram sources**
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [main.py](file://pcmEngine/src/pcm_engine/main.py)
- [config.py](file://pcmEngine/src/pcm_engine/config.py)

**Section sources**
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [main.py](file://pcmEngine/src/pcm_engine/main.py)
- [config.py](file://pcmEngine/src/pcm_engine/config.py)

## Performance Considerations
- Batch processing: Process workbooks in batches to amortize overhead and improve throughput.
- Caching: Store intermediate results and processed workbooks to avoid recomputation.
- Parallelization: Distribute independent transformations across threads or processes.
- Memory management: Stream large datasets and release resources promptly.
- Indexing: Maintain indices on frequently filtered or grouped attributes.
- Incremental updates: Only process changed rows to minimize workload.
- Compression: Compress cached artifacts to reduce storage and I/O costs.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing or unmapped columns: Verify column mapping rules and ensure raw data includes required fields.
- Type coercion errors: Confirm data types and add explicit coercion rules for ambiguous fields.
- Incomplete or inconsistent data: Implement robust validation and normalization; drop or flag invalid rows.
- Performance bottlenecks: Profile slow stages (filtering, grouping, ranking) and optimize queries or algorithms.
- Cache misses: Ensure cache keys match input signatures and refresh policies are appropriate.
- API errors: Check request schemas and response handling; log payloads for debugging.

**Section sources**
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [testing.md](file://pcmEngine/docs/testing.md)

## Conclusion
The Metadata Builder Service provides a robust framework for extracting, enriching, and validating product metadata from raw sources. By leveraging column mapping, type coercion, filtering, grouping, ranking, and brand scoring, it produces high-quality, standardized metadata suitable for portfolio construction and analytics. Proper configuration, caching, and incremental processing enable scalable operation, while strict validation and error handling ensure reliability.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Reference Overview
- Workbooks: Import and manage workbook data; triggers metadata building.
- Portfolios: Compute and return portfolio metadata using enriched product data.

**Section sources**
- [api.md](file://pcmEngine/docs/api.md)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)