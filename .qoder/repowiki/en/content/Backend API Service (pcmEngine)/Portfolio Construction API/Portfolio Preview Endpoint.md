# Portfolio Preview Endpoint

<cite>
**Referenced Files in This Document**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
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
This document explains the portfolio preview endpoint functionality, focusing on the `/portfolios/preview` endpoint. It covers request and response schemas, preview mode logic, constraint validation, and how preview differs from the build endpoint. It also documents the PreviewRequest and PreviewResponse models, provides practical examples of preview requests with various constraint configurations, and outlines performance considerations and use cases within the portfolio construction workflow.

## Project Structure
The portfolio preview endpoint resides in the Python backend service under the pcmEngine module. Key components include:
- API route definition for portfolios
- Schemas for portfolio-related models and requests
- Tests validating the preview endpoint behavior

```mermaid
graph TB
subgraph "Backend API Layer"
Routes["routes_portfolios.py<br/>Defines /portfolios/preview"]
end
subgraph "Schemas"
PortfolioSchema["portfolio.py<br/>Portfolio models"]
RequestSchema["requests.py<br/>PreviewRequest/PreviewResponse"]
end
subgraph "Tests"
TestCases["test_api_portfolios.py<br/>Preview endpoint tests"]
end
Routes --> RequestSchema
Routes --> PortfolioSchema
TestCases --> Routes
TestCases --> RequestSchema
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)

## Core Components
The portfolio preview endpoint enables clients to compute a portfolio preview without persisting the result. It accepts constraints and returns a preview payload suitable for immediate consumption in the frontend.

Key capabilities:
- Accepts a PreviewRequest containing constraints and optional parameters
- Validates constraints according to schema rules
- Computes a preview result without saving to permanent storage
- Returns a PreviewResponse with preview-specific fields and metadata

Preview vs. Build differences:
- Preview endpoint computes and returns a preview result without persistence
- Build endpoint persists the computed portfolio and returns identifiers for later retrieval
- PreviewResponse omits persistent identifiers and focuses on immediate usability

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

## Architecture Overview
The preview endpoint follows a layered architecture:
- API layer: route registration and request routing
- Schema layer: request/response models and validation
- Service layer: portfolio computation logic (invoked via engine)
- Persistence layer: preview bypasses persistence, build uses it

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_portfolios.py"
participant Schema as "requests.py"
participant Engine as "portfolio_engine.py"
Client->>API : "POST /portfolios/preview"
API->>Schema : "Parse and validate PreviewRequest"
Schema-->>API : "Validated request"
API->>Engine : "Compute preview with constraints"
Engine-->>API : "Preview result"
API-->>Client : "PreviewResponse"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

## Detailed Component Analysis

### PreviewRequest Model
PreviewRequest defines the shape of incoming requests to the preview endpoint. Typical fields include:
- Constraints: filters, groupings, rankings, and scoring parameters
- Preview mode flags: toggles for preview-specific behavior
- Optional metadata: client-provided context for preview computation

Validation rules:
- Required fields must be present
- Constraint values must adhere to allowed enumerations and ranges
- Preview mode flags must conform to supported values

PreviewRequest usage:
- Used to drive preview computation without persistence
- Supports iterative refinement of constraints before committing to a build

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### PreviewResponse Model
PreviewResponse defines the shape of the preview endpoint’s output. Typical fields include:
- Preview data: computed portfolio segments, metrics, and summaries
- Metadata: timestamps, preview identifiers, and provenance info
- Warnings or notices: constraint-related messages or recommendations

PreviewResponse characteristics:
- Designed for immediate rendering in the UI
- Omits persistent identifiers used by the build endpoint
- Includes preview-specific metadata for auditability

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### Preview Mode Logic
Preview mode controls how constraints are interpreted during computation:
- Constraint enforcement: strict validation without persistence
- Preview-only flags: toggles affecting preview behavior
- Result shaping: ensures response is optimized for UI consumption

Preview mode validation:
- Ensures preview-specific flags are mutually compatible
- Validates that preview constraints do not exceed allowed limits

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### Constraint Validation
Constraint validation occurs at the schema level:
- Enumerations: filters and scoring parameters must match supported values
- Ranges: numeric constraints must fall within acceptable bounds
- Dependencies: certain constraints require others to be present

Validation outcomes:
- Successful validation: request proceeds to computation
- Validation errors: returned with detailed messages and affected fields

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### Preview vs. Build Differences
- Preview endpoint:
  - No persistence
  - Immediate feedback for UI
  - PreviewResponse fields tailored for rendering
- Build endpoint:
  - Persists portfolio
  - Returns identifiers for subsequent retrieval
  - Response includes persistent identifiers

Differences in request/response:
- PreviewRequest supports preview-only flags
- PreviewResponse excludes persistent identifiers
- BuildRequest and BuildResponse include persistence-related fields

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### Practical Examples

Example 1: Basic preview with filters and grouping
- Request: PreviewRequest with category filter and brand grouping
- Expected response: PreviewResponse with grouped results and summary metrics
- Use case: Validate grouping strategy before building a persistent portfolio

Example 2: Preview with ranking constraints
- Request: PreviewRequest with top-N ranking and score threshold
- Expected response: PreviewResponse with ranked items meeting thresholds
- Use case: Explore ranking sensitivity to threshold changes

Example 3: Preview with preview-only flags
- Request: PreviewRequest enabling preview-specific optimizations
- Expected response: PreviewResponse with preview metadata and warnings
- Use case: Iterate quickly on preview logic without persistence overhead

Note: These examples illustrate typical scenarios. Specific field names and validation rules are defined in the schema files.

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)

## Dependency Analysis
The preview endpoint depends on:
- API route registration for endpoint exposure
- Schema validation for request parsing and constraint checks
- Portfolio engine for computation logic
- Tests for behavior verification

```mermaid
graph LR
API["routes_portfolios.py"] --> SCHEMA["requests.py"]
API --> PORTFOLIO_SCHEMA["portfolio.py"]
API --> ENGINE["portfolio_engine.py"]
TESTS["test_api_portfolios.py"] --> API
TESTS --> SCHEMA
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)

## Performance Considerations
- Preview endpoint prioritizes speed over persistence:
  - Avoids database writes
  - Uses in-memory computation where possible
- Constraint validation reduces unnecessary computation by failing fast on invalid inputs
- PreviewResponse is shaped for minimal serialization overhead
- Iterative previews enable rapid feedback loops in the UI

Best practices:
- Keep preview constraints scoped to reduce computation time
- Use preview-only flags to optimize preview logic
- Cache frequently used constraints at the client when appropriate

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Validation errors: Review PreviewRequest fields against schema rules; ensure enumerations and ranges are valid
- Preview timeout: Reduce constraint scope or simplify ranking/grouping
- Unexpected preview results: Verify preview-only flags and constraint dependencies

Testing resources:
- Preview endpoint tests validate request/response shapes and error conditions

**Section sources**
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)

## Conclusion
The portfolio preview endpoint provides a fast, validated pathway to compute and render portfolio results without persistence. By leveraging PreviewRequest and PreviewResponse models, it supports iterative exploration of constraints, ranking, and grouping strategies. Compared to the build endpoint, preview emphasizes responsiveness and immediate feedback, making it ideal for interactive portfolio construction workflows.