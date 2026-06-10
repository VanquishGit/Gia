# Core Features

<cite>
**Referenced Files in This Document**
- [README.md](file://pcmEngine/README.md)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [page.tsx](file://GiantsEye/app/portfolio/page.tsx)
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [types.ts](file://GiantsEye/lib/types.ts)
- [utils.ts](file://GiantsEye/lib/utils.ts)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)
- [page.tsx](file://GiantsEye/app/docs/page.tsx)
- [page.tsx](file://GiantsEye/app/settings/page.tsx)
- [page.tsx](file://GiantsEye/app/exports/page.tsx)
- [layout.tsx](file://GiantsEye/app/layout.tsx)
- [CLI_REFERENCE.md](file://asinRanking/CLI_REFERENCE.md)
- [README.md](file://asinRanking/README.md)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [analytics.py](file://asinRanking/src/asin_ranking/analytics.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)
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
This document describes the core features of the Arstl Scoring Project, focusing on:
- Multi-factor ASIN scoring with six factors: brand quality, consistency, revenue potential, accessibility, breadth, and risk profile
- Portfolio construction engine with budget optimization and diversification constraints
- Workbook management system for Excel ingestion, schema validation, and data parsing
- Interactive portfolio builder with real-time preview
- Export functionality with XLSX generation and reporting
It also provides practical usage examples, configuration options, integration patterns, and performance/scalability considerations.

## Project Structure
The project is organized into three primary subsystems:
- pcmEngine: Python backend service implementing workbook ingestion, scoring, portfolio construction, and export
- asinRanking: Python module for ASIN-level analytics and export utilities
- GiantsEye: Next.js frontend providing an interactive UI for workbook upload, filtering, portfolio building, and exporting

```mermaid
graph TB
FE["GiantsEye Frontend<br/>Next.js App"] --> API["pcmEngine REST API"]
API --> WBParser["Workbook Parser<br/>Excel ingestion + validation"]
API --> BrandScore["Brand Scoring Engine"]
API --> Ranking["Ranking & Grouping"]
API --> Portfolio["Portfolio Construction Engine"]
API --> Export["XLSX Exporter"]
API --> Cache["Workbook Cache"]
BE["asinRanking Module<br/>Analytics + Export"] --> API
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

**Section sources**
- [README.md](file://pcmEngine/README.md)
- [layout.tsx](file://GiantsEye/app/layout.tsx)

## Core Components
- Multi-factor ASIN scoring: Implements six scoring dimensions and aggregation logic
- Portfolio construction: Budget allocation and diversification constraints
- Workbook management: Excel ingestion, schema validation, and parsing
- Interactive portfolio builder: Real-time filtering, preview, and export
- Export pipeline: XLSX generation and reporting

**Section sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Architecture Overview
The system integrates a frontend built with Next.js and a backend REST API written in Python. The backend orchestrates workbook ingestion, scoring, ranking, grouping, portfolio construction, and export. The frontend provides interactive controls for upload, filtering, and real-time preview.

```mermaid
graph TB
subgraph "Frontend (GiantsEye)"
FE_Layout["App Layout"]
FE_Portfolio["Portfolio Builder Page"]
FE_Upload["File Upload Panel"]
FE_Filter["Filter Panel"]
FE_Results["Results Panel"]
FE_API["API Client"]
end
subgraph "Backend (pcmEngine)"
API_Root["REST API Routes"]
R_Workbook["routes_workbooks.py"]
R_Portfolio["routes_portfolios.py"]
S_Parser["workbook_parser.py"]
S_Cache["workbook_cache.py"]
C_Score["brand_scoring.py"]
C_Rank["ranking.py"]
C_Group["grouping.py"]
C_Filter["filtering.py"]
S_Portfolio["portfolio_engine.py"]
S_Export["xlsx_exporter.py"]
end
FE_Layout --> FE_Portfolio
FE_Portfolio --> FE_Upload
FE_Portfolio --> FE_Filter
FE_Portfolio --> FE_Results
FE_API --> API_Root
API_Root --> R_Workbook
API_Root --> R_Portfolio
R_Workbook --> S_Parser
R_Workbook --> S_Cache
R_Portfolio --> S_Portfolio
R_Portfolio --> S_Export
S_Parser --> C_Score
S_Parser --> C_Rank
S_Parser --> C_Group
S_Parser --> C_Filter
```

**Diagram sources**
- [layout.tsx](file://GiantsEye/app/layout.tsx)
- [page.tsx](file://GiantsEye/app/portfolio/page.tsx)
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Detailed Component Analysis

### Multi-Factor ASIN Scoring System
Implements six scoring factors:
- Brand quality
- Consistency
- Revenue potential
- Accessibility
- Breadth
- Risk profile

Processing pipeline:
- Column mapping and type coercion normalize raw inputs
- Brand scoring computes factor scores
- Ranking aggregates and ranks ASINs
- Grouping organizes results by categories
- Filtering applies user-defined constraints

```mermaid
flowchart TD
Start(["Workbook Parsed"]) --> Map["Column Mapping + Type Coercion"]
Map --> Brand["Brand Quality Score"]
Brand --> Consistency["Consistency Score"]
Consistency --> Revenue["Revenue Potential Score"]
Revenue --> Access["Accessibility Score"]
Access --> Breadth["Breadth Score"]
Breadth --> Risk["Risk Profile Score"]
Risk --> Rank["Ranking Aggregation"]
Rank --> Group["Grouping"]
Group --> Filter["Filtering"]
Filter --> End(["Scoring Results"])
```

**Diagram sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)

**Section sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)

### Portfolio Construction Engine
The portfolio engine optimizes allocations under budget and diversification constraints. It consumes scored ASINs and produces an optimized portfolio with metrics and constraints applied.

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "routes_portfolios.py"
participant PE as "portfolio_engine.py"
participant EX as "xlsx_exporter.py"
FE->>API : "POST /portfolios/build"
API->>PE : "construct_portfolio(scored_asins, constraints)"
PE-->>API : "portfolio_result"
API-->>FE : "portfolio_result"
FE->>API : "GET /portfolios/export"
API->>EX : "generate_xlsx(portfolio_result)"
EX-->>API : "xlsx_bytes"
API-->>FE : "xlsx_download"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### Workbook Management System
Handles Excel ingestion, schema validation, and data parsing:
- Upload via frontend panel
- Backend route validates schema and parses workbook
- Metadata builder enriches parsed data
- Workbook cache stores intermediate state

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "routes_workbooks.py"
participant WP as "workbook_parser.py"
participant MB as "metadata_builder.py"
participant WC as "workbook_cache.py"
FE->>API : "POST /workbooks/upload"
API->>WP : "parse_excel(file)"
WP->>MB : "build_metadata(parsed_data)"
MB-->>WP : "enriched_data"
WP->>WC : "store(worksheet_key, enriched_data)"
WC-->>API : "stored_key"
API-->>FE : "upload_success"
FE->>API : "GET /workbooks/{key}"
API->>WC : "retrieve(worksheet_key)"
WC-->>API : "parsed_data"
API-->>FE : "parsed_data"
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

### Interactive Portfolio Builder
Real-time preview and filtering:
- Upload panel for workbook selection
- Filter panel for constraints and selections
- Results panel displays filtered and ranked ASINs
- Build loader indicates processing state
- Context manages shared filter state

```mermaid
flowchart TD
U["Upload Panel"] --> F["Filter Panel"]
F --> R["Results Panel"]
R --> L["Build Loader"]
F --> Ctx["Filter Context"]
Ctx --> R
R --> E["Export Button"]
```

**Diagram sources**
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)

**Section sources**
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [types.ts](file://GiantsEye/lib/types.ts)
- [utils.ts](file://GiantsEye/lib/utils.ts)

### Export Functionality
Generates XLSX reports from portfolio results:
- Backend exporter transforms portfolio data into spreadsheet format
- Frontend triggers export and downloads generated file

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "routes_portfolios.py"
participant EX as "xlsx_exporter.py"
FE->>API : "GET /portfolios/export"
API->>EX : "generate_xlsx(portfolio_result)"
EX-->>API : "xlsx_bytes"
API-->>FE : "xlsx_download"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [page.tsx](file://GiantsEye/app/exports/page.tsx)

### Practical Examples and Integration Patterns
- Multi-factor scoring
  - Configure factor weights and thresholds in the scoring module
  - Apply filters to narrow datasets prior to ranking
  - Example path: [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- Portfolio construction
  - Define budget and diversification constraints in the portfolio schema
  - Trigger build via the portfolio API route
  - Example path: [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- Workbook management
  - Upload Excel via the frontend upload panel
  - Retrieve parsed data from the workbook API route
  - Example path: [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- Interactive builder
  - Use filter context to manage selections
  - Preview results in real-time as filters change
  - Example path: [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- Export
  - Call the export endpoint after building a portfolio
  - Example path: [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

**Section sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

## Dependency Analysis
Key internal dependencies:
- API routes depend on services and schemas
- Services depend on core modules for processing
- Frontend depends on API client and shared types

```mermaid
graph LR
RWork["routes_workbooks.py"] --> WParse["workbook_parser.py"]
RWork --> WCache["workbook_cache.py"]
RPort["routes_portfolios.py"] --> PEng["portfolio_engine.py"]
RPort --> XExp["xlsx_exporter.py"]
WParse --> Brand["brand_scoring.py"]
WParse --> Rank["ranking.py"]
WParse --> Group["grouping.py"]
WParse --> Filter["filtering.py"]
FE["frontend pages/components"] --> API["api.ts"]
API --> RWork
API --> RPort
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [api.ts](file://GiantsEye/lib/api.ts)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [api.ts](file://GiantsEye/lib/api.ts)

## Performance Considerations
- Workbook parsing
  - Batch process worksheets and cache intermediate results to avoid repeated computation
  - Use streaming or chunked reads for very large Excel files
- Scoring pipeline
  - Parallelize independent factor computations where feasible
  - Precompute derived metrics to reduce repeated calculations
- Portfolio construction
  - Use efficient optimization libraries and limit search space with pre-filtering
  - Cache frequently accessed scored datasets
- Frontend
  - Debounce filter updates to reduce API calls
  - Virtualize long result lists to improve rendering performance
- Export
  - Stream XLSX generation to reduce memory footprint
  - Compress or split large exports into multiple sheets

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Workbook upload fails
  - Verify Excel schema matches expected columns and types
  - Check workbook cache storage permissions and capacity
  - Example path: [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- Scoring errors
  - Confirm column mapping and type coercion rules align with data
  - Validate brand scoring thresholds and factor weights
  - Example path: [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- Portfolio build issues
  - Review constraints and budget limits
  - Ensure sufficient diversity across selected categories
  - Example path: [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- Export failures
  - Inspect XLSX exporter logs and memory usage
  - Reduce dataset size or adjust export format
  - Example path: [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- Frontend responsiveness
  - Monitor API latency and implement retry/backoff
  - Use loaders and skeletons during heavy computations
  - Example path: [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)

## Conclusion
The Arstl Scoring Project combines a robust backend scoring and portfolio engine with a responsive frontend for workbook ingestion, filtering, and export. By leveraging modular core components, schema-driven validation, and efficient caching, the system supports scalable multi-factor ASIN scoring and portfolio construction workflows.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices
- Additional backend references
  - [README.md](file://pcmEngine/README.md)
  - [CLI_REFERENCE.md](file://asinRanking/CLI_REFERENCE.md)
  - [README.md](file://asinRanking/README.md)
- Backend modules
  - [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
  - [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
  - [export.py](file://asinRanking/src/asin_ranking/export.py)
  - [db.py](file://asinRanking/src/asin_ranking/db.py)
  - [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
  - [config.py](file://asinRanking/src/asin_ranking/config.py)
  - [analytics.py](file://asinRanking/src/asin_ranking/analytics.py)
  - [approval.py](file://asinRanking/src/asin_ranking/approval.py)
  - [reference.py](file://asinRanking/src/asin_ranking/reference.py)
- Frontend pages and components
  - [page.tsx](file://GiantsEye/app/docs/page.tsx)
  - [page.tsx](file://GiantsEye/app/settings/page.tsx)
  - [page.tsx](file://GiantsEye/app/exports/page.tsx)
  - [page.tsx](file://GiantsEye/app/portfolio/page.tsx)
  - [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
  - [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
  - [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
  - [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
  - [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
  - [api.ts](file://GiantsEye/lib/api.ts)
  - [types.ts](file://GiantsEye/lib/types.ts)
  - [utils.ts](file://GiantsEye/lib/utils.ts)
  - [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)
- Backend schemas
  - [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
  - [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
  - [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
  - [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)