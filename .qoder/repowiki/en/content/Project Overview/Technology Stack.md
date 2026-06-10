# Technology Stack

<cite>
**Referenced Files in This Document**
- [package.json](file://GiantsEye/package.json)
- [next.config.ts](file://GiantsEye/next.config.ts)
- [tsconfig.json](file://GiantsEye/tsconfig.json)
- [components.json](file://GiantsEye/components.json)
- [eslint.config.mjs](file://GiantsEye/eslint.config.mjs)
- [postcss.config.mjs](file://GiantsEye/postcss.config.mjs)
- [layout.tsx](file://GiantsEye/app/layout.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [pyproject.toml (pcmEngine)](file://pcmEngine/pyproject.toml)
- [main.py (pcmEngine)](file://pcmEngine/src/pcm_engine/main.py)
- [config.py (pcmEngine)](file://pcmEngine/src/pcm_engine/config.py)
- [routes_health.py (pcmEngine)](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [workbook_parser.py (pcmEngine)](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook.py (pcmEngine schemas)](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [pyproject.toml (asinRanking)](file://asinRanking/pyproject.toml)
- [cli.py (asinRanking)](file://asinRanking/src/asin_ranking/cli.py)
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
This document describes the technology stack for the Arstl Scoring Project, covering the frontend (Next.js, React, TypeScript, UI libraries), backend (FastAPI, Uvicorn, Pydantic), data processing (Python, Pandas, OpenPyXL, XlsxWriter), and developer tooling (pytest, ESLint). It also outlines version compatibility, dependency relationships, and the rationale behind technology choices, along with performance and scalability considerations.

## Project Structure
The project is organized into three major parts:
- Frontend: Next.js application under GiantsEye with React 19, TypeScript, Tailwind CSS 4, Radix UI, and Lucide React.
- Backend: FastAPI service under pcmEngine providing workbook inspection, parsing, portfolio building, and export APIs.
- Data processing: Standalone Python tooling under asinRanking for importing datasets, running scoring, and exporting workbooks.

```mermaid
graph TB
FE["Frontend (GiantsEye)<br/>Next.js 16.2.7<br/>React 19<br/>TypeScript<br/>Tailwind CSS 4<br/>Radix UI<br/>Lucide React"]
BE["Backend (pcmEngine)<br/>FastAPI 0.116.0<br/>Uvicorn<br/>Pydantic 2.11.0<br/>OpenPyXL 3.1.5<br/>XlsxWriter"]
DP["Data Processing (asinRanking)<br/>Python<br/>Pandas<br/>OpenPyXL 3.1.5<br/>XlsxWriter"]
FE --> |"HTTP API via rewrites"| BE
BE --> |"Excel parsing & export"| DP
```

**Diagram sources**
- [next.config.ts:1-15](file://GiantsEye/next.config.ts#L1-L15)
- [main.py (pcmEngine):15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [pyproject.toml (pcmEngine):10-20](file://pcmEngine/pyproject.toml#L10-L20)
- [pyproject.toml (asinRanking):11-18](file://asinRanking/pyproject.toml#L11-L18)

**Section sources**
- [package.json:1-39](file://GiantsEye/package.json#L1-L39)
- [next.config.ts:1-15](file://GiantsEye/next.config.ts#L1-L15)
- [pyproject.toml (pcmEngine):5-20](file://pcmEngine/pyproject.toml#L5-L20)
- [pyproject.toml (asinRanking):5-18](file://asinRanking/pyproject.toml#L5-L18)

## Core Components
- Frontend stack
  - Next.js 16.2.7 for SSR/SSG, routing, and API rewrites
  - React 19 for component model
  - TypeScript for type safety
  - Tailwind CSS 4 for styling
  - Radix UI primitives for accessible UI
  - Lucide React for icons
  - ESLint for linting
- Backend stack
  - FastAPI 0.116.0 for API framework
  - Uvicorn for ASGI server
  - Pydantic 2.11.0 for data validation and serialization
  - OpenPyXL 3.1.5 for Excel parsing
  - XlsxWriter for Excel generation
- Data processing stack
  - Python with Pandas for data manipulation
  - OpenPyXL 3.1.5 and XlsxWriter for workbook IO
  - SQLite for persistence in asinRanking
- Developer tooling
  - pytest for backend testing
  - ESLint for frontend linting

**Section sources**
- [package.json:11-37](file://GiantsEye/package.json#L11-L37)
- [pyproject.toml (pcmEngine):10-20](file://pcmEngine/pyproject.toml#L10-L20)
- [pyproject.toml (asinRanking):11-18](file://asinRanking/pyproject.toml#L11-L18)

## Architecture Overview
The frontend proxies API calls to the backend using Next.js rewrites, avoiding CORS during development. The backend exposes workbook inspection, parsing, portfolio preview/build, and export endpoints. The data processing tooling produces workbooks consumed by the backend.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Next as "Next.js App (/api/v1)"
participant API as "FastAPI pcmEngine"
participant Parser as "Workbook Parser"
participant Exporter as "XlsxExporter"
Browser->>Next : "POST /api/v1/workbooks/inspect"
Next->>API : "Rewrite to /api/v1/workbooks/inspect"
API->>Parser : "OpenPyXL parse"
Parser-->>API : "WorkbookInspection"
API-->>Next : "JSON response"
Next-->>Browser : "WorkbookInspection"
Browser->>Next : "POST /api/v1/portfolios/export"
Next->>API : "Rewrite to /api/v1/portfolios/export"
API->>Exporter : "Generate XLSX"
Exporter-->>API : "Bytes"
API-->>Next : "Binary blob"
Next-->>Browser : "File download"
```

**Diagram sources**
- [next.config.ts:4-11](file://GiantsEye/next.config.ts#L4-L11)
- [api.ts:55-124](file://GiantsEye/lib/api.ts#L55-L124)
- [workbook_parser.py:114-148](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L114-L148)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)

## Detailed Component Analysis

### Frontend: Next.js, React, TypeScript, UI Libraries
- Next.js 16.2.7
  - Rewrites target the backend service for seamless integration
  - Environment-driven backend URL via PCM_ENGINE_URL
- React 19
  - Functional components with hooks
  - Strict TypeScript configuration
- TypeScript
  - Strict mode, ESNext modules, bundler resolution
  - JSX runtime configured for React 19
- UI framework
  - shadcn/ui with Radix UI and Lucide React
  - Tailwind CSS 4 with PostCSS plugin
- Tooling
  - ESLint with Next.js recommended configs
  - Tailwind integration via components.json

```mermaid
graph TB
L["layout.tsx<br/>ThemeProvider<br/>SidebarProvider<br/>TooltipProvider"]
Cfg["next.config.ts<br/>rewrites(/api/v1/*)"]
TS["tsconfig.json<br/>strict, esnext, jsx"]
ESL["eslint.config.mjs<br/>Next + TypeScript rules"]
TW["components.json<br/>Radix Nova, Lucide"]
PCSS["postcss.config.mjs<br/>@tailwindcss/postcss"]
L --> Cfg
L --> TS
L --> ESL
L --> TW
L --> PCSS
```

**Diagram sources**
- [layout.tsx:32-62](file://GiantsEye/app/layout.tsx#L32-L62)
- [next.config.ts:3-12](file://GiantsEye/next.config.ts#L3-L12)
- [tsconfig.json:2-24](file://GiantsEye/tsconfig.json#L2-L24)
- [eslint.config.mjs:1-19](file://GiantsEye/eslint.config.mjs#L1-L19)
- [components.json:1-28](file://GiantsEye/components.json#L1-L28)
- [postcss.config.mjs:1-8](file://GiantsEye/postcss.config.mjs#L1-L8)

**Section sources**
- [next.config.ts:3-12](file://GiantsEye/next.config.ts#L3-L12)
- [layout.tsx:32-62](file://GiantsEye/app/layout.tsx#L32-L62)
- [tsconfig.json:2-24](file://GiantsEye/tsconfig.json#L2-L24)
- [eslint.config.mjs:1-19](file://GiantsEye/eslint.config.mjs#L1-L19)
- [components.json:1-28](file://GiantsEye/components.json#L1-L28)
- [postcss.config.mjs:1-8](file://GiantsEye/postcss.config.mjs#L1-L8)

### Backend: FastAPI, Uvicorn, Pydantic, OpenPyXL, XlsxWriter
- FastAPI 0.116.0
  - Health endpoint and modular routers for workbooks and portfolios
  - CORS middleware configured via environment
- Uvicorn
  - ASGI server runner with configurable host, port, and logging
- Pydantic 2.11.0
  - Strongly typed models for workbook parsing and export responses
- OpenPyXL 3.1.5
  - Reads Excel sheets, detects headers, and builds structured data
- XlsxWriter
  - Generates XLSX exports from processed data

```mermaid
classDiagram
class Settings {
+string host
+int port
+string[] cors_origins
+int cache_ttl_seconds
+int cache_max_entries
+int max_file_size_mb
+string log_level
}
class WorkbookInspection {
+string filename
+string workbook_version
+WorkbookSheetInfo[] sheets
+string ranked_products_sheet
+string brand_analysis_sheet
+string[] warnings
}
class ParsedWorkbook {
+string workbook_id
+string filename
+RankedProduct[] products
+BrandAnalysisRow[] brands
+ColumnMetadata[] numeric_columns
+dict~string,string[]~ option_fields
+string[] warnings
}
Settings <.. main : "get_settings()"
WorkbookInspection <-- workbook_parser : "build_workbook_inspection()"
ParsedWorkbook <-- workbook_parser : "parse_workbook_from_xlsx_bytes()"
```

**Diagram sources**
- [config.py:9-25](file://pcmEngine/src/pcm_engine/config.py#L9-L25)
- [main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [workbook.py (pcmEngine schemas):18-76](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L18-L76)
- [workbook_parser.py:114-148](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L114-L148)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)

**Section sources**
- [main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [config.py:9-25](file://pcmEngine/src/pcm_engine/config.py#L9-L25)
- [routes_health.py:11-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L11-L20)
- [workbook.py (pcmEngine schemas):18-76](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L18-L76)
- [workbook_parser.py:114-148](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L114-L148)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)

### Data Processing: Python, Pandas, OpenPyXL, XlsxWriter
- asinRanking toolchain
  - CLI orchestrates dataset import, reference set seeding, scoring runs, and exports
  - Uses SQLite for persistence and pandas for tabular processing
  - Exports XLSX using XlsxWriter and reads/writes Excel via OpenPyXL
- Version constraints
  - Requires Python >= 3.11
  - Depends on OpenPyXL >= 3.1.5, XlsxWriter >= 3.2.0, pandas >= 2.3.0

```mermaid
flowchart TD
Start(["CLI Command"]) --> Import["Import Keepa Dataset"]
Import --> Analyze["Run Scoring Analysis"]
Analyze --> ExportXLSX["Export Run to XLSX"]
ExportXLSX --> End(["Done"])
subgraph "Internals"
DB["SQLite DB"]
DF["Pandas DataFrame"]
XL["OpenPyXL / XlsxWriter"]
end
Import --> DB
Analyze --> DF
DF --> ExportXLSX
ExportXLSX --> XL
```

**Diagram sources**
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- [pyproject.toml (asinRanking):10-18](file://asinRanking/pyproject.toml#L10-L18)

**Section sources**
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- [pyproject.toml (asinRanking):10-18](file://asinRanking/pyproject.toml#L10-L18)

### API Client Utilities (Frontend)
- Proxies all /api/v1/* calls to the backend
- Centralized error handling with ApiError
- Helpers for downloading binary exports

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "Api Client"
participant Next as "Next.js Rewrite"
participant BE as "pcmEngine"
FE->>API : "exportPortfolio(req)"
API->>Next : "POST /api/v1/portfolios/export"
Next->>BE : "Forward request"
BE-->>Next : "Blob"
Next-->>API : "Blob"
API-->>FE : "Blob"
API->>FE : "downloadBlob(blob, name)"
```

**Diagram sources**
- [api.ts:105-124](file://GiantsEye/lib/api.ts#L105-L124)
- [next.config.ts:4-11](file://GiantsEye/next.config.ts#L4-L11)

**Section sources**
- [api.ts:105-124](file://GiantsEye/lib/api.ts#L105-L124)
- [next.config.ts:4-11](file://GiantsEye/next.config.ts#L4-L11)

## Dependency Analysis
- Frontend
  - Next.js rewrites route /api/v1/* to backend host
  - UI toolkit integrates Radix UI and Lucide React via shadcn/ui
  - TypeScript strictness and ESLint enforce code quality
- Backend
  - FastAPI app composes routers for health, workbooks, and portfolios
  - Pydantic models define request/response contracts
  - OpenPyXL parses Excel; XlsxWriter generates exports
- Data processing
  - asinRanking depends on pandas, OpenPyXL, XlsxWriter, and SQLite
  - CLI commands orchestrate the pipeline

```mermaid
graph LR
FE["GiantsEye (Next.js)"] -- "rewrites(/api/v1/*)" --> BE["pcmEngine (FastAPI)"]
BE -- "OpenPyXL" --> EX["Excel Workbooks"]
BE -- "XlsxWriter" --> EX
DP["asinRanking (Python)"] -- "pandas, sqlite" --> DPDB["SQLite DB"]
DP -- "OpenPyXL/XlsxWriter" --> EX
DP --> BE
```

**Diagram sources**
- [next.config.ts:4-11](file://GiantsEye/next.config.ts#L4-L11)
- [main.py (pcmEngine):29-37](file://pcmEngine/src/pcm_engine/main.py#L29-L37)
- [workbook_parser.py:114-148](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L114-L148)
- [pyproject.toml (asinRanking):11-18](file://asinRanking/pyproject.toml#L11-L18)

**Section sources**
- [next.config.ts:4-11](file://GiantsEye/next.config.ts#L4-L11)
- [main.py (pcmEngine):29-37](file://pcmEngine/src/pcm_engine/main.py#L29-L37)
- [workbook_parser.py:114-148](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L114-L148)
- [pyproject.toml (asinRanking):11-18](file://asinRanking/pyproject.toml#L11-L18)

## Performance Considerations
- Frontend
  - Next.js build and static generation reduce runtime overhead
  - Tailwind CSS 4 with PostCSS enables efficient CSS processing
  - Strict TypeScript reduces runtime errors and improves DX
- Backend
  - FastAPI’s async-friendly design and Pydantic validation minimize overhead
  - OpenPyXL read-only mode and data_only flag optimize parsing
  - XlsxWriter writes efficiently to BytesIO for export
- Data processing
  - Pandas vectorization accelerates computations
  - SQLite provides lightweight persistence for iterative workflows
- Scalability
  - Uvicorn supports concurrent requests; configure workers and limits per deployment
  - Backend caching settings (ttl, max entries) can be tuned for workload
  - Frontend can be deployed behind CDNs for improved latency

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Frontend
  - Verify Next.js rewrite target matches backend host
  - Confirm ESLint configuration aligns with project needs
- Backend
  - Check CORS origins and log level via environment variables
  - Validate workbook sheets and headers; backend raises explicit errors for missing sheets/columns
- Data processing
  - Ensure Python >= 3.11 and dependencies meet minimum versions
  - Use CLI subcommands to list datasets and runs for diagnostics

**Section sources**
- [next.config.ts:4-11](file://GiantsEye/next.config.ts#L4-L11)
- [config.py:12-18](file://pcmEngine/src/pcm_engine/config.py#L12-L18)
- [workbook_parser.py:161-172](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L161-L172)
- [pyproject.toml (asinRanking):10](file://asinRanking/pyproject.toml#L10)

## Conclusion
The Arstl Scoring Project combines a modern React/Next.js frontend with a robust FastAPI backend and a Python-based data processing pipeline. The stack emphasizes type safety, maintainability, and performance, leveraging industry-standard libraries for Excel handling, data manipulation, and web serving. Compatibility and tooling choices support scalable development and deployment.