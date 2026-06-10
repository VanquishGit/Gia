# Project Overview

<cite>
**Referenced Files in This Document**
- [GiantsEye README](file://GiantsEye/README.md)
- [GiantsEye PortfolioBuilder](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [GiantsEye API client](file://GiantsEye/lib/api.ts)
- [GiantsEye FilterPanel](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [asinRanking README](file://asinRanking/README.md)
- [asinRanking scoring](file://asinRanking/src/asin_ranking/scoring.py)
- [asinRanking ingest](file://asinRanking/src/asin_ranking/ingest.py)
- [pcmEngine README](file://pcmEngine/README.md)
- [pcmEngine ARCHITECTURE](file://pcmEngine/docs/ARCHITECTURE.md)
- [pcmEngine main](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine portfolio engine](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [pcmEngine workbook parser](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [pcmEngine brand scoring](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [pcmEngine filtering](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [pcmEngine ranking](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [pcmEngine portfolio schemas](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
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
Arstl Scoring Project is a full-stack application designed for Amazon wholesale portfolio construction and analysis. It integrates three interconnected modules:
- GiantsEye: Next.js frontend for workbook upload, filtering, portfolio building, and export
- pcmEngine: FastAPI backend that parses scored workbooks and constructs optimized portfolios
- asinRanking: Data processing service that ingests Keepa datasets, computes multi-factor ASIN scores, and exports structured workbooks

The system enables end-to-end workflows from Keepa data ingestion to portfolio export, with deterministic portfolio math, rich filtering, and a modern React UI.

## Project Structure
The repository is organized into three primary modules with clear separation of concerns:
- GiantsEye: React/Next.js frontend with shadcn/ui components, TypeScript types, and a portfolio builder workflow
- pcmEngine: Python FastAPI backend with layered architecture (API, services, core logic, schemas)
- asinRanking: Python CLI/data pipeline for Keepa dataset ingestion, scoring, and workbook export

```mermaid
graph TB
subgraph "GiantsEye Frontend"
FE_API["Next.js API Client<br/>lib/api.ts"]
FE_UI["Portfolio Builder<br/>app/portfolio/PortfolioBuilder.tsx"]
FE_FILTER["Filter Panel<br/>components/portfolio/filter-panel.tsx"]
end
subgraph "pcmEngine Backend"
BE_MAIN["FastAPI App<br/>src/pcm_engine/main.py"]
BE_PARSER["Workbook Parser<br/>services/workbook_parser.py"]
BE_ORCH["Portfolio Engine<br/>services/portfolio_engine.py"]
BE_CORE["Core Logic<br/>core/*"]
end
subgraph "asinRanking Pipeline"
AR_INGEST["Keepa Ingest<br/>src/asin_ranking/ingest.py"]
AR_SCORE["Scoring Engine<br/>src/asin_ranking/scoring.py"]
end
FE_API --> BE_MAIN
FE_UI --> FE_API
FE_FILTER --> FE_UI
BE_MAIN --> BE_PARSER
BE_MAIN --> BE_ORCH
BE_ORCH --> BE_CORE
AR_INGEST --> AR_SCORE
```

**Diagram sources**
- [pcmEngine main:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [pcmEngine workbook parser:151-200](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L200)
- [pcmEngine portfolio engine:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [GiantsEye API client:19-140](file://GiantsEye/lib/api.ts#L19-L140)
- [GiantsEye PortfolioBuilder:17-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L17-L124)
- [asinRanking ingest:137-200](file://asinRanking/src/asin_ranking/ingest.py#L137-L200)
- [asinRanking scoring:731-800](file://asinRanking/src/asin_ranking/scoring.py#L731-L800)

**Section sources**
- [GiantsEye README:20-52](file://GiantsEye/README.md#L20-L52)
- [pcmEngine docs ARCHITECTURE:34-68](file://pcmEngine/docs/ARCHITECTURE.md#L34-L68)
- [asinRanking README:1-52](file://asinRanking/README.md#L1-L52)

## Core Components
This section introduces the three pillars of the system and their roles in the workflow.

- asinRanking (Data Processing)
  - Imports Keepa CSV datasets and optional query files
  - Normalizes raw rows into a canonical schema and persists to SQLite
  - Computes derived metrics, ASIN scores, and brand aggregations
  - Exports a standardized workbook with scored products and brand analysis
  - Provides CLI commands for initialization, seeding reference data, and end-to-end runs

- pcmEngine (Backend)
  - FastAPI service exposing endpoints for workbook inspection, parsing, portfolio preview/build, and export
  - Orchestrates filtering, grouping, scoring, ranking, and greedy selection
  - Returns JSON responses or streams XLSX exports
  - Maintains in-memory workbook cache for efficient reuse

- GiantsEye (Frontend)
  - Uploads scored workbooks and previews results
  - Applies granular filters (budget, MOQ, concentration, allow/block lists, numeric ranges)
  - Builds and exports portfolios with live counts and preset management
  - Mirrors backend schemas for type safety and consistent contracts

**Section sources**
- [asinRanking README:3-14](file://asinRanking/README.md#L3-L14)
- [pcmEngine README:1-61](file://pcmEngine/README.md#L1-L61)
- [GiantsEye README:54-108](file://GiantsEye/README.md#L54-L108)

## Architecture Overview
The system follows a client-server pattern with a typed API contract and deterministic computation layers.

```mermaid
sequenceDiagram
participant User as "User"
participant FE as "GiantsEye Frontend"
participant API as "pcmEngine API"
participant SVC as "Portfolio Engine"
participant CORE as "Core Logic"
User->>FE : Upload scored workbook
FE->>API : POST /api/v1/workbooks/parse
API->>SVC : Parse workbook bytes
SVC->>SVC : Build cache entry
SVC-->>API : ParseWorkbookResponse
API-->>FE : ParseWorkbookResponse
User->>FE : Configure filters + construction params
FE->>API : POST /api/v1/portfolios/build
API->>SVC : build_portfolios(...)
SVC->>CORE : apply_hard_exclusions
SVC->>CORE : apply_parameter_filters
SVC->>CORE : group_brands_in_universe
SVC->>CORE : compute_brand_portfolio_fit
SVC->>CORE : rank_brands
SVC->>CORE : greedy_select
SVC-->>API : BuildResponse
API-->>FE : BuildResponse
User->>FE : Export XLSX
FE->>API : POST /api/v1/portfolios/export
API-->>FE : XLSX Blob
```

**Diagram sources**
- [pcmEngine ARCHITECTURE:13-31](file://pcmEngine/docs/ARCHITECTURE.md#L13-L31)
- [pcmEngine portfolio engine:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [pcmEngine filtering:70-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L186)
- [pcmEngine ranking:33-100](file://pcmEngine/src/pcm_engine/core/ranking.py#L33-L100)
- [pcmEngine workbook parser:151-200](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L200)
- [GiantsEye API client:68-124](file://GiantsEye/lib/api.ts#L68-L124)

## Detailed Component Analysis

### Multi-Factor ASIN Scoring Methodology
The asinRanking module computes a composite score across four pillars with risk adjustments:
- Demand: root/sub BSR percentiles, monthly sales, and rank drops
- Competition: top-seller percentage, winner count, flipability, and FBA match
- Economics: fee ratio, price coefficient of variation, price floor risk, and weight efficiency
- Listing: perceived quality (rating × log(review count)), review momentum, A+ content, and brand store presence

Derived metrics include supply risk flags, PL/brand alignment, and category resolution using reference data. Final ASIN score is adjusted by a risk multiplier and ranked within categories.

```mermaid
flowchart TD
Start(["Start ASIN Scoring"]) --> LoadData["Load normalized products<br/>and reference data"]
LoadData --> Aggregate["Aggregate variations<br/>(parent ASIN)"]
Aggregate --> Derive["Compute derived fields<br/>(percentiles, ratios, flags)"]
Derive --> Pillars["Compute pillar scores<br/>(demand, competition, economics, listing)"]
Pillars --> Composite["Composite score<br/>weighted average"]
Composite --> Risk["Apply risk multiplier"]
Risk --> Rank["Rank within category<br/>and compute brand aggregates"]
Rank --> End(["Export workbook and metrics"])
```

**Diagram sources**
- [asinRanking scoring:490-601](file://asinRanking/src/asin_ranking/scoring.py#L490-L601)
- [asinRanking scoring:731-800](file://asinRanking/src/asin_ranking/scoring.py#L731-L800)
- [asinRanking scoring:603-718](file://asinRanking/src/asin_ranking/scoring.py#L603-L718)

**Section sources**
- [asinRanking scoring:25-30](file://asinRanking/src/asin_ranking/scoring.py#L25-L30)
- [asinRanking scoring:525-562](file://asinRanking/src/asin_ranking/scoring.py#L525-L562)
- [asinRanking scoring:772-778](file://asinRanking/src/asin_ranking/scoring.py#L772-L778)

### Portfolio Optimization Capabilities
The pcmEngine orchestrates portfolio construction with:
- Deterministic filtering (hard exclusions, parameter ranges)
- Universe grouping (category or subcategory)
- Brand scoring using six factors: brand quality, consistency, revenue potential, accessibility, breadth, and risk profile
- Ranking with tie-break rules and greedy selection constrained by budget, MOQ, concentration, and brand limits

```mermaid
flowchart TD
A["Products + Brand Analysis"] --> B["Hard exclusions"]
B --> C["Parameter range filters"]
C --> D["Universe grouping"]
D --> E["Brand aggregation"]
E --> F["Brand fit scoring"]
F --> G["Ranking (tie-break rules)"]
G --> H["Greedy selection<br/>(budget, concentration, limits)"]
H --> I["Portfolio summary<br/>(cost, revenue, risk)"]
```

**Diagram sources**
- [pcmEngine filtering:70-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L186)
- [pcmEngine brand scoring:28-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L28-L125)
- [pcmEngine ranking:33-100](file://pcmEngine/src/pcm_engine/core/ranking.py#L33-L100)
- [pcmEngine portfolio engine:172-279](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L172-L279)

**Section sources**
- [pcmEngine brand scoring:28-125](file://pcmEngine/src/pcm_engine/core/brand_scoring.py#L28-L125)
- [pcmEngine ranking:9-31](file://pcmEngine/src/pcm_engine/core/ranking.py#L9-L31)
- [pcmEngine portfolio engine:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)

### Integration Patterns and Contracts
- API Contract: Pydantic models define request/response shapes for workbook parsing and portfolio operations
- Type Safety: GiantsEye mirrors backend schemas in TypeScript for compile-time validation
- Proxy Routing: Frontend calls Next.js rewrites to avoid CORS during development
- Deterministic Parsing: Workbook parser detects sheets, maps headers, and validates required fields

```mermaid
classDiagram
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
+DiagnosticEntry[] diagnostics
}
class ConstructionParameters {
+float budget
+float purchase_discount
+int moq
+float max_concentration_pct
+int? max_asins_per_brand
}
PortfolioRequest --> ConstructionParameters : "contains"
BuildResponse --> PortfolioRequest : "includes"
```

**Diagram sources**
- [pcmEngine portfolio schemas:30-114](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L30-L114)

**Section sources**
- [pcmEngine portfolio schemas:12-41](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L12-L41)
- [GiantsEye API client:8-17](file://GiantsEye/lib/api.ts#L8-L17)
- [pcmEngine workbook parser:151-200](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L200)

### Practical Workflow Examples
End-to-end example: Keepa dataset to exported portfolio
1) Data ingestion and scoring
- Initialize asinRanking database and seed category reference data
- Import Keepa CSV dataset and optional query file
- Run analysis and export a scored workbook

2) Portfolio construction
- Start pcmEngine backend
- Start GiantsEye frontend
- Upload the scored workbook
- Configure filters and construction parameters
- Build portfolio and export XLSX

```mermaid
sequenceDiagram
participant AR as "asinRanking CLI"
participant FS as "SQLite/Exports"
participant BE as "pcmEngine"
participant FE as "GiantsEye"
AR->>FS : init-db, ref-seed-category-stats
AR->>FS : import-dataset + analyze + export-xlsx
BE->>BE : uvicorn pcm_engine.main : app
FE->>BE : POST /api/v1/workbooks/parse
FE->>BE : POST /api/v1/portfolios/build
FE->>BE : POST /api/v1/portfolios/export
BE-->>FE : XLSX Blob
```

**Diagram sources**
- [asinRanking README:24-48](file://asinRanking/README.md#L24-L48)
- [pcmEngine README:19-54](file://pcmEngine/README.md#L19-L54)
- [GiantsEye README:5-18](file://GiantsEye/README.md#L5-L18)

**Section sources**
- [asinRanking README:16-48](file://asinRanking/README.md#L16-L48)
- [pcmEngine README:19-54](file://pcmEngine/README.md#L19-L54)
- [GiantsEye README:5-18](file://GiantsEye/README.md#L5-L18)

## Dependency Analysis
The modules interact through well-defined contracts and layers:
- asinRanking depends on SQLite and CSV/JSON utilities to normalize and score data
- pcmEngine depends on openpyxl for workbook parsing and xlsxwriter for export
- GiantsEye depends on the typed API client and shared schemas for type safety

```mermaid
graph LR
AR_INGEST["asinRanking ingest.py"] --> AR_DB["SQLite"]
AR_SCORE["asinRanking scoring.py"] --> AR_DB
AR_DB --> AR_EXPORT["Workbook Export"]
FE_API["GiantsEye api.ts"] --> BE_MAIN["pcmEngine main.py"]
BE_MAIN --> BE_PARSER["workbook_parser.py"]
BE_MAIN --> BE_ORCH["portfolio_engine.py"]
BE_ORCH --> BE_CORE["core/*"]
BE_ORCH --> BE_SCHEMA["schemas/portfolio.py"]
```

**Diagram sources**
- [asinRanking ingest:137-200](file://asinRanking/src/asin_ranking/ingest.py#L137-L200)
- [asinRanking scoring:731-800](file://asinRanking/src/asin_ranking/scoring.py#L731-L800)
- [pcmEngine main:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [pcmEngine workbook parser:151-200](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L200)
- [pcmEngine portfolio engine:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [pcmEngine portfolio schemas:30-114](file://pcmEngine/src/pcm_engine/schemas/portfolio.py#L30-L114)
- [GiantsEye API client:19-140](file://GiantsEye/lib/api.ts#L19-L140)

**Section sources**
- [pcmEngine docs ARCHITECTURE:123-169](file://pcmEngine/docs/ARCHITECTURE.md#L123-L169)
- [pcmEngine main:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)

## Performance Considerations
- Deterministic parsing and caching: pcmEngine caches parsed workbooks in memory to avoid repeated parsing
- Efficient filtering: Hard exclusions and parameter filters prune the dataset early in the pipeline
- Greedy selection: Budget and concentration constraints reduce search space and improve throughput
- Frontend responsiveness: Live counts and preset management minimize unnecessary rebuilds

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and remedies:
- Missing required columns in workbook: Workbook parser validates canonical fields and raises explicit errors if missing
- Empty or incompatible sheets: Parser attempts fallback detection and logs warnings
- Build failures: Frontend surfaces API errors with status and detail; inspect backend logs for stack traces
- Export problems: Verify portfolio build completed successfully before export; confirm workbook_id matches cache

**Section sources**
- [pcmEngine workbook parser:161-173](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L161-L173)
- [pcmEngine workbook parser:41-75](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L41-L75)
- [GiantsEye API client:21-44](file://GiantsEye/lib/api.ts#L21-L44)

## Conclusion
Arstl Scoring Project delivers a cohesive solution for Amazon wholesale portfolio construction:
- asinRanking transforms Keepa datasets into standardized, scored workbooks
- pcmEngine applies deterministic, configurable portfolio math with rich diagnostics
- GiantsEye provides an intuitive UI for workbook upload, filtering, and export

The modular architecture, typed contracts, and clear separation of concerns enable maintainability, extensibility, and reliable operation across data ingestion, analysis, and portfolio optimization.