# Getting Started

<cite>
**Referenced Files in This Document**
- [GiantsEye README.md](file://GiantsEye/README.md)
- [GiantsEye package.json](file://GiantsEye/package.json)
- [GiantsEye next.config.ts](file://GiantsEye/next.config.ts)
- [GiantsEye lib/api.ts](file://GiantsEye/lib/api.ts)
- [GiantsEye tsconfig.json](file://GiantsEye/tsconfig.json)
- [asinRanking README.md](file://asinRanking/README.md)
- [asinRanking pyproject.toml](file://asinRanking/pyproject.toml)
- [asinRanking src/asin_ranking/cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [asinRanking src/asin_ranking/db.py](file://asinRanking/src/asin_ranking/db.py)
- [pcmEngine README.md](file://pcmEngine/README.md)
- [pcmEngine pyproject.toml](file://pcmEngine/pyproject.toml)
- [pcmEngine src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine src/pcm_engine/services/workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Prerequisites](#prerequisites)
4. [Installation](#installation)
5. [Local Development Setup](#local-development-setup)
6. [Initial Setup Verification](#initial-setup-verification)
7. [Basic Usage Examples](#basic-usage-examples)
8. [Architecture Overview](#architecture-overview)
9. [Detailed Component Analysis](#detailed-component-analysis)
10. [Dependency Analysis](#dependency-analysis)
11. [Performance Considerations](#performance-considerations)
12. [Troubleshooting Guide](#troubleshooting-guide)
13. [Quick Start Workflow](#quick-start-workflow)
14. [Conclusion](#conclusion)

## Introduction
This guide helps you install and run the Arstl Scoring Project components locally: the frontend (GiantsEye), the backend API (pcmEngine), and the data processing pipeline (asinRanking). You will configure prerequisites, set up environment variables, install dependencies, verify the setup, and run a complete workflow from data upload to portfolio export.

## Project Structure
The project consists of three main components:
- asinRanking: Python-based data ingestion, scoring, and export pipeline backed by SQLite.
- pcmEngine: Python FastAPI backend exposing endpoints for workbook parsing and portfolio export.
- GiantsEye: Next.js frontend that proxies API calls to pcmEngine and provides a UI for portfolio building.

```mermaid
graph TB
subgraph "Frontend"
GE["GiantsEye<br/>Next.js App"]
end
subgraph "Backend"
PE["pcmEngine<br/>FastAPI"]
WC["WorkbookCache<br/>(in-memory)"]
end
subgraph "Data Processing"
AR["asinRanking<br/>CLI + SQLite"]
end
GE --> PE
PE --> WC
AR --> PE
```

**Diagram sources**
- [GiantsEye next.config.ts:1-15](file://GiantsEye/next.config.ts#L1-L15)
- [pcmEngine src/pcm_engine/main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [pcmEngine src/pcm_engine/services/workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)
- [asinRanking src/asin_ranking/cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)

**Section sources**
- [GiantsEye README.md:20-52](file://GiantsEye/README.md#L20-L52)
- [pcmEngine README.md:5-10](file://pcmEngine/README.md#L5-L10)
- [asinRanking README.md:1-15](file://asinRanking/README.md#L1-L15)

## Prerequisites
- Node.js and npm: Required for GiantsEye development server and build scripts.
- Python 3.11+: Required for pcmEngine and asinRanking.
- Git: Recommended for cloning and managing the repository.
- Operating system: Windows, macOS, or Linux.

Verification commands:
- Node.js: node --version
- npm: npm --version
- Python: python --version
- pip: pip --version

**Section sources**
- [GiantsEye package.json:1-39](file://GiantsEye/package.json#L1-L39)
- [pcmEngine pyproject.toml:9](file://pcmEngine/pyproject.toml#L9)
- [asinRanking pyproject.toml:10](file://asinRanking/pyproject.toml#L10)

## Installation
Follow the step-by-step installation for each component.

### Install asinRanking (Data Processing)
1. Create and activate a virtual environment:
   - python -m venv .venv
   - On Windows: .\.venv\Scripts\Activate.ps1
2. Install the package in editable mode:
   - pip install -e .

Environment variables:
- APP_HOME: Optional application home directory override.
- DB_PATH: Optional path to the SQLite database file.

Default locations:
- Database: ./data/asin_ranking.sqlite3
- Exports: ./exports/

**Section sources**
- [asinRanking README.md:16-28](file://asinRanking/README.md#L16-L28)
- [asinRanking pyproject.toml:1-28](file://asinRanking/pyproject.toml#L1-L28)
- [asinRanking src/asin_ranking/cli.py:142-146](file://asinRanking/src/asin_ranking/cli.py#L142-L146)

### Install pcmEngine (Backend API)
1. From the pcmEngine directory, install the package with development extras:
   - python -m pip install -e .[dev]
2. Verify installation:
   - pytest -q (to run tests)

Environment variables:
- PCM_HOST: API host address (default: 0.0.0.0)
- PCM_PORT: API port (default: 8000)
- PCM_CORS_ORIGINS: Comma-separated allowed origins (default: http://localhost:3000)
- PCM_CACHE_TTL_SECONDS: Cache TTL in seconds (default: 3600)
- PCM_CACHE_MAX_ENTRIES: Maximum cached workbooks (default: 5)
- PCM_MAX_FILE_SIZE_MB: Maximum uploaded file size (default: 50)
- PCM_LOG_LEVEL: Logging level (default: INFO)

**Section sources**
- [pcmEngine README.md:11-29](file://pcmEngine/README.md#L11-L29)
- [pcmEngine pyproject.toml:22-25](file://pcmEngine/pyproject.toml#L22-L25)
- [pcmEngine src/pcm_engine/config.py:9-25](file://pcmEngine/src/pcm_engine/config.py#L9-L25)

### Install GiantsEye (Frontend)
1. Navigate to the GiantsEye directory and install dependencies:
   - npm install
2. Scripts:
   - Development: npm run dev
   - Production build: npm run build
   - Production start: npm run start

Environment variables:
- PCM_ENGINE_URL: Backend API base URL (default: http://localhost:8000)

Proxy behavior:
- Requests to /api/v1/* are rewritten to the backend URL.

**Section sources**
- [GiantsEye README.md:5-18](file://GiantsEye/README.md#L5-L18)
- [GiantsEye package.json:5-10](file://GiantsEye/package.json#L5-L10)
- [GiantsEye next.config.ts:3-12](file://GiantsEye/next.config.ts#L3-L12)
- [GiantsEye lib/api.ts:19](file://GiantsEye/lib/api.ts#L19)

## Local Development Setup
Configure environment variables and start all components in the recommended order.

### asinRanking
1. Initialize the database:
   - asin-ranking init-db
2. Seed global category statistics (run once):
   - asin-ranking ref-seed-category-stats PATH_TO_CATEGORIES_XLSX --version YYYY-MM-DD
3. Import, analyze, and export:
   - asin-ranking import-dataset PATH_TO_CSV [--query PATH_TO_QUERY]
   - asin-ranking analyze --dataset-id ID
   - asin-ranking export-xlsx --run-id ID

End-to-end shortcut:
- asin-ranking run PATH_TO_CSV [--query PATH_TO_QUERY] [--name RUN_NAME]

**Section sources**
- [asinRanking README.md:24-48](file://asinRanking/README.md#L24-L48)
- [asinRanking src/asin_ranking/cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)

### pcmEngine
1. Start the API server:
   - uvicorn pcm_engine.main:app --reload --port 8000
2. Optional: Run tests:
   - pytest -q

**Section sources**
- [pcmEngine README.md:19-29](file://pcmEngine/README.md#L19-L29)
- [pcmEngine src/pcm_engine/main.py:45-53](file://pcmEngine/src/pcm_engine/main.py#L45-L53)

### GiantsEye
1. Start the development server:
   - npm run dev
2. Open the browser at http://localhost:3000

**Section sources**
- [GiantsEye README.md:13-17](file://GiantsEye/README.md#L13-L17)

## Initial Setup Verification
After installing and starting all components, verify the setup:

1. Confirm backend availability:
   - curl -sS http://localhost:8000/api/v1/health
2. Confirm frontend proxy:
   - curl -sS http://localhost:3000/api/v1/health (should proxy to backend)
3. Confirm database initialization:
   - asin-ranking init-db (should create database file)
4. Confirm CLI commands:
   - asin-ranking ref-list (lists reference sets)
   - asin-ranking list-datasets (lists imported datasets)
   - asin-ranking list-runs (lists scoring runs)

**Section sources**
- [pcmEngine README.md:31-54](file://pcmEngine/README.md#L31-L54)
- [GiantsEye lib/api.ts:48-51](file://GiantsEye/lib/api.ts#L48-L51)
- [asinRanking src/asin_ranking/cli.py:48-101](file://asinRanking/src/asin_ranking/cli.py#L48-L101)

## Basic Usage Examples
Run each component with practical examples.

### asinRanking
- Initialize database:
  - asin-ranking init-db
- Seed reference data:
  - asin-ranking ref-seed-category-stats ./data/categories.xlsx --version 2025-05-23
- Import dataset:
  - asin-ranking import-dataset ./data/dataset.csv --query ./data/query.txt --name sample-run
- Analyze:
  - asin-ranking analyze --dataset-id 1
- Export:
  - asin-ranking export-xlsx --run-id 1
- End-to-end:
  - asin-ranking run ./data/dataset.csv --query ./data/query.txt --name sample-run

**Section sources**
- [asinRanking README.md:24-48](file://asinRanking/README.md#L24-L48)
- [asinRanking src/asin_ranking/cli.py:130-139](file://asinRanking/src/asin_ranking/cli.py#L130-L139)

### pcmEngine
- Parse workbook:
  - curl -sS -X POST "http://localhost:8000/api/v1/workbooks/parse" -F "file=@PATH_TO_XLSX"
- Export portfolios:
  - curl -sS -X POST "http://localhost:8000/api/v1/portfolios/export" -H "Content-Type: application/json" -d '{...}' --output portfolios.xlsx

**Section sources**
- [pcmEngine README.md:31-54](file://pcmEngine/README.md#L31-L54)

### GiantsEye
- Start development:
  - npm run dev
- Access UI:
  - http://localhost:3000
- Upload workbook, apply filters, preview, build, and export portfolio.

**Section sources**
- [GiantsEye README.md:13-17](file://GiantsEye/README.md#L13-L17)

## Architecture Overview
The frontend proxies API calls to the backend, which caches parsed workbooks and orchestrates portfolio construction. The data processing pipeline generates scored workbooks consumed by the backend.

```mermaid
sequenceDiagram
participant FE as "GiantsEye Frontend"
participant API as "pcmEngine API"
participant CACHE as "WorkbookCache"
participant DB as "SQLite Database"
FE->>API : "GET /api/v1/health"
API-->>FE : "Healthy response"
FE->>API : "POST /api/v1/workbooks/parse"
API->>CACHE : "Store parsed workbook"
API-->>FE : "Workbook ID"
FE->>API : "POST /api/v1/portfolios/preview"
API->>CACHE : "Retrieve workbook"
API->>DB : "Lookup reference data"
API-->>FE : "Preview response"
FE->>API : "POST /api/v1/portfolios/export"
API->>CACHE : "Retrieve workbook"
API-->>FE : "Downloadable blob"
```

**Diagram sources**
- [GiantsEye next.config.ts:4-11](file://GiantsEye/next.config.ts#L4-L11)
- [GiantsEye lib/api.ts:48-124](file://GiantsEye/lib/api.ts#L48-L124)
- [pcmEngine src/pcm_engine/main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [pcmEngine src/pcm_engine/services/workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)
- [asinRanking src/asin_ranking/db.py:283-293](file://asinRanking/src/asin_ranking/db.py#L283-L293)

## Detailed Component Analysis

### asinRanking CLI and Database
- CLI supports initialization, reference seeding, dataset import, analysis, listing, and export commands.
- SQLite schema includes reference sets, datasets, normalized products, scoring runs, entity scores, brand scores, and exports.
- Migration support ensures schema updates across versions.

```mermaid
flowchart TD
Start(["CLI Command"]) --> InitDB["init-db"]
Start --> RefSeed["ref-seed-category-stats"]
Start --> Import["import-dataset"]
Start --> Analyze["analyze"]
Start --> List["list-*"]
Start --> Export["export-*"]
Import --> Analyze
Analyze --> Export
RefSeed --> Analyze
```

**Diagram sources**
- [asinRanking src/asin_ranking/cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- [asinRanking src/asin_ranking/db.py:10-264](file://asinRanking/src/asin_ranking/db.py#L10-L264)

**Section sources**
- [asinRanking src/asin_ranking/cli.py:28-140](file://asinRanking/src/asin_ranking/cli.py#L28-L140)
- [asinRanking src/asin_ranking/db.py:275-293](file://asinRanking/src/asin_ranking/db.py#L275-L293)

### pcmEngine API and Configuration
- FastAPI app with CORS middleware and routers for health, workbooks, and portfolios.
- Settings loaded from environment variables with defaults.
- In-memory workbook cache with TTL and LRU eviction.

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
class WorkbookCache {
+put(workbook)
+get(workbook_id) ParsedWorkbook
+cached_workbooks_count() int
}
class FastAPIApp {
+create_app() FastAPI
+run()
}
Settings <.. FastAPIApp : "loaded by"
WorkbookCache <.. FastAPIApp : "used by"
```

**Diagram sources**
- [pcmEngine src/pcm_engine/config.py:9-25](file://pcmEngine/src/pcm_engine/config.py#L9-L25)
- [pcmEngine src/pcm_engine/services/workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)
- [pcmEngine src/pcm_engine/main.py:15-53](file://pcmEngine/src/pcm_engine/main.py#L15-L53)

**Section sources**
- [pcmEngine src/pcm_engine/main.py:15-53](file://pcmEngine/src/pcm_engine/main.py#L15-L53)
- [pcmEngine src/pcm_engine/config.py:9-25](file://pcmEngine/src/pcm_engine/config.py#L9-L25)
- [pcmEngine src/pcm_engine/services/workbook_cache.py:19-88](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L88)

### GiantsEye Proxy and API Client
- Next.js rewrites /api/v1/* to the backend URL.
- Typed API client wraps health, workbook, and portfolio endpoints.
- Error handling for API responses.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Next as "Next.js Rewrites"
participant Backend as "pcmEngine"
Browser->>Next : "GET /api/v1/health"
Next->>Backend : "Rewrite to PCM_ENGINE_URL/api/v1/health"
Backend-->>Next : "JSON response"
Next-->>Browser : "Proxied response"
```

**Diagram sources**
- [GiantsEye next.config.ts:4-11](file://GiantsEye/next.config.ts#L4-L11)
- [GiantsEye lib/api.ts:48-51](file://GiantsEye/lib/api.ts#L48-L51)

**Section sources**
- [GiantsEye next.config.ts:3-12](file://GiantsEye/next.config.ts#L3-L12)
- [GiantsEye lib/api.ts:19-140](file://GiantsEye/lib/api.ts#L19-L140)

## Dependency Analysis
- Frontend depends on Next.js, React, TypeScript, Tailwind CSS, and the backend API.
- Backend depends on FastAPI, Pydantic, Uvicorn, and exposes routes for health, workbooks, and portfolios.
- Data processing depends on pandas, openpyxl, XlsxWriter, and sqlite3.

```mermaid
graph LR
GE["GiantsEye"] --> API["pcmEngine API"]
AR["asinRanking"] --> DB["SQLite"]
API --> DB
GE --> API
```

**Diagram sources**
- [GiantsEye package.json:11-37](file://GiantsEye/package.json#L11-L37)
- [pcmEngine pyproject.toml:10-20](file://pcmEngine/pyproject.toml#L10-L20)
- [asinRanking pyproject.toml:11-18](file://asinRanking/pyproject.toml#L11-L18)

**Section sources**
- [GiantsEye package.json:11-37](file://GiantsEye/package.json#L11-L37)
- [pcmEngine pyproject.toml:10-20](file://pcmEngine/pyproject.toml#L10-L20)
- [asinRanking pyproject.toml:11-18](file://asinRanking/pyproject.toml#L11-L18)

## Performance Considerations
- Backend caching: Adjust cache TTL and max entries via environment variables to balance memory usage and speed.
- File size limits: Configure maximum file uploads to prevent resource exhaustion.
- Database migrations: Schema updates are applied automatically; ensure backups before upgrades.
- Frontend proxy: Keep PCM_ENGINE_URL aligned with backend deployment to avoid latency and CORS issues.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:

- Backend not reachable:
  - Verify pcmEngine is running on the expected port.
  - Check CORS origins configuration if the frontend cannot reach the backend.
- Frontend proxy errors:
  - Ensure PCM_ENGINE_URL is set correctly in the frontend environment.
  - Confirm Next.js rewrites are active.
- Database initialization failures:
  - Run asin-ranking init-db to create the database file.
  - Check file permissions for the data directory.
- CLI command errors:
  - Validate paths to CSV and query files.
  - Confirm dataset and run IDs exist before exporting.
- Large uploads:
  - Increase PCM_MAX_FILE_SIZE_MB if necessary.
- Cache-related issues:
  - Clear cache by restarting the backend or adjusting cache settings.

**Section sources**
- [pcmEngine src/pcm_engine/config.py:12-18](file://pcmEngine/src/pcm_engine/config.py#L12-L18)
- [pcmEngine src/pcm_engine/main.py:22-28](file://pcmEngine/src/pcm_engine/main.py#L22-L28)
- [GiantsEye next.config.ts:8](file://GiantsEye/next.config.ts#L8)
- [asinRanking src/asin_ranking/cli.py:28-32](file://asinRanking/src/asin_ranking/cli.py#L28-L32)

## Quick Start Workflow
Complete workflow from data upload to portfolio export:

1. Prepare data:
   - Place Keepa CSV and optional query file in the data directory.
2. asinRanking:
   - Initialize database: asin-ranking init-db
   - Seed reference: asin-ranking ref-seed-category-stats ./data/categories.xlsx --version 2025-05-23
   - Import dataset: asin-ranking import-dataset ./data/dataset.csv --query ./data/query.txt --name sample-run
   - Analyze: asin-ranking analyze --dataset-id 1
   - Export: asin-ranking export-xlsx --run-id 1
3. pcmEngine:
   - Start API: uvicorn pcm_engine.main:app --reload --port 8000
   - Parse workbook: curl -X POST "http://localhost:8000/api/v1/workbooks/parse" -F "file=@./exports/run-1.xlsx"
   - Export portfolio: curl -X POST "http://localhost:8000/api/v1/portfolios/export" -H "Content-Type: application/json" -d '{...}' --output portfolios.xlsx
4. GiantsEye:
   - Start frontend: npm run dev
   - Open http://localhost:3000
   - Upload the exported workbook, apply filters, preview, build, and export.

**Section sources**
- [asinRanking README.md:24-48](file://asinRanking/README.md#L24-L48)
- [pcmEngine README.md:31-54](file://pcmEngine/README.md#L31-L54)
- [GiantsEye README.md:13-17](file://GiantsEye/README.md#L13-L17)

## Conclusion
You now have the Arstl Scoring Project components installed and configured for local development. Use the quick start workflow to process data through asinRanking, expose results via pcmEngine, and build and export portfolios using GiantsEye. For production deployments, adjust environment variables, secure CORS origins, and monitor cache and database performance.