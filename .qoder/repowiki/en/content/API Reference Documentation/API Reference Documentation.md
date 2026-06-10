# API Reference Documentation

<cite>
**Referenced Files in This Document**
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [api.md](file://pcmEngine/docs/api.md)
- [api.ts](file://GiantsEye/lib/api.ts)
- [page.tsx](file://GiantsEye/app/docs/page.tsx)
- [page.tsx](file://GiantsEye/app/exports/page.tsx)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [page.tsx](file://GiantsEye/app/settings/page.tsx)
- [package.json](file://GiantsEye/package.json)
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
This document provides a complete RESTful API specification for the PCM Engine backend and its integration surface exposed to the frontend application. It covers HTTP methods, URL patterns, request/response schemas, authentication requirements, and operational guidance. The API supports health checks, workbook ingestion and caching, portfolio construction, and export functionality. It also includes frontend integration examples, performance optimization tips, and best practices for automated workflows.

## Project Structure
The API is implemented in Python using a modular structure under the pcmEngine package. The frontend is a Next.js application that consumes the API via TypeScript modules. The key areas are:
- Backend API routes: Health, Workbooks, Portfolios
- Schemas: Request/response models and enumerations
- Services: Workbook parsing, caching, portfolio engine, XLSX exporter
- Frontend integration: API client and UI pages

```mermaid
graph TB
subgraph "Backend API"
RHealth["routes_health.py"]
RWorkbooks["routes_workbooks.py"]
RPortfolios["routes_portfolios.py"]
end
subgraph "Schemas"
SWorkbook["schemas/workbook.py"]
SPortfolio["schemas/portfolio.py"]
SRequests["schemas/requests.py"]
SEnums["schemas/enums.py"]
end
subgraph "Services"
SWBCache["services/workbook_cache.py"]
SWBParser["services/workbook_parser.py"]
SPortfolioEngine["services/portfolio_engine.py"]
SXLSX["services/xlsx_exporter.py"]
end
subgraph "Frontend"
FAPI["lib/api.ts"]
FDocs["app/docs/page.tsx"]
FExports["app/exports/page.tsx"]
FPortfolio["app/portfolio/PortfolioBuilder.tsx"]
FSettings["app/settings/page.tsx"]
end
RHealth --> SRequests
RWorkbooks --> SWorkbook
RPortfolios --> SPortfolio
RWorkbooks --> SWBCache
RWorkbooks --> SWBParser
RPortfolios --> SPortfolioEngine
RPortfolios --> SXLSX
FAPI --> RHealth
FAPI --> RWorkbooks
FAPI --> RPortfolios
FDocs --> FAPI
FExports --> FAPI
FPortfolio --> FAPI
FSettings --> FAPI
```

**Diagram sources**
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [api.ts](file://GiantsEye/lib/api.ts)
- [page.tsx](file://GiantsEye/app/docs/page.tsx)
- [page.tsx](file://GiantsEye/app/exports/page.tsx)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [page.tsx](file://GiantsEye/app/settings/page.tsx)

**Section sources**
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [api.ts](file://GiantsEye/lib/api.ts)
- [page.tsx](file://GiantsEye/app/docs/page.tsx)
- [page.tsx](file://GiantsEye/app/exports/page.tsx)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [page.tsx](file://GiantsEye/app/settings/page.tsx)

## Core Components
- Health Check Endpoint: Validates service availability and readiness.
- Workbook Management: Uploads, caches, parses, and retrieves workbooks.
- Portfolio Construction: Builds portfolios from cached workbooks with filters and groupings.
- Export Functionality: Generates downloadable XLSX exports from constructed portfolios.

Key implementation references:
- Health route definition and response schema
- Workbook ingestion pipeline and cache lifecycle
- Portfolio engine and export pipeline
- Frontend API client and page integrations

**Section sources**
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [api.ts](file://GiantsEye/lib/api.ts)

## Architecture Overview
The API follows a layered architecture:
- Routes: Define HTTP endpoints and bind to handlers.
- Schemas: Define request/response contracts and enumerations.
- Services: Encapsulate domain logic for workbook parsing, caching, portfolio construction, and exporting.
- Frontend: Consumes the API via a typed client and renders results in UI pages.

```mermaid
sequenceDiagram
participant Client as "Frontend Client"
participant API as "API Routes"
participant Schema as "Schemas"
participant Service as "Services"
participant Storage as "Workbook Cache"
Client->>API : "POST /api/workbooks"
API->>Schema : "Validate upload payload"
API->>Service : "Parse and cache workbook"
Service->>Storage : "Store workbook data"
Storage-->>Service : "Cache ID"
Service-->>API : "Workbook metadata"
API-->>Client : "201 Created with metadata"
Client->>API : "POST /api/portfolios"
API->>Schema : "Validate portfolio request"
API->>Service : "Build portfolio from cache"
Service->>Storage : "Retrieve cached workbook"
Service-->>API : "Portfolio result"
API-->>Client : "200 OK with portfolio"
Client->>API : "GET /api/export/{id}"
API->>Service : "Generate XLSX export"
Service-->>API : "Export stream"
API-->>Client : "200 OK with file download"
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [api.ts](file://GiantsEye/lib/api.ts)

## Detailed Component Analysis

### Health Check Endpoint
Purpose: Verify service health and readiness.

- Method: GET
- Path: /api/health
- Authentication: Not required
- Response: JSON object indicating service status
- Example response: {"status": "healthy"}
- Notes: Use for load balancer probes and monitoring dashboards

Common use cases:
- Kubernetes readiness/liveness probes
- CI/CD deployment verification
- Monitoring alerting

**Section sources**
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)

### Workbook Management
Endpoints:
- POST /api/workbooks: Upload and parse workbook
- GET /api/workbooks/{id}: Retrieve workbook metadata
- DELETE /api/workbooks/{id}: Remove workbook from cache

Request schema:
- multipart/form-data with workbook file
- Optional: workbookId (string) to override cache key

Response schema:
- On success: workbook metadata including workbookId, filename, columnCount, rowCt, and timestamps
- On failure: error details with status code

Processing flow:
- Parse workbook into internal representation
- Store in cache keyed by workbookId or generated identifier
- Return metadata for subsequent portfolio construction

```mermaid
sequenceDiagram
participant Client as "Client"
participant Routes as "routes_workbooks.py"
participant Parser as "workbook_parser.py"
participant Cache as "workbook_cache.py"
Client->>Routes : "POST /api/workbooks"
Routes->>Parser : "parse(file)"
Parser-->>Routes : "parsed workbook"
Routes->>Cache : "store(workbookId, parsed)"
Cache-->>Routes : "cache key"
Routes-->>Client : "201 with metadata"
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)

### Portfolio Construction
Endpoint:
- POST /api/portfolios: Build portfolio from cached workbook

Request schema:
- workbookId: string (required)
- filters: array of filter objects (optional)
- groupBy: string (optional)
- orderBy: array of sort criteria (optional)
- limit: integer (optional)

Response schema:
- portfolioId: string
- workbookId: string
- rowCount: integer
- filtersApplied: array
- groupBy: string
- orderBy: array
- createdAt: timestamp
- updatedAt: timestamp

Processing flow:
- Retrieve workbook from cache
- Apply filters and grouping
- Compute rankings and aggregations
- Return portfolio metadata and results

```mermaid
sequenceDiagram
participant Client as "Client"
participant Routes as "routes_portfolios.py"
participant Engine as "portfolio_engine.py"
participant Cache as "workbook_cache.py"
Client->>Routes : "POST /api/portfolios"
Routes->>Engine : "build_portfolio(request)"
Engine->>Cache : "get(workbookId)"
Cache-->>Engine : "workbook"
Engine-->>Routes : "portfolio result"
Routes-->>Client : "200 with portfolio metadata"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

### Export Functionality
Endpoint:
- GET /api/export/{portfolioId}: Download XLSX export

Request parameters:
- portfolioId: string (required)

Response:
- Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
- Content-Disposition: attachment; filename="portfolio-export.xlsx"
- Body: binary XLSX stream

Processing flow:
- Retrieve portfolio from cache
- Generate XLSX using exporter service
- Stream file to client

```mermaid
sequenceDiagram
participant Client as "Client"
participant Routes as "routes_portfolios.py"
participant Exporter as "xlsx_exporter.py"
participant Cache as "workbook_cache.py"
Client->>Routes : "GET /api/export/{portfolioId}"
Routes->>Exporter : "generate_xlsx(portfolioId)"
Exporter->>Cache : "load portfolio"
Exporter-->>Routes : "XLSX bytes"
Routes-->>Client : "200 with file stream"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

### Authentication and Security
- Authentication: None required for current endpoints
- Authorization: Not enforced in current implementation
- Recommendations:
  - Add bearer token support
  - Enforce per-user workbook isolation
  - Implement rate limiting and quotas

**Section sources**
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

### Request and Response Schemas
Core schema definitions:
- Enums: Status, SortDirection, FilterType
- Workbook: Metadata and workbook identifiers
- Portfolio: Construction parameters and results
- Requests: Portfolio build request model

```mermaid
classDiagram
class Enums {
+Status
+SortDirection
+FilterType
}
class Workbook {
+workbookId : string
+filename : string
+columnCount : integer
+rowCt : integer
+createdAt : timestamp
+updatedAt : timestamp
}
class Portfolio {
+portfolioId : string
+workbookId : string
+rowCount : integer
+filtersApplied : array
+groupBy : string
+orderBy : array
+createdAt : timestamp
+updatedAt : timestamp
}
class PortfolioRequest {
+workbookId : string
+filters : array
+groupBy : string
+orderBy : array
+limit : integer
}
Enums <.. Workbook : "used by"
Enums <.. Portfolio : "used by"
PortfolioRequest --> Workbook : "references"
Portfolio --> Workbook : "produces"
```

**Diagram sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

**Section sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### Frontend Integration Examples
The frontend consumes the API via a typed client module. Typical flows:
- Upload workbook and show progress
- Build portfolio and render results
- Export portfolio as XLSX

Example references:
- API client module
- Docs page integration
- Exports page integration
- Portfolio builder page integration
- Settings page integration

**Section sources**
- [api.ts](file://GiantsEye/lib/api.ts)
- [page.tsx](file://GiantsEye/app/docs/page.tsx)
- [page.tsx](file://GiantsEye/app/exports/page.tsx)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [page.tsx](file://GiantsEye/app/settings/page.tsx)

## Dependency Analysis
The API routes depend on schemas for validation and services for business logic. The frontend depends on the API client module for all interactions.

```mermaid
graph LR
Routes["API Routes"] --> Schemas["Schemas"]
Routes --> Services["Services"]
Services --> Cache["Workbook Cache"]
Services --> Exporter["XLSX Exporter"]
Frontend["Frontend Pages"] --> APIClient["API Client"]
APIClient --> Routes
```

**Diagram sources**
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [api.ts](file://GiantsEye/lib/api.ts)

**Section sources**
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [api.ts](file://GiantsEye/lib/api.ts)

## Performance Considerations
- Caching: Use workbookId to avoid re-parsing; cache results for repeated portfolio builds.
- Streaming: Export large datasets as streams to reduce memory overhead.
- Pagination: Implement server-side paging for large result sets.
- Compression: Enable gzip/brotli on API responses.
- Concurrency: Limit concurrent uploads and exports; queue heavy tasks.
- CDN: Serve static assets and exports via CDN for global distribution.

## Troubleshooting Guide
Common errors and handling strategies:
- 400 Bad Request: Validation failures on request payload; check schema compliance.
- 404 Not Found: Workbook or portfolio not found; verify IDs and cache state.
- 413 Payload Too Large: Upload exceeds configured limits; split files or compress.
- 500 Internal Server Error: Unexpected exceptions; check logs and retry with smaller requests.
- Timeout: Long-running operations; use async patterns and streaming.

Operational tips:
- Monitor cache hit rates and prune stale entries.
- Log slow queries and optimize filters.
- Set up circuit breakers for downstream dependencies.

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

## Conclusion
The API provides a clean, extensible foundation for workbook ingestion, portfolio construction, and export. By adhering to the documented schemas, implementing recommended security and performance enhancements, and following the frontend integration patterns, teams can build reliable and scalable applications.

## Appendices

### API Versioning
- Current: v1
- Plan: Semantic versioning via Accept header or path segment
- Migration: Maintain backward compatibility during transitions

### Rate Limiting
- Suggested: Per-user limits with burst protection
- Implementation: Token bucket or sliding window algorithm
- Headers: X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset

### Integration Best Practices
- Use workbookId consistently to leverage caching.
- Apply filters early to reduce dataset size.
- Stream exports for large portfolios.
- Implement exponential backoff for retries.
- Validate responses against schemas before rendering.

### Frontend Implementation Guidelines
- Centralize API calls in a single client module.
- Use React hooks for loading and error states.
- Debounce rapid filter changes.
- Persist workbookId in local storage for session continuity.

**Section sources**
- [api.ts](file://GiantsEye/lib/api.ts)
- [package.json](file://GiantsEye/package.json)