# Portfolio Construction API

<cite>
**Referenced Files in This Document**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [api.md](file://pcmEngine/docs/api.md)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)
- [main.py](file://pcmEngine/src/pcm_engine/main.py)
- [api.ts](file://GiantsEye/lib/api.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)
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
This document describes the Portfolio Construction API, focusing on interactive portfolio building, preview workflows, and automated export capabilities. It explains the portfolio optimization algorithm, constraint satisfaction logic, scoring mechanisms, and the XLSX export pipeline. Practical examples demonstrate both interactive builder flows and batch export scenarios.

## Project Structure
The Portfolio Construction API lives in the pcmEngine service and integrates with the GiantsEye frontend via typed requests/responses and a cohesive export pipeline.

```mermaid
graph TB
FE["GiantsEye Frontend<br/>api.ts, PortfolioBuilder.tsx"] --> API["FastAPI Routes<br/>routes_portfolios.py"]
API --> Engine["Portfolio Engine<br/>portfolio_engine.py"]
Engine --> Exporter["XLSX Exporter<br/>xlsx_exporter.py"]
API --> Schemas["Request/Response Schemas<br/>schemas/portfolio.py"]
API --> Main["Application Factory<br/>main.py"]
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [main.py](file://pcmEngine/src/pcm_engine/main.py)
- [api.ts](file://GiantsEye/lib/api.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)

**Section sources**
- [main.py](file://pcmEngine/src/pcm_engine/main.py)
- [api.md](file://pcmEngine/docs/api.md)

## Core Components
- Portfolio endpoints: preview, build, and export
- Portfolio engine: filtering, grouping, scoring, ranking, and greedy selection
- XLSX exporter: workbook generation with formatting and templates
- Request/response schemas: strongly typed contracts for all endpoints
- Frontend integration: builders, loaders, and export actions

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [api.md](file://pcmEngine/docs/api.md)

## Architecture Overview
The API exposes three primary endpoints:
- POST /api/v1/portfolios/preview: lightweight preview without XLSX generation
- POST /api/v1/portfolios/build: full portfolio computation with diagnostics
- POST /api/v1/portfolios/export: full computation plus XLSX workbook creation

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "RoutesPortfolios"
participant Engine as "PortfolioEngine"
participant Export as "XLSXExporter"
FE->>API : "POST /portfolios/preview"
API->>Engine : "preview(request)"
Engine-->>API : "PreviewResponse"
API-->>FE : "PreviewResponse"
FE->>API : "POST /portfolios/build"
API->>Engine : "build(request)"
Engine-->>API : "BuildResponse"
API-->>FE : "BuildResponse"
FE->>API : "POST /portfolios/export"
API->>Engine : "build(request)"
Engine-->>API : "BuildResponse"
API->>Export : "generate_xlsx(build_response)"
Export-->>API : "XLSX binary"
API-->>FE : "XLSX binary"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [api.md](file://pcmEngine/docs/api.md)

## Detailed Component Analysis

### Portfolio Endpoints
- Preview endpoint returns a compact representation suitable for UI iteration.
- Build endpoint returns full results and diagnostics for review.
- Export endpoint returns an XLSX workbook for distribution.

```mermaid
flowchart TD
Start(["Request Received"]) --> Route{"Endpoint"}
Route --> |"/portfolios/preview"| Preview["Run preview()<br/>Return PreviewResponse"]
Route --> |"/portfolios/build"| Build["Run build()<br/>Return BuildResponse"]
Route --> |"/portfolios/export"| Export["Run build()<br/>Generate XLSX<br/>Return XLSX binary"]
Preview --> End(["Done"])
Build --> End
Export --> End
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [api.md](file://pcmEngine/docs/api.md)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [api.md](file://pcmEngine/docs/api.md)

### Portfolio Optimization Algorithm and Constraints
The greedy selection algorithm evaluates brands in ranked order and applies constraints:
- Maximum number of brands
- Budget exhaustion
- Concentration limits (percentage of portfolio budget allocated to a single brand)

```mermaid
flowchart TD
Start(["Start Greedy Selection"]) --> Init["Initialize remaining budget<br/>and empty selections"]
Init --> ForEach["For each brand in rank order"]
ForEach --> Estimate["Estimate cost = Σ(price × discount × moq)<br/>Top-N products by final_score"]
Estimate --> CheckBudget{"Within budget?"}
CheckBudget --> |No| Reject1["Reject: BUDGET_EXHAUSTED"]
CheckBudget --> |Yes| CheckConcentration{"Within concentration limit?"}
CheckConcentration --> |No| Reject2["Reject: CONCENTRATION_LIMIT"]
CheckConcentration --> |Yes| Select["Select brand<br/>Deduct cost from budget"]
Select --> Next["Next brand"]
Reject1 --> Next
Reject2 --> Next
Next --> Done(["Return selected + rejections"])
```

**Diagram sources**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

**Section sources**
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

### Scoring Mechanisms
Brands are grouped and scored within portfolio universes. The ranking considers:
- Portfolio fit score
- Brand quality
- Eligible product count
- Revenue and risk metrics

These scores drive the greedy selection process and influence final brand inclusion.

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

### XLSX Export Pipeline
The export pipeline converts a BuildResponse into a formatted XLSX workbook:
- Uses a dedicated exporter service
- Applies formatting, conditional formatting, and freeze panes
- Produces a downloadable binary stream with appropriate headers

```mermaid
sequenceDiagram
participant API as "RoutesPortfolios"
participant Engine as "PortfolioEngine"
participant Export as "XLSXExporter"
participant Client as "Client"
API->>Engine : "build(request)"
Engine-->>API : "BuildResponse"
API->>Export : "generate_xlsx(BuildResponse)"
Export-->>API : "XLSX Binary"
API-->>Client : "200 OK, Content-Type : application/vnd.openxmlformats..."
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)

**Section sources**
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)

### Request/Response Contracts
Requests define workbook context, filters, portfolio configuration, and construction parameters. Responses include filter summaries, portfolio results, and optional diagnostics.

```mermaid
classDiagram
class PreviewRequest {
+string schema_version
+uuid workbook_id
+Filters filters
+PortfolioConfig portfolio
+ConstructionConfig construction
}
class BuildRequest {
+string schema_version
+uuid workbook_id
+Filters filters
+PortfolioConfig portfolio
+ConstructionConfig construction
}
class ExportRequest {
+string schema_version
+uuid workbook_id
+string filename
+Filters filters
+PortfolioConfig portfolio
+ConstructionConfig construction
}
class PreviewResponse {
+uuid workbook_id
+FilterSummary filter_summary
+array portfolios
}
class BuildResponse {
+uuid workbook_id
+FilterSummary filter_summary
+array portfolios
+array diagnostics
}
```

**Diagram sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [api.md](file://pcmEngine/docs/api.md)

**Section sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [api.md](file://pcmEngine/docs/api.md)

### Frontend Integration and Workflows
Interactive portfolio building and export are integrated in the frontend:
- Preview and build actions call the respective endpoints
- Export triggers XLSX generation and downloads
- Loading states provide user feedback

```mermaid
sequenceDiagram
participant UI as "PortfolioBuilder"
participant API as "api.ts"
participant BE as "RoutesPortfolios"
UI->>API : "previewPortfolio(PreviewRequest)"
API->>BE : "POST /portfolios/preview"
BE-->>API : "PreviewResponse"
API-->>UI : "PreviewResponse"
UI->>API : "buildPortfolio(BuildRequest)"
API->>BE : "POST /portfolios/build"
BE-->>API : "BuildResponse"
API-->>UI : "BuildResponse"
UI->>API : "exportPortfolio(ExportRequest)"
API->>BE : "POST /portfolios/export"
BE-->>API : "XLSX Binary"
API-->>UI : "Blob"
UI->>UI : "downloadBlob()"
```

**Diagram sources**
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)

**Section sources**
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)

## Dependency Analysis
The API depends on the portfolio engine and exporter services. The engine orchestrates filtering, grouping, scoring, ranking, and selection. The exporter transforms results into a standardized XLSX format.

```mermaid
graph LR
Routes["routes_portfolios.py"] --> Engine["portfolio_engine.py"]
Routes --> Exporter["xlsx_exporter.py"]
Routes --> Schemas["schemas/portfolio.py"]
Engine --> Schemas
Exporter --> Schemas
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

**Section sources**
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)

## Performance Considerations
- Preview endpoint excludes detailed rejected-brand product lists to keep responses small for rapid iteration.
- Export generates a single XLSX with optimized formatting; avoid unnecessary intermediate steps.
- Greedy selection runs in linear time relative to brand count, constrained by budget and concentration checks.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- WORKBOOK_NOT_FOUND: Ensure the workbook was parsed and cached prior to portfolio requests.
- BUDGET_EXHAUSTED: Adjust budget or remove constraints to enable selection.
- CONCENTRATION_LIMIT: Increase budget or reduce concentration cap to allow more brands.
- Empty or unexpected results: Verify filters and portfolio level configuration.

**Section sources**
- [api.md](file://pcmEngine/docs/api.md)
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)

## Conclusion
The Portfolio Construction API provides a robust, constraint-driven pipeline for building and exporting portfolios. Interactive previews support rapid iteration, while full builds and exports deliver actionable results. The greedy selection algorithm balances feasibility and performance, and the XLSX exporter ensures consistent, professional reporting.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Endpoint Reference
- POST /api/v1/portfolios/preview: Lightweight preview for UI iteration
- POST /api/v1/portfolios/build: Full portfolio computation with diagnostics
- POST /api/v1/portfolios/export: XLSX workbook export

**Section sources**
- [api.md](file://pcmEngine/docs/api.md)
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)

### Practical Examples

#### Interactive Portfolio Building Workflow
- Upload and parse workbook
- Configure filters and portfolio settings
- Preview to iterate quickly
- Build to review full results and diagnostics
- Export to download XLSX

**Section sources**
- [api.ts](file://GiantsEye/lib/api.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)

#### Automated Batch Processing Scenario
- Prepare ExportRequest with workbook_id and construction parameters
- Call export endpoint
- Save returned XLSX binary to storage or send via email

**Section sources**
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [api.md](file://pcmEngine/docs/api.md)