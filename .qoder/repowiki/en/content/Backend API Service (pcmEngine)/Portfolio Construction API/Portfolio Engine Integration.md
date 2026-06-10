# Portfolio Engine Integration

<cite>
**Referenced Files in This Document**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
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
This document explains how the API integrates with the portfolio engine to process workbooks, apply constraints, and produce portfolio results. It focuses on the request lifecycle from HTTP endpoints to the portfolio engine, detailing parameter passing, data transformation, validation, error propagation, and state/caching behavior. It also clarifies how preview and build modes are handled conceptually within the engine’s processing pipeline.

## Project Structure
The portfolio engine resides in the Python backend service under pcmEngine/src/pcm_engine. The API layer exposes endpoints for portfolio operations, while the services and core modules implement the business logic for workbook ingestion, constraint application, and result generation.

```mermaid
graph TB
subgraph "API Layer"
RPort["routes_portfolios.py"]
end
subgraph "Services"
PE["portfolio_engine.py"]
WC["workbook_cache.py"]
WP["workbook_parser.py"]
XLSX["xlsx_exporter.py"]
end
subgraph "Core Processing"
BS["brand_scoring.py"]
FILT["filtering.py"]
GRP["grouping.py"]
RNK["ranking.py"]
TC["type_coercion.py"]
end
subgraph "Schemas"
POR["portfolio.py"]
REQ["requests.py"]
end
RPort --> PE
PE --> WC
PE --> WP
PE --> BS
PE --> FILT
PE --> GRP
PE --> RNK
PE --> TC
PE --> XLSX
RPort --> REQ
PE --> POR
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

## Core Components
- API Routes: Expose endpoints for portfolio operations and delegate to the portfolio engine service.
- Portfolio Engine: Orchestrates workbook ingestion, parsing, constraint application, scoring, grouping, ranking, and result generation.
- Schemas: Define request/response structures for portfolios and validation rules.
- Services: Provide specialized capabilities such as workbook caching, parsing, and exporting.
- Core Modules: Implement domain-specific transformations (scoring, filtering, grouping, ranking, type coercion).

Key integration points:
- Parameter passing from API to engine via validated request schemas.
- Data transformation through parser and core modules.
- Response construction using portfolio schemas and exporters.

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

## Architecture Overview
The API layer receives requests, validates them against schemas, and invokes the portfolio engine. The engine coordinates workbook caching and parsing, applies constraints and transformations, and produces portfolio results. Exporters handle serialization for responses.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_portfolios.py"
participant Engine as "portfolio_engine.py"
participant Cache as "workbook_cache.py"
participant Parser as "workbook_parser.py"
participant Core as "core modules"
participant Export as "xlsx_exporter.py"
Client->>API : "POST /portfolios/build"
API->>API : "Validate request schema"
API->>Engine : "build_portfolios(params)"
Engine->>Cache : "Get workbook by ID"
Cache-->>Engine : "Workbook data or cache miss"
Engine->>Parser : "Parse workbook"
Parser-->>Engine : "Parsed dataset"
Engine->>Core : "Apply constraints, scoring, grouping, ranking"
Core-->>Engine : "Processed portfolio results"
Engine->>Export : "Serialize results"
Export-->>Engine : "Export payload"
Engine-->>API : "Portfolio response"
API-->>Client : "HTTP 200/201 with results"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Detailed Component Analysis

### API Integration with Portfolio Engine
- Endpoint exposure: The portfolio routes module defines endpoints for building portfolios and likely supports preview mode semantics.
- Request validation: Requests are validated against schema definitions before being passed to the engine.
- Parameter forwarding: The engine receives structured parameters derived from the validated request, including workbook identifiers, constraints, and mode flags.
- Response handling: Results are serialized and returned as portfolio responses.

```mermaid
flowchart TD
Start(["API receives request"]) --> Validate["Validate request schema"]
Validate --> Valid{"Valid?"}
Valid --> |No| ErrorResp["Return validation error"]
Valid --> |Yes| CallEngine["Call build_portfolios(params)"]
CallEngine --> EngineResp["Engine returns portfolio results"]
EngineResp --> Serialize["Serialize response"]
Serialize --> End(["HTTP response"])
ErrorResp --> End
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

### Portfolio Engine Orchestration
- Responsibilities:
  - Retrieve workbook from cache or parse new workbook data.
  - Apply constraints and transformations (filtering, scoring, grouping, ranking).
  - Produce portfolio results aligned with schema definitions.
  - Manage state and caching during processing.
