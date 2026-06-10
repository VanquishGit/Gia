# Backend API Service (pcmEngine)

<cite>
**Referenced Files in This Document**
- [main.py](file://pcmEngine/src/pcm_engine/main.py)
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pyproject.toml](file://pcmEngine/pyproject.toml)
- [api.md](file://pcmEngine/docs/api.md)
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
This document describes the backend API service for the pcmEngine FastAPI application. It explains the RESTful API architecture, endpoint organization, and request/response handling patterns. It documents the workbook management system, portfolio construction engine, and export functionality. It also covers data models, validation schemas, and business logic implementation, and provides practical examples, error handling strategies, and integration patterns suitable for both beginners and experienced developers.

## Project Structure
The pcmEngine backend is organized around a FastAPI application with modular routers, Pydantic schemas for validation, and service modules implementing core business logic. Configuration is managed via environment-backed settings. The application exposes a versioned API under /api/v1 and integrates workbook parsing, portfolio building, and XLSX export.

```mermaid
graph TB
subgraph "FastAPI Application"
M["main.py<br/>App factory & routers"]
CFG["config.py<br/>Settings"]
end
subgraph "API Routers"
RH["routes_health.py"]
RW["routes_workbooks.py"]
RP["routes_portfolios.py"]
end
subgraph "Schemas"
SW["schemas/workbook.py"]
SP["schemas/portfolio.py"]
SR["schemas/requests.py"]
SF["schemas/filters.py"]
end
subgraph "Services"
WCP["services/workbook_cache.py"]
WPP["services/workbook_parser.py"]
PE["services/portfolio_engine.py"]
XE["services/xlsx_exporter.py"]
end
M --> RH
M --> RW
M --> RP
M --> CFG
RW --> WPP
RW --> WCP
RP --> PE
RP --> XE
RP --> WCP
PE --> SW
PE --> SP
PE --> SF
RW --> SW
RP --> SR
RP --> SP
```

**Diagram sources**
- [main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [routes_health.py:8-21](file://pcmEngine/src/pcm_engine/api/routes_health.py#L8-L21)
- [routes_workbooks.py:16-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L16-L94)
- [routes_portfolios.py:13-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L13-L87)
- [workbook.py:11-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L11-L102)
- [portfolio.py:12-114](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L12-L114)
- [requests.py:6-16](file://pcmEngine/src/pcm_engine/schemas/requests.py#L6-L16)
- [filters.py:38-59](file://pcmEngine/src/pcm_engine/schemas/filters.py#L38-L59)
- [workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [xlsx_exporter.py:396-415](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py#L396-L415)

**Section sources**
- [main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [pyproject.toml:10-20](file://pcmEngine/pyproject.toml#L10-L20)

## Core Components
- Application factory and lifecycle: Creates the FastAPI app, registers CORS middleware, and mounts routers under /api/v1.
- Health endpoint: Returns service status, version, and runtime configuration hints.
- Workbook endpoints: Inspect and parse uploaded XLSX files, detecting sheets and extracting product/brand data, caching parsed workbooks.
- Portfolio endpoints: Preview, build, and export portfolio selections based on workbook data and user-specified filters and construction parameters.
- Schemas: Strongly typed request/response models and validation rules for workbook data, portfolio requests, filters, and export requests.
- Services: Parsing, caching, portfolio construction, and XLSX export.

**Section sources**
- [main.py:15-58](file://pcmEngine/src/pcm_engine/main.py#L15-L58)
- [routes_health.py:11-21](file://pcmEngine/src/pcm_engine/api/routes_health.py#L11-L21)
- [routes_workbooks.py:19-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L94)
- [routes_portfolios.py:27-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L87)
- [workbook.py:11-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L11-L102)
- [portfolio.py:12-114](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L12-L114)
- [requests.py:6-16](file://pcmEngine/src/pcm_engine/schemas/requests.py#L6-L16)
- [filters.py:38-59](file://pcmEngine/src/pcm_engine/schemas/filters.py#L38-L59)
- [workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [xlsx_exporter.py:396-415](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py#L396-L415)

## Architecture Overview
The API follows a layered architecture:
- Entry points: FastAPI routers define endpoints and bind request/response models.
- Validation: Pydantic models enforce schema correctness and constraints.
- Business logic: Services encapsulate workbook parsing, portfolio construction, and export.
- Persistence: An in-memory cache stores parsed workbooks with TTL and eviction policies.
- Integration: OpenPyXL reads XLSX; XlsxWriter writes styled spreadsheets.

```mermaid
sequenceDiagram
participant C as "Client"
participant API as "FastAPI App"
participant RW as "Workbooks Router"
participant WPP as "Workbook Parser"
participant WCP as "Workbook Cache"
C->>API : "POST /api/v1/workbooks/parse (multipart)"
API->>RW : "Dispatch to parse handler"
RW->>WPP : "parse_workbook_from_xlsx_bytes(filename, bytes)"
WPP-->>RW : "ParsedWorkbook"
RW->>WCP : "cache.put(parsed)"
RW-->>C : "ParseWorkbookResponse"
```

**Diagram sources**
- [routes_workbooks.py:65-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L94)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [workbook_cache.py:33-41](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L33-L41)

**Section sources**
- [main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [routes_workbooks.py:19-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L94)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)

## Detailed Component Analysis

### RESTful API Endpoints
- Health: GET /api/v1/health returns service status and configuration hints.
- Workbooks:
  - POST /api/v1/workbooks/inspect: Lightweight inspection returning sheet metadata and warnings.
  - POST /api/v1/workbooks/parse: Full parse and cache; returns workbook summary.
- Portfolios:
  - POST /api/v1/portfolios/preview: Preview with truncated diagnostics.
  - POST /api/v1/portfolios/build: Build portfolio selections.
  - POST /api/v1/portfolios/export: Export to XLSX.

```mermaid
sequenceDiagram
participant C as "Client"
participant API as "FastAPI App"
participant RP as "Portfolios Router"
participant PE as "Portfolio Engine"
participant WCP as "Workbook Cache"
participant XE as "XLSX Exporter"
C->>API : "POST /api/v1/portfolios/export (JSON)"
API->>RP : "Dispatch to export handler"
RP->>WCP : "get(workbook_id)"
WCP-->>RP : "ParsedWorkbook"
RP->>PE : "build_portfolios(..., preview=False)"
PE-->>RP : "BuildResponse"
RP->>XE : "export_portfolios_to_xlsx_bytes(build_response, filename)"
XE-->>RP : "bytes"
RP-->>C : "200 OK with XLSX attachment"
```

**Diagram sources**
- [routes_portfolios.py:61-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L61-L87)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [xlsx_exporter.py:396-415](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py#L396-L415)
- [workbook_cache.py:43-54](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L43-L54)

**Section sources**
- [api.md:13-168](file://pcmEngine/docs/api.md#L13-L168)
- [routes_health.py:11-21](file://pcmEngine/src/pcm_engine/api/routes_health.py#L11-L21)
- [routes_workbooks.py:19-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L94)
- [routes_portfolios.py:27-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L87)

### Data Models and Validation
- Workbook models: Sheet info, inspection results, parsed workbook, ranked product, brand analysis row, numeric metadata, and response models.
- Portfolio models: Portfolio configuration, construction parameters, filter sets, diagnostic entries, selected items, summaries, and build/preview responses.
- Requests: Build, preview, and export requests extend a workbook-bound base request.
- Filters: Parameter ranges, text search, and canonical filter set with validation.

```mermaid
classDiagram
class WorkbookSheetInfo {
+string name
+int header_row
+int row_count
+string[] columns
}
class WorkbookInspection {
+string filename
+string workbook_version
+WorkbookSheetInfo[] sheets
+string ranked_products_sheet
+string brand_analysis_sheet
+string[] warnings
}
class RankedProduct {
+string asin
+string title
+string brand
+string category
+float final_score
+float monthly_sales
+float est_revenue
+float bb_price
+dict metrics
+int row_number
}
class BrandAnalysisRow {
+string brand
+string primary_category
+dict metrics
}
class ParsedWorkbook {
+string workbook_id
+string filename
+RankedProduct[] products
+BrandAnalysisRow[] brands
+list numeric_columns
+dict option_fields
+list warnings
}
class PortfolioConfig {
+PortfolioLevel portfolio_level
+PresentationMode presentation_mode
}
class ConstructionParameters {
+float budget
+float purchase_discount
+int moq
+float max_concentration_pct
+int max_asins_per_brand
+int min_brands
+int max_asins_total
+int min_asins_total
+int max_categories
+int min_categories
}
class PortfolioRequest {
+string schema_version
+PortfolioFilterSet filters
+PortfolioConfig portfolio
+ConstructionParameters construction
}
class BuildResponse {
+string workbook_id
+PortfolioRequest request
+FilterSummary filter_summary
+PortfolioResult[] portfolios
+list diagnostics
}
class PreviewResponse {
+bool truncated
}
ParsedWorkbook --> RankedProduct : "contains"
ParsedWorkbook --> BrandAnalysisRow : "contains"
BuildResponse --> PortfolioResult : "contains"
PreviewResponse --> BuildResponse : "extends"
```

**Diagram sources**
- [workbook.py:11-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L11-L102)
- [portfolio.py:12-114](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L12-L114)

**Section sources**
- [workbook.py:11-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L11-L102)
- [portfolio.py:12-114](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L12-L114)
- [filters.py:8-59](file://pcmEngine/src/pcm_engine/schemas/filters.py#L8-L59)
- [requests.py:6-16](file://pcmEngine/src/pcm_engine/schemas/requests.py#L6-L16)

### Workbook Management System
- Inspection: Reads XLSX in read-only mode, detects ranked and brand sheets, enumerates sheets and headers, and reports warnings.
- Parsing: Validates presence of required sheets and columns, maps headers to canonical fields, coerces types, builds product and brand datasets, computes numeric metadata, and caches the parsed workbook.
- Caching: Thread-safe in-memory cache with TTL and LRU eviction.

```mermaid
flowchart TD
Start(["Upload XLSX"]) --> Load["Load workbook (read-only)"]
Load --> Detect["Detect sheets and warnings"]
Detect --> Header["Find header rows"]
Header --> MapCols["Map headers to canonical fields"]
MapCols --> Validate{"Required columns present?"}
Validate --> |No| RaiseErr["Raise HTTP 422"]
Validate --> |Yes| BuildProducts["Build products and metrics"]
BuildProducts --> BuildBrands["Build brands (optional)"]
BuildBrands --> Metadata["Compute numeric metadata"]
Metadata --> Cache["Cache ParsedWorkbook"]
Cache --> Done(["Return ParseWorkbookResponse"])
```

**Diagram sources**
- [routes_workbooks.py:19-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L94)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [workbook_cache.py:33-54](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L33-L54)

**Section sources**
- [routes_workbooks.py:19-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L94)
- [workbook_parser.py:41-75](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L41-L75)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)

### Portfolio Construction Engine
- Filters: Translates API filter payload into core exclusion and parameter-range filters, separating allowlists and blocklists.
- Universes: Groups products by category or subcategory; optionally restrict to included categories.
- Brand scoring and ranking: Computes brand-level metrics, ranks brands, and greedily selects within budget and concentration constraints.
- Results: Produces summaries, selected items, and diagnostics; supports preview truncation.

```mermaid
flowchart TD
StartPE(["BuildPortfolios"]) --> Translate["Translate filters to core types"]
Translate --> Lookup["Build brand analysis lookup"]
Lookup --> GroupUniv["Group products into universes"]
GroupUniv --> ForEach{"For each universe"}
ForEach --> |Yes| Eligible["Apply hard exclusions"]
Eligible --> Param["Apply parameter filters"]
Param --> Brands["Group brands and compute metrics"]
Brands --> Rank["Rank brands"]
Rank --> Select["Greedy selection by budget/concentration"]
Select --> Summ["Compute portfolio summary"]
Summ --> Acc["Accumulate results"]
Acc --> Next{"More universes?"}
Next --> |Yes| ForEach
Next --> |No| BuildResp["Assemble BuildResponse or PreviewResponse"]
BuildResp --> End(["Return"])
```

**Diagram sources**
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [portfolio_engine.py:172-278](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L172-L278)
- [portfolio_engine.py:47-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L47-L83)

**Section sources**
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [portfolio_engine.py:47-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L47-L83)
- [core/grouping.py:27-105](file://pcmEngine/src/pcm_engine/core/grouping.py#L27-L105)
- [core/ranking.py:9-100](file://pcmEngine/src/pcm_engine/core/ranking.py#L9-L100)
- [core/filtering.py:70-185](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L185)

### Export Functionality
- Builds portfolios from cached workbook data.
- Generates a multi-sheet XLSX with a summary sheet and one sheet per portfolio.
- Applies consistent formatting and score-based conditional formatting.

```mermaid
sequenceDiagram
participant C as "Client"
participant API as "FastAPI App"
participant RP as "Portfolios Router"
participant PE as "Portfolio Engine"
participant WCP as "Workbook Cache"
participant XE as "XLSX Exporter"
C->>API : "POST /api/v1/portfolios/export"
API->>RP : "Dispatch to export handler"
RP->>WCP : "get(workbook_id)"
WCP-->>RP : "ParsedWorkbook"
RP->>PE : "build_portfolios(..., preview=False)"
PE-->>RP : "BuildResponse"
RP->>XE : "export_portfolios_to_xlsx_bytes(...)"
XE-->>RP : "bytes"
RP-->>C : "200 OK with XLSX attachment"
```

**Diagram sources**
- [routes_portfolios.py:61-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L61-L87)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [xlsx_exporter.py:396-415](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py#L396-L415)

**Section sources**
- [routes_portfolios.py:61-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L61-L87)
- [xlsx_exporter.py:174-415](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py#L174-L415)

## Dependency Analysis
External dependencies include FastAPI, Pydantic, Uvicorn, OpenPyXL, XlsxWriter, and NumPy. The application is configured via environment variables through pydantic-settings.

```mermaid
graph TB
A["pyproject.toml<br/>dependencies"] --> B["FastAPI"]
A --> C["Pydantic"]
A --> D["Uvicorn"]
A --> E["OpenPyXL"]
A --> F["XlsxWriter"]
A --> G["NumPy"]
H["config.py<br/>Settings"] --> I["Environment (.env)"]
```

**Diagram sources**
- [pyproject.toml:10-20](file://pcmEngine/pyproject.toml#L10-L20)
- [config.py:9-25](file://pcmEngine/src/pcm_engine/config.py#L9-L25)

**Section sources**
- [pyproject.toml:10-20](file://pcmEngine/pyproject.toml#L10-L20)
- [config.py:9-25](file://pcmEngine/src/pcm_engine/config.py#L9-L25)

## Performance Considerations
- Parsing: Uses read-only, data-only loading to minimize memory overhead during inspection and parsing.
- Caching: TTL and LRU eviction prevent unbounded memory growth; adjust cache_ttl_seconds and cache_max_entries via settings.
- Export: In-memory XlsxWriter workbook reduces disk I/O; ensure adequate memory for large portfolios.
- Filtering and ranking: Greedy selection and sorting are O(n log n); keep parameter ranges and allowlists scoped to reduce candidate sets.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common errors and handling:
- 404 Not Found: Workbook ID not found in cache; ensure the workbook was parsed and cached prior to portfolio operations.
- 422 Unprocessable Entity: Workbook parsing failures (e.g., missing required sheets/columns) surface detailed messages; validate workbook structure and column names.
- 500 Internal Server Error: Export build failed; confirm portfolio build succeeded and returned a proper BuildResponse.

Operational tips:
- Verify CORS origins and server host/port in settings.
- Monitor cached workbook counts and TTL to avoid stale data.
- Use preview endpoints to iterate on filters and construction parameters before exporting.

**Section sources**
- [routes_portfolios.py:16-24](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L16-L24)
- [routes_workbooks.py:69-80](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L69-L80)
- [routes_portfolios.py:73-74](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L73-L74)
- [workbook_cache.py:43-54](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L43-L54)
- [config.py:12-18](file://pcmEngine/src/pcm_engine/config.py#L12-L18)

## Conclusion
The pcmEngine backend provides a robust, schema-driven API for workbook ingestion, portfolio construction, and export. Its modular design, strong validation, and caching enable efficient iteration and reliable integration with the frontend. By leveraging the documented endpoints, schemas, and services, teams can implement both simple integrations and advanced portfolio strategies.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Usage Examples
- Parse workbook: POST /api/v1/workbooks/parse with multipart/form-data and file field.
- Export portfolios: POST /api/v1/portfolios/export with JSON body including workbook_id, filters, portfolio config, and construction parameters.

**Section sources**
- [api.md:143-168](file://pcmEngine/docs/api.md#L143-L168)