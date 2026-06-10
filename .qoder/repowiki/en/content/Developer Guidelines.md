# Developer Guidelines

<cite>
**Referenced Files in This Document**
- [README.md](file://GiantsEye/README.md)
- [README.md](file://pcmEngine/README.md)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
- [testing.md](file://pcmEngine/docs/testing.md)
- [api.md](file://pcmEngine/docs/api.md)
- [main.py](file://pcmEngine/src/pcm_engine/main.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [next.config.ts](file://GiantsEye/next.config.ts)
- [api.ts](file://GiantsEye/lib/api.ts)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [package.json](file://GiantsEye/package.json)
- [eslint.config.mjs](file://GiantsEye/eslint.config.mjs)
- [tsconfig.json](file://GiantsEye/tsconfig.json)
- [components.json](file://GiantsEye/components.json)
- [pyproject.toml](file://pcmEngine/pyproject.toml)
- [pyproject.toml](file://asinRanking/pyproject.toml)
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
9. [Code Review and Contribution Standards](#code-review-and-contribution-standards)
10. [Testing Requirements](#testing-requirements)
11. [Documentation Standards](#documentation-standards)
12. [Practical Development Tasks](#practical-development-tasks)
13. [Conclusion](#conclusion)

## Introduction
This document provides comprehensive developer guidelines for the project, covering architecture standards, contribution processes, and development best practices across the frontend (Next.js/GiantsEye), backend (FastAPI/pcmEngine), and auxiliary pipeline (asinRanking). It explains architectural patterns, coding conventions, design principles, code review expectations, testing requirements, documentation standards, component organization, state management, error handling strategies, and practical guidance for both beginners and advanced contributors.

## Project Structure
The project is organized into three primary packages:
- GiantsEye: Next.js frontend with shadcn/ui components, global state via React Context, typed API client, and routing via App Router.
- pcmEngine: FastAPI backend implementing workbook parsing, portfolio building, and XLSX export with layered architecture (API, Services, Core, Schemas).
- asinRanking: Python CLI pipeline for importing Keepa datasets, scoring ASINs, and exporting structured reports.

```mermaid
graph TB
subgraph "GiantsEye Frontend"
FE_App["Next.js App Router<br/>pages and components"]
FE_API["Typed API Client<br/>lib/api.ts"]
FE_State["Global State<br/>contexts/FilterContext.tsx"]
FE_NextCfg["Next Config<br/>next.config.ts"]
end
subgraph "pcmEngine Backend"
BE_Main["FastAPI App<br/>src/pcm_engine/main.py"]
BE_Services["Services Layer<br/>portfolio_engine.py, xlsx_exporter.py, workbook_parser.py"]
BE_Core["Core Logic<br/>filtering.py, grouping.py, brand_scoring.py, ranking.py"]
BE_Schemas["Pydantic Schemas<br/>requests, responses, enums"]
end
subgraph "External"
PCM_Engine_URL["Environment URL<br/>PCM_ENGINE_URL"]
Browser["Browser"]
end
Browser --> FE_App
FE_App --> FE_API
FE_API --> FE_NextCfg
FE_NextCfg --> BE_Main
BE_Main --> BE_Services
BE_Services --> BE_Core
BE_Services --> BE_Schemas
PCM_Engine_URL -. env .-> FE_NextCfg
```

**Diagram sources**
- [next.config.ts:1-15](file://GiantsEye/next.config.ts#L1-L15)
- [api.ts:1-140](file://GiantsEye/lib/api.ts#L1-L140)
- [main.py:1-58](file://pcmEngine/src/pcm_engine/main.py#L1-L58)
- [portfolio_engine.py:1-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L1-L386)

**Section sources**
- [README.md:20-52](file://GiantsEye/README.md#L20-L52)
- [README.md:5-9](file://pcmEngine/README.md#L5-L9)

## Core Components
- Frontend state management: Centralized filter state via React useReducer in FilterContext, persisted in localStorage, with live counts fetched from the backend preview endpoint.
- Backend orchestration: portfolio_engine.py coordinates filtering, grouping, scoring, ranking, and greedy selection, returning structured responses consumed by the frontend.
- API client: Strongly typed API wrappers around Next.js fetch calls, with robust error handling and blob downloads for exports.
- Configuration and proxies: Next.js rewrites route /api/v1/* to the backend URL, configurable via environment variable.

**Section sources**
- [FilterContext.tsx:1-444](file://GiantsEye/contexts/FilterContext.tsx#L1-L444)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [api.ts:1-140](file://GiantsEye/lib/api.ts#L1-L140)
- [next.config.ts:1-15](file://GiantsEye/next.config.ts#L1-L15)

## Architecture Overview
The system follows a clean, layered backend architecture with a frontend that proxies all API calls through Next.js rewrites. The backend enforces strict request/response contracts via Pydantic, while the frontend maintains a consistent UI using shadcn/ui and Tailwind CSS.

```mermaid
graph TB
FE["GiantsEye Frontend<br/>React + Next.js"]
API["Next.js Rewrites<br/>/api/v1/*"]
APP["FastAPI App<br/>main.py"]
SRV["Services<br/>portfolio_engine.py, workbook_parser.py, xlsx_exporter.py"]
CORE["Core Logic<br/>filtering.py, grouping.py, brand_scoring.py, ranking.py"]
SCHEMAS["Pydantic Schemas<br/>requests, responses, enums"]
FE --> API --> APP
APP --> SRV
SRV --> CORE
SRV --> SCHEMAS
```

**Diagram sources**
- [main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [portfolio_engine.py:1-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L1-L386)
- [ARCHITECTURE.md:34-68](file://pcmEngine/docs/ARCHITECTURE.md#L34-L68)

## Detailed Component Analysis

### State Management Pattern (FilterContext)
- Purpose: Centralized filter state for the portfolio builder, including budgets, MOQ, discounts, allow/block lists, and numeric parameter ranges.
- Implementation: React useReducer with localStorage persistence and a small subset of actions. Live counts are computed via preview API calls debounced with a short timeout.
- Best practices:
  - Keep state updates synchronous where possible; defer expensive network calls.
  - Persist only user-facing presets; avoid persisting transient UI flags.
  - Normalize state shapes to minimize re-renders.

```mermaid
flowchart TD
Start(["User changes a filter"]) --> Dispatch["Dispatch FilterAction"]
Dispatch --> Reducer["filterReducer updates state"]
Reducer --> Persist["Persist presets to localStorage (optional)"]
Reducer --> Debounce["Debounce timer ~350ms"]
Debounce --> Preview["Call previewPortfolio()"]
Preview --> UpdateCounts["Update matchCounts from response"]
UpdateCounts --> Render["Re-render dependent components"]
```

**Diagram sources**
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)
- [api.ts:83-92](file://GiantsEye/lib/api.ts#L83-L92)

**Section sources**
- [FilterContext.tsx:197-347](file://GiantsEye/contexts/FilterContext.tsx#L197-L347)
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)

### Backend Orchestration (portfolio_engine.py)
- Purpose: Convert API requests into deterministic portfolio results, computing filter summaries, diagnostics, and summaries per universe.
- Key stages: filter translation, hard exclusions, parameter range filtering, grouping, scoring, ranking, greedy selection, and summary computation.
- Design principles:
  - Pure transformations in core logic; services orchestrate I/O and caching.
  - Explicit diagnostics for rejected items to aid UI feedback.
  - Deterministic tie-breaking and selection under budget and concentration constraints.

```mermaid
flowchart TD
Req["PortfolioRequest"] --> Trans["Translate filters"]
Trans --> Groups["Group products into universes"]
Groups --> Elig["Apply hard exclusions"]
Elig --> Params["Apply parameter filters"]
Params --> Score["Compute brand scores"]
Score --> Rank["Rank brands"]
Rank --> Select["Greedy selection under constraints"]
Select --> Sum["Compute portfolio summary"]
Sum --> Resp["BuildResponse / PreviewResponse"]
```

**Diagram sources**
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)

**Section sources**
- [portfolio_engine.py:47-83](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L47-L83)
- [portfolio_engine.py:172-278](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L172-L278)

### API Client and Proxy (api.ts and next.config.ts)
- Purpose: Provide strongly typed wrappers for health, workbook inspection/parse, portfolio preview/build/export, and XLSX downloads.
- Proxy behavior: All /api/v1/* requests are rewritten to the backend URL, configurable via environment variable.
- Error handling: Non-OK responses are parsed into ApiError with status and detail.

```mermaid
sequenceDiagram
participant FE as "Frontend Component"
participant API as "lib/api.ts"
participant NX as "Next.js Rewrite"
participant BE as "FastAPI App"
FE->>API : previewPortfolio(req)
API->>NX : fetch("/api/v1/portfolios/preview")
NX->>BE : Route to backend
BE-->>NX : JSON response
NX-->>API : JSON response
API-->>FE : PreviewResponse
```

**Diagram sources**
- [api.ts:83-92](file://GiantsEye/lib/api.ts#L83-L92)
- [next.config.ts:4-11](file://GiantsEye/next.config.ts#L4-L11)
- [main.py:29-37](file://pcmEngine/src/pcm_engine/main.py#L29-L37)

**Section sources**
- [api.ts:1-140](file://GiantsEye/lib/api.ts#L1-L140)
- [next.config.ts:1-15](file://GiantsEye/next.config.ts#L1-L15)

### Coding Conventions and Style
- Frontend (Next.js):
  - Use shadcn/ui components exclusively; maintain consistent design tokens.
  - Enforce strict TypeScript compilation and ESLint rules via Next configurations.
  - Prefer functional components with hooks; keep components under 300 lines.
  - Use cn() for conditional Tailwind classes; avoid hardcoded colors.
- Backend (FastAPI):
  - Pydantic models define request/response contracts; validators enforce invariants.
  - Services encapsulate orchestration and I/O; keep core logic pure and deterministic.
  - Use environment-driven settings for CORS, logging, and runtime behavior.

**Section sources**
- [README.md:109-119](file://GiantsEye/README.md#L109-L119)
- [eslint.config.mjs:1-19](file://GiantsEye/eslint.config.mjs#L1-L19)
- [tsconfig.json:1-35](file://GiantsEye/tsconfig.json#L1-L35)
- [filters.py:8-31](file://pcmEngine/src/pcm_engine/schemas/filters.py#L8-L31)

## Dependency Analysis
- Frontend dependencies include Next.js, React, shadcn/ui, Tailwind CSS, and motion for animations. Linting and TypeScript are configured via Next’s toolchain.
- Backend dependencies include FastAPI, Pydantic, openpyxl, numpy, and XlsxWriter. Optional dev dependencies include pytest.
- asinRanking depends on pandas, openpyxl, and XlsxWriter for data processing and export.

```mermaid
graph LR
subgraph "GiantsEye"
G_Next["Next.js"]
G_TS["TypeScript"]
G_ESLint["ESLint"]
G_Tailwind["Tailwind CSS"]
G_shadcn["shadcn/ui"]
end
subgraph "pcmEngine"
P_FastAPI["FastAPI"]
P_Pydantic["Pydantic"]
P_OpenPyXL["openpyxl"]
P_XlsxWriter["XlsxWriter"]
P_NumPy["numpy"]
P_Uvicorn["uvicorn"]
end
subgraph "asinRanking"
A_pandas["pandas"]
A_openpyxl["openpyxl"]
A_XlsxWriter["XlsxWriter"]
end
G_Next --> G_TS
G_Next --> G_ESLint
G_Next --> G_Tailwind
G_Next --> G_shadcn
P_FastAPI --> P_Pydantic
P_FastAPI --> P_OpenPyXL
P_FastAPI --> P_XlsxWriter
P_FastAPI --> P_NumPy
P_FastAPI --> P_Uvicorn
A_pandas --> A_openpyxl
A_pandas --> A_XlsxWriter
```

**Diagram sources**
- [package.json:1-39](file://GiantsEye/package.json#L1-L39)
- [pyproject.toml:1-40](file://pcmEngine/pyproject.toml#L1-L40)
- [pyproject.toml:1-28](file://asinRanking/pyproject.toml#L1-L28)

**Section sources**
- [package.json:1-39](file://GiantsEye/package.json#L1-L39)
- [pyproject.toml:1-40](file://pcmEngine/pyproject.toml#L1-L40)
- [pyproject.toml:1-28](file://asinRanking/pyproject.toml#L1-L28)

## Performance Considerations
- Frontend:
  - Debounce live count updates to reduce API churn; batch state updates with useReducer.
  - Use virtualization for long lists; split large components into smaller subcomponents.
  - Minimize re-renders by memoizing derived values and avoiding unnecessary prop drilling.
- Backend:
  - Cache parsed workbooks in memory to avoid repeated parsing on subsequent requests.
  - Keep core logic pure and deterministic to enable efficient unit tests and reproducible results.
  - Export determinism: stable sheet names and column ordering simplify downstream consumption.

**Section sources**
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)
- [ARCHITECTURE.md:153-157](file://pcmEngine/docs/ARCHITECTURE.md#L153-L157)
- [ARCHITECTURE.md:158-168](file://pcmEngine/docs/ARCHITECTURE.md#L158-L168)

## Troubleshooting Guide
- Health checks:
  - Verify backend health endpoint returns expected fields and CORS origins.
- Workbook parsing:
  - Use inspection endpoint to confirm sheet names and headers before full parse.
- Portfolio preview/build:
  - Compare filter_summary counts against UI expectations; inspect diagnostics for rejected items.
- Export issues:
  - Confirm export endpoint returns XLSX content-type and filename; validate workbook structure.
- Frontend proxy:
  - Ensure PCM_ENGINE_URL is set correctly; verify Next.js rewrites forward /api/v1/* to the backend.

**Section sources**
- [api.md:13-26](file://pcmEngine/docs/api.md#L13-L26)
- [api.md:29-76](file://pcmEngine/docs/api.md#L29-L76)
- [api.md:80-141](file://pcmEngine/docs/api.md#L80-L141)
- [next.config.ts:4-11](file://GiantsEye/next.config.ts#L4-L11)

## Code Review and Contribution Standards
- Architectural alignment:
  - Changes to portfolio math must be made in core logic and accompanied by unit tests.
  - Export format changes must update the exporter and related smoke tests.
  - Parsing contract changes must preserve schema stability to prevent frontend breakage.
- Frontend standards:
  - Use shadcn/ui components; avoid alternative component libraries.
  - Keep components under 300 lines; split when approaching this limit.
  - Mirror backend Pydantic schemas in frontend types.
- Backend standards:
  - Validate request/response shapes with Pydantic; keep services thin and deterministic.
  - Add unit tests for new core logic; extend phase tests as appropriate.
- Cross-cutting:
  - Maintain consistent environment variables and configuration.
  - Keep commit messages clear and link to relevant documentation.

**Section sources**
- [README.md:109-119](file://GiantsEye/README.md#L109-L119)
- [ARCHITECTURE.md:199-231](file://pcmEngine/docs/ARCHITECTURE.md#L199-L231)

## Testing Requirements
- Backend:
  - Run all tests with pytest; use phase-specific tests to track coverage.
  - Smoke tests exercise workbook parse and portfolio export flows.
- Frontend:
  - Enforce linting and TypeScript strictness; ensure no ignored files regress.
- Pipeline:
  - asinRanking provides CLI commands for initialization, seeding, import, analyze, and export.

**Section sources**
- [testing.md:1-30](file://pcmEngine/docs/testing.md#L1-L30)
- [README.md:25-29](file://pcmEngine/README.md#L25-L29)
- [README.md:16-52](file://asinRanking/README.md#L16-L52)

## Documentation Standards
- Backend:
  - API reference and architecture docs serve as sources of truth for contracts and behavior.
- Frontend:
  - README outlines development rules, environment variables, and tech stack.
- Pipeline:
  - asinRanking README describes CLI usage and end-to-end workflow.

**Section sources**
- [api.md:1-168](file://pcmEngine/docs/api.md#L1-L168)
- [ARCHITECTURE.md:1-245](file://pcmEngine/docs/ARCHITECTURE.md#L1-L245)
- [README.md:1-136](file://GiantsEye/README.md#L1-L136)
- [README.md:1-52](file://asinRanking/README.md#L1-L52)

## Practical Development Tasks
- Start local development:
  - Backend: install editable package and run Uvicorn server.
  - Frontend: install dependencies and run Next.js dev server; configure PCM_ENGINE_URL if needed.
- Add a new filter dimension:
  - Define schema fields in backend Pydantic models; update filter translation in portfolio engine; mirror types in frontend and expose via UI.
- Change export format:
  - Modify exporter to produce new sheets/columns; add or update smoke tests; update frontend expectations if applicable.
- Introduce a new portfolio constraint:
  - Update greedy selection logic; add unit tests; ensure diagnostics reflect new rejection reasons.
- Persist filter presets:
  - Use FilterContext actions to save/load presets; ensure localStorage fallback and cleanup on delete.

**Section sources**
- [README.md:11-29](file://pcmEngine/README.md#L11-L29)
- [README.md:5-18](file://GiantsEye/README.md#L5-L18)
- [filters.py:38-59](file://pcmEngine/src/pcm_engine/schemas/filters.py#L38-L59)
- [portfolio_engine.py:281-386](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py#L281-L386)
- [FilterContext.tsx:311-342](file://GiantsEye/contexts/FilterContext.tsx#L311-L342)

## Conclusion
This project emphasizes clean separation of concerns, strong typing, and deterministic behavior across layers. Contributors should align changes with documented architecture, maintain backward compatibility for schemas, and rigorously test both frontend and backend flows. By following these guidelines, teams can efficiently iterate on portfolio construction while preserving reliability and usability.