- Preview vs Build:
  - Preview mode typically computes results without persisting changes.
  - Build mode persists computed results and updates state accordingly.
- State and caching:
  - Workbook cache stores parsed workbooks to avoid repeated parsing.
  - Engine maintains internal state for intermediate results and progress tracking.

```mermaid
classDiagram
class PortfolioEngine {
+build_portfolios(params) PortfolioResponse
-apply_constraints(data) DataFrame
-process_scoring(data) DataFrame
-process_grouping(data) DataFrame
-process_ranking(data) DataFrame
-persist_results(results) void
}
class WorkbookCache {
+get(workbook_id) WorkbookData
+put(workbook_id, data) void
}
class WorkbookParser {
+parse(file_data) DataFrame
}
class BrandScoring {
+score(data) DataFrame
}
class Filtering {
+filter(data, criteria) DataFrame
}
class Grouping {
+group(data, by) DataFrame
}
class Ranking {
+rank(data, by) DataFrame
}
class XLSXExporter {
+export(portfolio_results) bytes
}
PortfolioEngine --> WorkbookCache : "uses"
PortfolioEngine --> WorkbookParser : "uses"
PortfolioEngine --> BrandScoring : "uses"
PortfolioEngine --> Filtering : "uses"
PortfolioEngine --> Grouping : "uses"
PortfolioEngine --> Ranking : "uses"
PortfolioEngine --> XLSXExporter : "uses"
```

**Diagram sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

### Data Transformation Pipeline
- Type coercion ensures consistent data types for downstream operations.
- Filtering applies user-defined constraints to reduce datasets.
- Brand scoring computes metrics per brand or entity.
- Grouping aggregates data by specified dimensions.
- Ranking orders results according to defined criteria.

```mermaid
flowchart TD
Parse["WorkbookParser.parse()"] --> Coerce["TypeCoercion"]
Coerce --> Filter["Filtering"]
Filter --> Score["BrandScoring"]
Score --> Group["Grouping"]
Group --> Rank["Ranking"]
Rank --> Output["Portfolio Results"]
```

**Diagram sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

**Section sources**
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

### Response Construction and Export
- Portfolio schemas define the structure of results returned to clients.
- Exporters serialize results into appropriate formats for download or inline responses.

```mermaid
sequenceDiagram
participant Engine as "PortfolioEngine"
participant Schema as "Portfolio Schema"
participant Export as "XLSXExporter"
participant Client as "Client"
Engine->>Schema : "Construct portfolio response"
Schema-->>Engine : "Validated response model"
Engine->>Export : "Export portfolio results"
Export-->>Engine : "Serialized payload"
Engine-->>Client : "HTTP response with results"
```

**Diagram sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Dependency Analysis
The API depends on the portfolio engine, which in turn depends on services and core modules. Schemas provide validation contracts across boundaries.

```mermaid
graph LR
API["routes_portfolios.py"] --> Engine["portfolio_engine.py"]
Engine --> Cache["workbook_cache.py"]
Engine --> Parser["workbook_parser.py"]
Engine --> CoreBS["brand_scoring.py"]
Engine --> CoreFilt["filtering.py"]
Engine --> CoreGrp["grouping.py"]
Engine --> CoreRnk["ranking.py"]
Engine --> Export["xlsx_exporter.py"]
API --> Req["requests.py"]
Engine --> Port["portfolio.py"]
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

## Performance Considerations
- Caching: Reuse parsed workbooks from cache to minimize parsing overhead.
- Streaming: For large workbooks, consider chunked processing and incremental writes.
- Parallelization: Apply transformations in stages that can be parallelized where safe.
- Validation: Early validation reduces unnecessary computation in the engine.
- Export optimization: Compress or stream export payloads for large result sets.

## Troubleshooting Guide
Common issues and resolutions:
- Validation errors: Ensure request payloads conform to schema definitions.
- Missing workbook: Verify workbook ID exists in cache or was uploaded successfully.
- Constraint conflicts: Review filtering and grouping criteria for logical consistency.
- Export failures: Confirm exporter configuration and permissions for writing files.
- Test coverage: Use existing tests to validate endpoint behavior and engine integration.

**Section sources**
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)

## Conclusion
The portfolio engine integrates tightly with the API layer to transform workbook data into actionable portfolio results. By validating inputs, orchestrating core transformations, and managing state and caching, the system delivers robust and efficient portfolio processing. Clear separation of concerns across schemas, services, and core modules enables maintainability and extensibility.