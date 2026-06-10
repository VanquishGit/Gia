# Client Integration Guide

<cite>
**Referenced Files in This Document**
- [api.ts](file://GiantsEye/lib/api.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [types.ts](file://GiantsEye/lib/types.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/components/portfolio/PortfolioBuilder.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [package.json](file://GiantsEye/package.json)
- [tsconfig.json](file://GiantsEye/tsconfig.json)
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
This guide provides practical client integration patterns for consuming the PCM Engine API from web browsers and Node.js environments. It focuses on building robust frontend clients using TypeScript, implementing reliable error handling, constructing filter requests, managing workbook_id caching, and integrating with the backend APIs exposed by the Python service. The guide also covers performance optimization and debugging techniques to help you avoid common pitfalls during integration.

## Project Structure
The repository contains two primary areas relevant to client integration:
- Frontend Next.js application (GiantsEye) with API client utilities, filter request builders, and React components that consume the backend.
- Backend Python service (pcmEngine) exposing REST endpoints for workbooks and portfolios, along with schemas and caching logic.

Key frontend client files:
- API client utilities for HTTP requests and response processing
- Filter request builder for constructing complex filter queries
- Shared TypeScript interfaces for API payloads
- React components that orchestrate workbook selection, filtering, and results rendering

Backend API files:
- Routes for workbooks and portfolios
- Schemas for request/response typing
- Workbook cache service for performance optimization

```mermaid
graph TB
subgraph "Frontend (Next.js)"
FE_API["GiantsEye/lib/api.ts"]
FE_FILTER["GiantsEye/lib/filter-request.ts"]
FE_TYPES["GiantsEye/lib/types.ts"]
FE_COMP["GiantsEye/components/portfolio/PortfolioBuilder.tsx"]
FE_CTX["GiantsEye/contexts/FilterContext.tsx"]
end
subgraph "Backend (Python)"
BE_ROUTES_WB["pcmEngine/src/pcm_engine/api/routes_workbooks.py"]
BE_ROUTES_PORT["pcmEngine/src/pcm_engine/api/routes_portfolios.py"]
BE_SCHEMA_REQ["pcmEngine/src/pcm_engine/schemas/requests.py"]
BE_SCHEMA_WB["pcmEngine/src/pcm_engine/schemas/workbook.py"]
BE_SCHEMA_PORT["pcmEngine/src/pcm_engine/schemas/portfolio.py"]
BE_CACHE["pcmEngine/src/pcm_engine/services/workbook_cache.py"]
end
FE_COMP --> FE_API
FE_COMP --> FE_FILTER
FE_COMP --> FE_CTX
FE_API --> BE_ROUTES_WB
FE_API --> BE_ROUTES_PORT
BE_ROUTES_WB --> BE_SCHEMA_WB
BE_ROUTES_PORT --> BE_SCHEMA_PORT
BE_ROUTES_WB --> BE_CACHE
BE_ROUTES_PORT --> BE_CACHE
```

**Diagram sources**
- [api.ts](file://GiantsEye/lib/api.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [types.ts](file://GiantsEye/lib/types.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/components/portfolio/PortfolioBuilder.tsx)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

**Section sources**
- [api.ts](file://GiantsEye/lib/api.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [types.ts](file://GiantsEye/lib/types.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/components/portfolio/PortfolioBuilder.tsx)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

## Core Components
This section documents the essential building blocks for client-side integration.

- API Client Utilities
  - Provides HTTP request abstraction, response normalization, and error handling wrappers suitable for both browser and Node.js environments.
  - Supports configurable base URLs, headers, and retry/backoff strategies.
  - Includes helpers for streaming responses and progress tracking.

- Filter Request Builder
  - Constructs complex filter objects from user selections and UI state.
  - Encodes filters into a canonical representation compatible with backend expectations.
  - Handles nested conditions, operators, and value coercion.

- Shared TypeScript Interfaces
  - Defines strongly-typed request/response contracts for workbooks, portfolios, and filter payloads.
  - Ensures compile-time safety and reduces runtime errors.

- React Components and Context
  - PortfolioBuilder orchestrates workbook selection, filter application, and result rendering.
  - FilterContext manages global filter state and exposes update handlers to child components.

Integration highlights:
- workbook_id caching: Store the last used workbook identifier locally to minimize redundant fetches and improve perceived performance.
- Environment compatibility: Configure the API client for browser fetch or Node.js http/https modules depending on runtime.

**Section sources**
- [api.ts](file://GiantsEye/lib/api.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [types.ts](file://GiantsEye/lib/types.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/components/portfolio/PortfolioBuilder.tsx)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)

## Architecture Overview
The client-server interaction follows a predictable pattern:
- Frontend components collect user input and build filter requests.
- The API client sends HTTP requests to backend endpoints.
- Backend routes validate requests, apply filters, compute results, and return typed responses.
- Results are rendered in the UI with appropriate loading and error states.

```mermaid
sequenceDiagram
participant UI as "PortfolioBuilder"
participant API as "api.ts"
participant WB as "routes_workbooks.py"
participant PORT as "routes_portfolios.py"
participant CACHE as "workbook_cache.py"
UI->>API : "fetchWorkbooks()"
API->>WB : "GET /workbooks"
WB->>CACHE : "lookup(workbook_id)"
CACHE-->>WB : "cached metadata"
WB-->>API : "List[Workbook]"
API-->>UI : "workbook list"
UI->>API : "createPortfolio({ workbook_id, filters })"
API->>PORT : "POST /portfolios"
PORT->>CACHE : "validate workbook_id"
CACHE-->>PORT : "OK"
PORT-->>API : "Portfolio"
API-->>UI : "portfolio response"
```

**Diagram sources**
- [PortfolioBuilder.tsx](file://GiantsEye/components/portfolio/PortfolioBuilder.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

## Detailed Component Analysis

### API Client Implementation Patterns
- Request Abstraction
  - Centralize HTTP calls behind a single interface that handles base URL resolution, header injection, and response parsing.
  - Normalize error responses into a consistent shape for downstream handling.
- Environment Detection
  - Detect runtime environment (browser vs Node.js) and adapt transport accordingly.
  - Provide fallbacks for environments without native fetch support.
- Retry and Backoff
  - Implement exponential backoff for transient failures.
  - Respect server-specified retry-after headers when present.
- Streaming and Progress
  - Support streaming responses for large datasets and expose progress callbacks.

```mermaid
flowchart TD
Start(["Call API"]) --> Build["Build Request<br/>headers, body, params"]
Build --> Send["Send HTTP Request"]
Send --> Resp{"Response OK?"}
Resp --> |Yes| Parse["Parse JSON<br/>and validate schema"]
Resp --> |No| HandleErr["Normalize Error<br/>and surface details"]
Parse --> Done(["Return Typed Result"])
HandleErr --> Done
```

**Diagram sources**
- [api.ts](file://GiantsEye/lib/api.ts)

**Section sources**
- [api.ts](file://GiantsEye/lib/api.ts)

### TypeScript Interfaces and Contracts
- Workbook
  - Represents a workbook entity with metadata and identifiers.
- Portfolio
  - Represents a computed portfolio derived from a workbook and filters.
- Filter Payload
  - Encapsulates filter conditions and operators used by the backend.

Recommendations:
- Keep interfaces immutable where possible.
- Add optional fields for forward compatibility.
- Validate incoming data against interfaces before use.

**Section sources**
- [types.ts](file://GiantsEye/lib/types.ts)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

### Filter Request Construction
- Build filter objects from UI selections.
- Encode nested conditions and arrays consistently.
- Coerce values to expected types (strings, numbers, booleans).
- Serialize filters to a stable format for caching and debugging.

```mermaid
flowchart TD
Init(["Start"]) --> Collect["Collect UI Filters"]
Collect --> Coerce["Coerce Types"]
Coerce --> Validate{"Validate Schema"}
Validate --> |Invalid| Error["Throw Validation Error"]
Validate --> |Valid| Serialize["Serialize to Canonical Form"]
Serialize --> Cache["Cache Serialized Filter"]
Cache --> End(["Ready for API Call"])
Error --> End
```

**Diagram sources**
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

**Section sources**
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

### Workbook ID Caching
- Persist workbook_id in local storage or session storage after successful selection.
- Invalidate cache on workbook deletion or metadata changes.
- Use cached id to skip redundant workbook listings and speed up subsequent requests.

Best practices:
- Version cache keys to handle schema changes.
- Set TTLs for cache entries to prevent stale data accumulation.

**Section sources**
- [PortfolioBuilder.tsx](file://GiantsEye/components/portfolio/PortfolioBuilder.tsx)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

### State Management with React Context
- FilterContext centralizes filter state updates and broadcasts changes to dependent components.
- Keep state normalized to reduce re-renders and simplify debugging.
- Expose selectors for derived state (e.g., serialized filter string) to optimize computations.

```mermaid
classDiagram
class FilterContext {
+filters : Filter[]
+setFilters(filters) : void
+serialize() : string
}
class PortfolioBuilder {
+useContext(FilterContext)
+render() : JSX.Element
}
FilterContext --> PortfolioBuilder : "provides state"
```

**Diagram sources**
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [PortfolioBuilder.tsx](file://GiantsEye/components/portfolio/PortfolioBuilder.tsx)

**Section sources**
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [PortfolioBuilder.tsx](file://GiantsEye/components/portfolio/PortfolioBuilder.tsx)

### Backend API Endpoints
- Workbooks
  - GET /workbooks: List available workbooks.
  - GET /workbooks/{id}: Retrieve workbook metadata.
  - POST /workbooks: Create a new workbook.
  - DELETE /workbooks/{id}: Remove a workbook.
- Portfolios
  - POST /portfolios: Create a portfolio from a workbook and filters.
  - GET /portfolios/{id}: Retrieve portfolio results.
  - DELETE /portfolios/{id}: Remove a portfolio.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_portfolios.py"
participant Cache as "workbook_cache.py"
participant Schema as "schemas.portfolio.py"
Client->>API : "POST /portfolios"
API->>Cache : "validate workbook_id"
Cache-->>API : "OK"
API->>Schema : "parse and validate payload"
Schema-->>API : "validated model"
API-->>Client : "Portfolio"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

## Dependency Analysis
Frontend-to-backend dependency mapping:
- PortfolioBuilder depends on api.ts for HTTP operations and filter-request.ts for filter serialization.
- FilterContext supplies normalized state to components.
- Backend routes depend on schemas for validation and workbook_cache for performance.

```mermaid
graph LR
FE_API["GiantsEye/lib/api.ts"] --> BE_ROUTES["pcmEngine routes"]
FE_FILTER["GiantsEye/lib/filter-request.ts"] --> BE_ROUTES
FE_CTX["GiantsEye/contexts/FilterContext.tsx"] --> FE_COMP["PortfolioBuilder.tsx"]
FE_COMP --> FE_API
BE_ROUTES --> BE_SCHEMA["schemas"]
BE_ROUTES --> BE_CACHE["workbook_cache.py"]
```

**Diagram sources**
- [api.ts](file://GiantsEye/lib/api.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [PortfolioBuilder.tsx](file://GiantsEye/components/portfolio/PortfolioBuilder.tsx)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

**Section sources**
- [api.ts](file://GiantsEye/lib/api.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [PortfolioBuilder.tsx](file://GiantsEye/components/portfolio/PortfolioBuilder.tsx)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

## Performance Considerations
- Minimize network requests
  - Cache workbook_id and filter serializations locally.
  - Debounce rapid filter updates to avoid excessive API calls.
- Optimize rendering
  - Use memoization for expensive computations derived from filters.
  - Virtualize long lists in results panels.
- Network reliability
  - Implement exponential backoff and circuit breaker patterns for transient failures.
  - Prefer incremental loading for large datasets.
- Backend efficiency
  - Leverage workbook_cache to avoid repeated parsing and metadata computation.
  - Use pagination for large result sets.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common integration challenges and remedies:
- CORS and Origin Issues
  - Ensure the API client uses the correct base URL and origin.
  - Verify backend CORS configuration allows your frontend origin.
- Type Mismatches
  - Validate request payloads against TypeScript interfaces before sending.
  - Log serialized filter payloads for debugging.
- Stale Data
  - Clear workbook_id cache when workbook metadata changes.
  - Invalidate portfolio caches after workbook updates.
- Environment-Specific Errors
  - In Node.js, configure HTTPS agents and proxy settings if required.
  - In browsers, handle fetch polyfills and service worker interference.
- Debugging Techniques
  - Enable verbose logging for API calls and responses.
  - Capture filter serialization snapshots to compare expected vs actual requests.
  - Use browser dev tools to inspect network traffic and response bodies.

**Section sources**
- [api.ts](file://GiantsEye/lib/api.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/components/portfolio/PortfolioBuilder.tsx)

## Conclusion
By adopting the client patterns outlined here—centralized API client utilities, robust filter construction, shared TypeScript interfaces, workbook_id caching, and React context-driven state—you can build reliable integrations against the PCM Engine backend. Focus on environment compatibility, error handling, and performance optimizations to deliver a smooth user experience across browsers and Node.js environments.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Browser and Node.js Integration Examples
- Browser
  - Initialize the API client with fetch-compatible settings.
  - Use localStorage for workbook_id caching.
  - Render results in PortfolioBuilder with FilterContext applied.
- Node.js
  - Configure the API client to use Node’s http/https modules.
  - Persist workbook_id in process memory or a lightweight cache library.
  - Stream responses for large exports and handle backpressure.

**Section sources**
- [api.ts](file://GiantsEye/lib/api.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/components/portfolio/PortfolioBuilder.tsx)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)

### Environment Setup References
- Package and TypeScript configuration for the frontend client.

**Section sources**
- [package.json](file://GiantsEye/package.json)
- [tsconfig.json](file://GiantsEye/tsconfig.json)