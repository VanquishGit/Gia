# Portfolio Preview Endpoint

<cite>
**Referenced Files in This Document**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [api.ts](file://GiantsEye/lib/api.ts)
- [api.md](file://pcmEngine/docs/api.md)
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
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
This document provides comprehensive API documentation for the POST /portfolios/preview endpoint. It explains the PreviewRequest schema, preview mode functionality that returns portfolio recommendations without persistence, the PreviewResponse model, truncated results handling, and integration patterns for real-time portfolio preview in the frontend. It also includes examples of preview workflows and common use cases.

## Project Structure
The portfolio preview endpoint spans backend FastAPI routes and frontend client utilities:
- Backend: FastAPI router defines the /portfolios/preview endpoint and delegates to the portfolio engine service.
- Frontend: TypeScript client exposes a previewPortfolio function that performs the HTTP request and handles responses.

```mermaid
graph TB
FE["Frontend Client<br/>GiantsEye/lib/api.ts"] --> API["FastAPI Routes<br/>pcmEngine/src/pcm_engine/api/routes_portfolios.py"]
API --> Schemas["Request/Response Schemas<br/>requests.py, portfolio.py"]
API --> Engine["Portfolio Engine Service<br/>build_portfolios(...)"]
Engine --> Cache["Workbook Cache<br/>workbook_cache.py"]
```

**Diagram sources**
- [routes_portfolios.py:27-42](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L42)
- [api.ts:83-92](file://GiantsEye/lib/api.ts#L83-L92)

**Section sources**
- [routes_portfolios.py:1-86](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L1-L86)
- [api.ts:81-92](file://GiantsEye/lib/api.ts#L81-L92)

## Core Components
- Endpoint: POST /portfolios/preview
- Request Schema: PreviewRequest (inherits from WorkbookPortfolioRequest)
- Response Model: PreviewResponse
- Preview Mode: Runs the portfolio engine in preview mode to avoid persistence and reduce payload size
- Truncated Results: Limits rejected brands to top 10 and omits per-product detail for rejected brands

Key implementation references:
- Endpoint definition and preview mode flag passed to the engine
- PreviewRequest inherits workbook_id, filters, and portfolio configuration parameters
- PreviewResponse model returned by the endpoint

**Section sources**
- [routes_portfolios.py:27-42](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L42)
- [requests.py:10-11](file://pcmEngine/src/pcm_engine/schemas/requests.py#L10-L11)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

## Architecture Overview
The preview flow retrieves cached workbook data, runs the portfolio engine in preview mode, and returns a compact response.

```mermaid
sequenceDiagram
participant Client as "Frontend Client"
participant API as "FastAPI Router"
participant Cache as "Workbook Cache"
participant Engine as "Portfolio Engine"
participant Resp as "PreviewResponse"
Client->>API : "POST /portfolios/preview"
API->>Cache : "Get workbook by workbook_id"
Cache-->>API : "Workbook products and brands"
API->>Engine : "build_portfolios(..., preview=True)"
Engine-->>API : "PreviewResponse or dict-like result"
API->>Resp : "Normalize to PreviewResponse (set truncated if needed)"
API-->>Client : "200 OK PreviewResponse"
```

**Diagram sources**
- [routes_portfolios.py:27-42](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L42)

## Detailed Component Analysis

### Endpoint Definition and Behavior
- Path: POST /portfolios/preview
- Purpose: Execute portfolio engine with filters/config and return a lightweight preview without persistence
- Preview Mode: preview=True ensures no persistent state is created
- Truncated Results: If the engine returns a dict-like result, the endpoint wraps it into PreviewResponse and sets truncated=true to indicate size-limited output

Implementation highlights:
- Retrieves workbook data via cache.get(workbook_id)
- Calls build_portfolios with preview=True
- Normalizes response to PreviewResponse and sets truncated when appropriate

**Section sources**
- [routes_portfolios.py:27-42](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L42)

### PreviewRequest Schema
PreviewRequest extends WorkbookPortfolioRequest and includes:
- workbook_id: Identifies the cached workbook to use for preview
- filters: Parameter ranges and other filtering criteria applied during preview
- portfolio configuration: Portfolio-level settings such as level and presentation mode

PreviewRequest is defined as an empty subclass of WorkbookPortfolioRequest, inheriting all parent fields.

**Section sources**
- [requests.py:10-11](file://pcmEngine/src/pcm_engine/schemas/requests.py#L10-L11)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

### PreviewResponse Model
- Returned by the preview endpoint
- Indicates whether results are truncated (truncated=true) when the response was normalized from a dict-like result
- Contains selected brands and related summary data; rejected brands are truncated to top 10 and per-product detail is omitted for rejected brands

Integration note:
- Frontend client expects PreviewResponse and handles truncated=true to adjust UI rendering

**Section sources**
- [routes_portfolios.py:39-41](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L39-L41)
- [PCM_ENGINE_BLUEPRINT.md:1426-1435](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1426-L1435)

### Frontend Integration Pattern
The frontend provides a convenience function to call the preview endpoint:
- Function: previewPortfolio(req: PreviewRequest): Promise<PreviewResponse>
- HTTP Method: POST
- Headers: Content-Type: application/json
- Body: Serialized PreviewRequest
- Response Handling: Uses a shared handler to parse JSON responses

```mermaid
sequenceDiagram
participant UI as "UI Component"
participant Client as "previewPortfolio()"
participant Server as "POST /portfolios/preview"
UI->>Client : "Call with PreviewRequest"
Client->>Server : "POST JSON payload"
Server-->>Client : "PreviewResponse"
Client-->>UI : "Return PreviewResponse"
```

**Diagram sources**
- [api.ts:83-92](file://GiantsEye/lib/api.ts#L83-L92)

**Section sources**
- [api.ts:83-92](file://GiantsEye/lib/api.ts#L83-L92)

### Preview Workflow Examples
Common scenarios:
- Real-time recommendation updates while adjusting filters in the UI
- Rapid iteration on portfolio configuration without persisting results
- Previews before exporting full results

Example curl usage (from project docs):
- Demonstrates typical PreviewRequest payload structure including workbook_id, filters, and portfolio configuration

**Section sources**
- [api.md:153-168](file://pcmEngine/docs/api.md#L153-L168)

### Truncated Results Handling
Behavior:
- Rejected brands are limited to top 10 (by score)
- Per-product detail is omitted for rejected brands
- Response is marked truncated=true when normalized from a dict-like result

Why this matters:
- Keeps preview responses small for fast UI updates
- Provides actionable insights without overwhelming data

**Section sources**
- [PCM_ENGINE_BLUEPRINT.md:1426-1435](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1426-L1435)
- [routes_portfolios.py:39-41](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L39-L41)

## Dependency Analysis
The preview endpoint depends on:
- Request schema inheritance (PreviewRequest from WorkbookPortfolioRequest)
- Response normalization to PreviewResponse
- Portfolio engine service configured for preview mode
- Workbook cache for retrieving workbook data

```mermaid
graph LR
Req["PreviewRequest<br/>requests.py"] --> API["routes_portfolios.py"]
API --> Engine["build_portfolios(preview=True)"]
API --> Cache["workbook_cache.py"]
Engine --> Resp["PreviewResponse<br/>portfolio.py"]
```

**Diagram sources**
- [requests.py:10-11](file://pcmEngine/src/pcm_engine/schemas/requests.py#L10-L11)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [routes_portfolios.py:27-42](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L42)

**Section sources**
- [requests.py:10-11](file://pcmEngine/src/pcm_engine/schemas/requests.py#L10-L11)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [routes_portfolios.py:27-42](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L27-L42)

## Performance Considerations
- Preview mode avoids persistence and reduces payload size by truncating rejected brands and omitting per-product details for rejected brands
- Keep filter sets concise to minimize computation and response size
- Use preview for rapid iteration; switch to build/export for full diagnostics and persistence

## Troubleshooting Guide
Common issues and resolutions:
- WORKBOOK_NOT_FOUND: Ensure workbook_id matches a cached workbook; re-upload the workbook if missing
- Unexpectedly large previews: Narrow filters or reduce portfolio scope
- Truncated responses: Expected for preview mode; use build endpoint for full results

Error response format (consistent shape):
- error.code, error.message, error.details (includes workbook_id when relevant)

**Section sources**
- [routes_portfolios.py:19-21](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L19-L21)
- [PCM_ENGINE_BLUEPRINT.md:1458-1477](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md#L1458-L1477)

## Conclusion
The POST /portfolios/preview endpoint enables fast, non-persistent portfolio previews suitable for interactive UI workflows. By truncating results and omitting detailed rejected-brand data, it delivers responsive feedback during configuration and filtering iterations. Integrate via the frontend previewPortfolio function and switch to the build/export endpoints when full diagnostics and persistence are required.