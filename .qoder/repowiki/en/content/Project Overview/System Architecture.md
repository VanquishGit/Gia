# System Architecture

<cite>
**Referenced Files in This Document**
- [GiantsEye README.md](file://GiantsEye/README.md)
- [pcmEngine README.md](file://pcmEngine/README.md)
- [asinRanking README.md](file://asinRanking/README.md)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
- [main.py](file://pcmEngine/src/pcm_engine/main.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [api.ts](file://GiantsEye/lib/api.ts)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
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
This document describes the Arstl Scoring Project system architecture, focusing on the microservices pattern across three interconnected modules:
- GiantsEye: Next.js/React frontend for workbook inspection, filtering, portfolio building, and export.
- pcmEngine: FastAPI backend that validates and parses workbook uploads, constructs portfolios, and generates exports.
- asinRanking: Data processing service that ingests Keepa datasets, normalizes and persists them, runs scoring, and exports structured workbooks.

It documents component interactions, data flows, integration patterns, and cross-cutting concerns such as state management, caching, and error handling.

## Project Structure
The system is organized as three distinct modules with clear separation of concerns:
- Frontend (GiantsEye): React/Next.js with TypeScript, state management, and UI components.
- Backend (pcmEngine): FastAPI application exposing REST endpoints for workbook inspection, parsing, portfolio building, and export.
- Data Processing (asinRanking): CLI-driven pipeline for Keepa dataset ingestion, normalization, scoring, and export.

```mermaid
graph TB
FE["GiantsEye<br/>Next.js/React Frontend"] --> API["pcmEngine<br/>FastAPI Backend"]
DP["asinRanking<br/>Keepa Dataset Pipeline"] --> API
API --> CACHE["Workbook Cache<br/>In-memory TTL"]
API --> CORE["Core Logic<br/>Filtering/Grouping/Scoring/Ranking"]
API --> EXPORT["XLSX Exporter"]
FE --> |Uploads & Requests| API
DP --> |Exports Workbook| FE
```

**Diagram sources**
- [main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [routes_workbooks.py:19-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L94)
- [routes_portfolios.py:27-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L87)
- [workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)
- [ARCHITECTURE.md:34-68](file://pcmEngine/docs/ARCHITECTURE.md#L34-L68)

**Section sources**
- [GiantsEye README.md:20-52](file://GiantsEye/README.md#L20-L52)
- [pcmEngine README.md:5-10](file://pcmEngine/README.md#L5-L10)
- [asinRanking README.md:1-15](file://asinRanking/README.md#L1-L15)

## Core Components
- Frontend (GiantsEye)
  - Provides workbook inspection, filtering, portfolio preview/build, and export.
  - Uses a centralized FilterContext for state management and a typed API client.
- Backend (pcmEngine)
  - Exposes REST endpoints for workbook inspection/parse and portfolio preview/build/export.
  - Implements an in-memory workbook cache, workbook parser, portfolio engine, and XLSX exporter.
- Data Processing (asinRanking)
  - Imports Keepa CSV datasets, normalizes fields, seeds reference data, runs scoring, and exports XLSX/CSV.

**Section sources**
- [GiantsEye README.md:54-118](file://GiantsEye/README.md#L54-L118)
- [ARCHITECTURE.md:13-32](file://pcmEngine/docs/ARCHITECTURE.md#L13-L32)
- [asinRanking README.md:7-15](file://asinRanking/README.md#L7-L15)

## Architecture Overview
The system follows a microservices pattern with clear boundaries:
- Frontend communicates with the backend via a Next.js rewrite proxy to avoid CORS issues.
- Backend caches parsed workbooks in memory and orchestrates portfolio construction.
- Data processing service produces a workbook consumable by the frontend/backend.

```mermaid
graph TB
subgraph "Frontend"
UI["UI Components<br/>FilterContext, Upload Panels"] --> APICLIENT["API Client<br/>api.ts"]
end
subgraph "Backend"
ROUTERS["Routers<br/>routes_workbooks.py, routes_portfolios.py"] --> SVC["Services<br/>portfolio_engine.py, workbook_parser.py, workbook_cache.py, xlsx_exporter.py"]
SVC --> CORE["Core Logic<br/>filtering, grouping, scoring, ranking"]
end
subgraph "Data Processing"
CLI["CLI<br/>cli.py"] --> INGEST["Ingest<br/>ingest.py"]
INGEST --> DB["SQLite"]
CLI --> EXPORT["Export<br/>run/export commands"]
end
APICLIENT --> ROUTERS
CLI --> ROUTERS
SVC --> CACHE["WorkbookCache"]
SVC --> EXPORTER["XLSX Exporter"]
```

**Diagram sources**
- [api.ts:19-140](file://GiantsEye/lib/api.ts#L19-L140)
- [routes_workbooks.py:19-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L94)
- [routes_portfolios.py:27-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L87)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)
- [cli.py:142-226](file://asinRanking/src/asin_ranking/cli.py#L142-L226)
- [ingest.py:137-255](file://asinRanking/src/asin_ranking/ingest.py#L137-L255)

## Detailed Component Analysis

### Workbook Inspection and Parsing Pipeline
The workbook pipeline begins with inspection, followed by parsing and caching. The frontend triggers inspection to quickly validate structure; parsing loads the workbook, detects sheets, maps headers, and builds a canonical representation with metadata.

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "pcmEngine API"
participant WB as "Workbook Parser"
participant CACHE as "Workbook Cache"
FE->>API : POST /api/v1/workbooks/inspect (multipart)
API->>WB : detect_sheet()
WB-->>API : WorkbookInspection
API-->>FE : WorkbookInspection
FE->>API : POST /api/v1/workbooks/parse (multipart)
API->>WB : parse_workbook_from_xlsx_bytes()
WB-->>API : ParsedWorkbook
API->>CACHE : put(parsed)
API-->>FE : ParseWorkbookResponse {workbook_id,...}
```

**Diagram sources**
- [routes_workbooks.py:19-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L94)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [workbook_cache.py:33-54](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L33-L54)

**Section sources**
- [routes_workbooks.py:19-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L94)
- [workbook_parser.py:41-149](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L41-L149)
- [ARCHITECTURE.md:15-22](file://pcmEngine/docs/ARCHITECTURE.md#L15-L22)

### Portfolio Construction Workflow
The portfolio engine orchestrates filtering, grouping, scoring, ranking, and greedy selection. It supports preview and full build modes and returns structured results for export.

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "pcmEngine API"
participant SVC as "portfolio_engine.py"
participant CORE as "Core Logic"
participant CACHE as "Workbook Cache"
FE->>API : POST /api/v1/portfolios/preview or build
API->>CACHE : get(workbook_id)
CACHE-->>API : ParsedWorkbook
API->>SVC : build_portfolios(...)
SVC->>CORE : apply_hard_exclusions()
SVC->>CORE : apply_parameter_filters()
SVC->>CORE : group_brands_in_universe()
SVC->>CORE : compute_brand_portfolio_fit()
SVC->>CORE : rank_brands()
SVC->>CORE : greedy_select()
SVC-->>API : PreviewResponse or BuildResponse
API-->>FE : JSON response
```

**Diagram sources**
- [routes_portfolios.py:27-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L87)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [workbook_cache.py:43-54](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L43-L54)
- [ARCHITECTURE.md:116-139](file://pcmEngine/docs/ARCHITECTURE.md#L116-L139)

**Section sources**
- [portfolio_engine.py:47-84](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L47-L84)
- [portfolio_engine.py:172-279](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L172-L279)
- [ARCHITECTURE.md:125-139](file://pcmEngine/docs/ARCHITECTURE.md#L125-L139)

### Export Generation Process
The export endpoint builds portfolios and converts the response to an XLSX in-memory workbook, returning a binary response with appropriate headers.

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "pcmEngine API"
participant SVC as "portfolio_engine.py"
participant EXP as "xlsx_exporter.py"
FE->>API : POST /api/v1/portfolios/export
API->>SVC : build_portfolios(...)
SVC-->>API : BuildResponse
API->>EXP : export_portfolios_to_xlsx_bytes()
EXP-->>API : bytes
API-->>FE : Response {content : xlsx, filename}
```

**Diagram sources**
- [routes_portfolios.py:61-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L61-L87)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)

**Section sources**
- [routes_portfolios.py:61-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L61-L87)
- [ARCHITECTURE.md:158-168](file://pcmEngine/docs/ARCHITECTURE.md#L158-L168)

### Keepa Dataset Pipeline Integration
The asinRanking pipeline ingests Keepa CSV exports, normalizes fields, seeds reference data, runs scoring, and exports a structured workbook. This output can be consumed by the frontend/backend as a workbook source.

```mermaid
flowchart TD
Start(["Start"]) --> Import["Import Keepa CSV<br/>ingest.import_keepa_dataset()"]
Import --> Seed["Seed Reference Sets<br/>reference.seed_category_stats()"]
Seed --> Analyze["Run Scoring Analysis<br/>scoring.run_analysis()"]
Analyze --> Export["Export XLSX/CSV<br/>export.export_run_xlsx()/export_run_csv()"]
Export --> End(["End"])
```

**Diagram sources**
- [cli.py:130-140](file://asinRanking/src/asin_ranking/cli.py#L130-L140)
- [ingest.py:137-255](file://asinRanking/src/asin_ranking/ingest.py#L137-L255)

**Section sources**
- [asinRanking README.md:16-52](file://asinRanking/README.md#L16-L52)
- [cli.py:142-226](file://asinRanking/src/asin_ranking/cli.py#L142-L226)

### State Management and Filtering
The frontend uses a centralized FilterContext to manage filter state, live counts via preview API, presets, and persistence. It ensures no prop drilling and consistent state updates.

```mermaid
flowchart TD
Init["Initial State<br/>initialState"] --> Reducer["filterReducer()<br/>actions"]
Reducer --> Preview["Live Counts via previewPortfolio()<br/>matchCounts"]
Preview --> UI["UI Updates<br/>Filter Panels, Results"]
Reducer --> Presets["Save/Load/Delete Presets<br/>localStorage"]
UI --> Preview
```

**Diagram sources**
- [FilterContext.tsx:197-444](file://GiantsEye/contexts/FilterContext.tsx#L197-L444)
- [api.ts:83-103](file://GiantsEye/lib/api.ts#L83-L103)

**Section sources**
- [GiantsEye README.md:109-118](file://GiantsEye/README.md#L109-L118)
- [FilterContext.tsx:387-421](file://GiantsEye/contexts/FilterContext.tsx#L387-L421)

## Dependency Analysis
The backend composes routers, services, and core logic with explicit dependencies. The frontend depends on the API client and state context.

```mermaid
graph LR
MAIN["main.py"] --> HW["routes_workbooks.py"]
MAIN --> HP["routes_portfolios.py"]
HW --> WBP["workbook_parser.py"]
HP --> PE["portfolio_engine.py"]
PE --> CORE["core/*"]
PE --> WBC["workbook_cache.py"]
FE["api.ts"] --> MAIN
FC["FilterContext.tsx"] --> FE
```

**Diagram sources**
- [main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [routes_workbooks.py:19-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L94)
- [routes_portfolios.py:27-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L87)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)
- [api.ts:19-140](file://GiantsEye/lib/api.ts#L19-L140)
- [FilterContext.tsx:365-433](file://GiantsEye/contexts/FilterContext.tsx#L365-L433)

**Section sources**
- [ARCHITECTURE.md:71-86](file://pcmEngine/docs/ARCHITECTURE.md#L71-L86)
- [main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)

## Performance Considerations
- In-memory workbook cache
  - TTL and LRU eviction prevent unbounded growth; tune cache TTL and max entries per deployment.
- Parsing and export
  - Parsing uses read-only workbook loading and streaming inserts; export builds in-memory XLSX to minimize disk I/O.
- Frontend responsiveness
  - Debounced live counts via preview API reduce backend load while keeping UI responsive.
- Keepa ingestion
  - Batched inserts and checksum-based deduplication improve throughput and reliability.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Health endpoint
  - Use the health route to verify backend availability and configuration.
- Workbook parsing errors
  - Missing required sheets or columns produce specific error messages; inspect warnings and required fields.
- Cache misses
  - Ensure workbook is parsed and cached before building or exporting; otherwise, expect a not-found error.
- Frontend API errors
  - The API client throws typed errors with status and detail; surface user-friendly messages.

**Section sources**
- [routes_workbooks.py:26-80](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L26-L80)
- [routes_portfolios.py:16-24](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L16-L24)
- [api.ts:21-44](file://GiantsEye/lib/api.ts#L21-L44)
- [ARCHITECTURE.md:90-94](file://pcmEngine/docs/ARCHITECTURE.md#L90-L94)

## Conclusion
The Arstl Scoring Project employs a clean microservices architecture:
- GiantsEye delivers a responsive, filter-driven UI with centralized state.
- pcmEngine provides deterministic portfolio construction with robust caching and export capabilities.
- asinRanking supplies a repeatable, SQLite-backed pipeline for Keepa datasets.

Together, they enable a seamless workflow from dataset ingestion to workbook consumption and export.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### System Context Diagram: Keepa Datasets Through the System
```mermaid
graph TB
K["Keepa CSV/Query Files"] --> AR["asinRanking CLI"]
AR --> DB["SQLite Database"]
AR --> OUT["Exported Workbook (XLSX/CSV)"]
OUT --> FE["GiantsEye Upload"]
FE --> API["pcmEngine API"]
API --> CACHE["Workbook Cache"]
API --> CORE["Portfolio Engine"]
CORE --> EXPORT["XLSX Exporter"]
EXPORT --> FE
```

**Diagram sources**
- [asinRanking README.md:16-52](file://asinRanking/README.md#L16-L52)
- [cli.py:130-140](file://asinRanking/src/asin_ranking/cli.py#L130-L140)
- [ingest.py:137-255](file://asinRanking/src/asin_ranking/ingest.py#L137-L255)
- [api.ts:55-79](file://GiantsEye/lib/api.ts#L55-L79)
- [routes_workbooks.py:65-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L94)
- [workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [routes_portfolios.py:61-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L61-L87)

### Cross-Cutting Concerns
- State management
  - Centralized reducer and context with localStorage-backed presets.
- Caching
  - In-memory workbook cache with TTL and LRU eviction.
- Error handling
  - Typed API client with structured error reporting; backend raises descriptive HTTP exceptions.

**Section sources**
- [FilterContext.tsx:174-191](file://GiantsEye/contexts/FilterContext.tsx#L174-L191)
- [workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)
- [api.ts:21-44](file://GiantsEye/lib/api.ts#L21-L44)
- [routes_workbooks.py:71-79](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L71-L79)