# Request and Response Models

<cite>
**Referenced Files in This Document**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [api.md](file://pcmEngine/docs/api.md)
- [README.md](file://pcmEngine/README.md)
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
This document describes the API request and response models used by the PCM Engine backend. It focuses on BuildRequest, PreviewRequest, ExportRequest, WorkbookPortfolioRequest, and related portfolio configuration objects. The goal is to explain field definitions, data types, validation rules, serialization formats, inheritance relationships, and shared properties across request types. Examples of request payloads and corresponding response structures are included to guide integration.

## Project Structure
The request and response models are defined in the schemas module and consumed by API routes. The primary files of interest are:
- Request models and shared base types: [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- Portfolio configuration models: [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- Workbook-related models: [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- Enumerations used in models: [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- Filters specification: [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- API route handlers: [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py), [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- API documentation: [api.md](file://pcmEngine/docs/api.md)

```mermaid
graph TB
subgraph "Schemas"
REQ["requests.py"]
POR["portfolio.py"]
WKB["workbook.py"]
ENUMS["enums.py"]
FILT["filters.py"]
end
subgraph "API Routes"
RPORT["routes_portfolios.py"]
RWORK["routes_workbooks.py"]
end
REQ --> RPORT
REQ --> RWORK
POR --> RPORT
WKB --> RWORK
ENUMS --> REQ
ENUMS --> POR
ENUMS --> WKB
FILT --> REQ
FILT --> POR
```

**Diagram sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

**Section sources**
- [api.md](file://pcmEngine/docs/api.md)
- [README.md](file://pcmEngine/README.md)

## Core Components
This section introduces the principal request and response models and their roles in the system.

- BuildRequest: Base request for building workbooks and portfolios. Includes workbook identifiers, portfolio configuration, and optional preview/export flags.
- PreviewRequest: Extends BuildRequest to request a preview of the workbook or portfolio without persisting results.
- ExportRequest: Extends BuildRequest to request a structured export payload suitable for downstream processing.
- WorkbookPortfolioRequest: Specialized request for portfolio operations tied to workbook data.
- Portfolio configuration objects: Define how to group, rank, and score brands within a workbook context.

Key shared properties across request types include workbook identifiers, portfolio configuration blocks, and validation flags. Serialization follows JSON semantics with typed fields and enumerations.

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

## Architecture Overview
The request models are processed by API routes that orchestrate workbook parsing, portfolio computation, and export generation. The following sequence illustrates the typical flow for a build operation.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Routes as "routes_portfolios.py / routes_workbooks.py"
participant Schemas as "requests.py / portfolio.py"
participant Services as "Services Layer"
Client->>Routes : "POST /portfolios/build or /workbooks/build"
Routes->>Schemas : "Parse and validate request payload"
Schemas-->>Routes : "Typed request object"
Routes->>Services : "Execute build/preview/export pipeline"
Services-->>Routes : "Result payload"
Routes-->>Client : "Response (JSON)"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

## Detailed Component Analysis

### BuildRequest
BuildRequest serves as the foundational request type for workbook and portfolio operations. It encapsulates:
- Workbook identifiers: Unique keys identifying the workbook(s) to process.
- Portfolio configuration: A block defining how to segment, filter, and compute scores per brand.
- Optional flags: Indicators for preview mode and export mode.
- Validation flags: Controls strictness of input validation during processing.

Serialization format: JSON object with typed fields. Enumerations are serialized as their string values.

Validation rules:
- Workbook identifiers must be present and non-empty.
- Portfolio configuration must conform to schema expectations.
- Preview/export flags must be boolean values.
- Validation flags must match supported enumeration values.

Example request payload (paths):
- [BuildRequest payload example](file://pcmEngine/docs/api.md)

Example response structure (paths):
- [BuildResponse example](file://pcmEngine/docs/api.md)

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [api.md](file://pcmEngine/docs/api.md)

### PreviewRequest
PreviewRequest extends BuildRequest to enable non-persistent previews. It inherits all fields from BuildRequest and adds:
- Preview-specific flags to control output shape and verbosity.

Serialization and validation mirror BuildRequest with additional preview-specific constraints.

Example request payload (paths):
- [PreviewRequest payload example](file://pcmEngine/docs/api.md)

Example response structure (paths):
- [PreviewResponse example](file://pcmEngine/docs/api.md)

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [api.md](file://pcmEngine/docs/api.md)

### ExportRequest
ExportRequest extends BuildRequest to produce structured export-ready payloads. It inherits all fields from BuildRequest and adds:
- Export-specific formatting controls and metadata.

Serialization and validation mirror BuildRequest with export-specific constraints.

Example request payload (paths):
- [ExportRequest payload example](file://pcmEngine/docs/api.md)

Example response structure (paths):
- [ExportResponse example](file://pcmEngine/docs/api.md)

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [api.md](file://pcmEngine/docs/api.md)

### WorkbookPortfolioRequest
WorkbookPortfolioRequest is tailored for portfolio operations that rely on workbook data. It includes:
- Workbook identifiers for data sourcing.
- Portfolio configuration tailored to workbook columns and rows.
- Optional preview/export flags aligned with BuildRequest.

Serialization and validation align with BuildRequest while emphasizing workbook-specific constraints.

Example request payload (paths):
- [WorkbookPortfolioRequest payload example](file://pcmEngine/docs/api.md)

Example response structure (paths):
- [WorkbookPortfolioResponse example](file://pcmEngine/docs/api.md)

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [api.md](file://pcmEngine/docs/api.md)

### Portfolio Configuration Objects
Portfolio configuration defines how to compute scores across brands within a workbook. Key objects include:
- Brand scoring configuration: Defines metrics, weights, and aggregation rules.
- Filtering rules: Select subsets of rows using operators and value comparisons.
- Grouping and ranking directives: Control segmentation and ordering of results.
- Column mapping: Ensures workbook columns are correctly interpreted.

Serialization format: JSON objects with typed fields and enumerations. Filters are expressed using operator/value pairs.

Validation rules:
- Operators must belong to supported enumerations.
- Value types must match column types.
- Grouping/ranking directives must reference existing columns.
- Weights must sum appropriately when required.

Example request payload (paths):
- [Portfolio configuration example](file://pcmEngine/docs/api.md)

Example response structure (paths):
- [Portfolio computation result example](file://pcmEngine/docs/api.md)

**Section sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [api.md](file://pcmEngine/docs/api.md)

### Inheritance and Shared Properties
The request hierarchy is designed around a shared base:
- BuildRequest: Base request with workbook identifiers and portfolio configuration.
- PreviewRequest: Extends BuildRequest with preview controls.
- ExportRequest: Extends BuildRequest with export controls.
- WorkbookPortfolioRequest: Specialized request for workbook-backed portfolio operations.

Shared properties include workbook identifiers, portfolio configuration blocks, and validation flags. Enumerations and filters are consistently applied across all variants.

```mermaid
classDiagram
class BuildRequest {
+identifiers
+portfolio_config
+validation_flags
}
class PreviewRequest {
+preview_flags
}
class ExportRequest {
+export_format
}
class WorkbookPortfolioRequest {
+workbook_context
}
BuildRequest <|-- PreviewRequest
BuildRequest <|-- ExportRequest
BuildRequest <|-- WorkbookPortfolioRequest
```

**Diagram sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### Data Types and Serialization Formats
- Primitive types: Strings, booleans, integers, floats.
- Collections: Arrays of primitives or nested objects.
- Enumerations: Serialized as string values; validated against allowed sets.
- Nested objects: Portfolio configurations, filters, and workbook metadata.

Serialization follows JSON semantics. Nullability is explicit in model definitions; optional fields may be omitted in requests.

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

### Validation Rules
- Required fields: Must be present and non-empty where marked.
- Type checks: Values must match declared types.
- Enumeration bounds: Values must belong to allowed sets.
- Cross-field constraints: Relationships between fields (e.g., weights, operators) must be consistent.
- Portfolio-specific rules: Grouping and ranking must reference valid columns; filters must use supported operators.

Validation errors return structured responses indicating the offending field and reason.

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

### Example Workflows
Below are conceptual request/response examples mapped to the documented API surface. Replace these with actual request/response bodies from the API documentation.

- Build workflow
  - Request: [BuildRequest payload example](file://pcmEngine/docs/api.md)
  - Response: [BuildResponse example](file://pcmEngine/docs/api.md)

- Preview workflow
  - Request: [PreviewRequest payload example](file://pcmEngine/docs/api.md)
  - Response: [PreviewResponse example](file://pcmEngine/docs/api.md)

- Export workflow
  - Request: [ExportRequest payload example](file://pcmEngine/docs/api.md)
  - Response: [ExportResponse example](file://pcmEngine/docs/api.md)

- Workbook portfolio workflow
  - Request: [WorkbookPortfolioRequest payload example](file://pcmEngine/docs/api.md)
  - Response: [WorkbookPortfolioResponse example](file://pcmEngine/docs/api.md)

**Section sources**
- [api.md](file://pcmEngine/docs/api.md)

## Dependency Analysis
The request models depend on:
- Enumerations for constrained values.
- Filters specification for row selection logic.
- Portfolio configuration for scoring and grouping.
- API routes for request parsing and response generation.

```mermaid
graph LR
ENUMS["enums.py"] --> REQ["requests.py"]
FILT["filters.py"] --> REQ
PORCFG["portfolio.py"] --> REQ
WKB["workbook.py"] --> REQ
REQ --> RPORT["routes_portfolios.py"]
REQ --> RWORK["routes_workbooks.py"]
```

**Diagram sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

## Performance Considerations
- Prefer compact request payloads by omitting optional fields when defaults suffice.
- Use preview mode for iterative development to reduce processing overhead.
- Batch workbook identifiers when applicable to minimize repeated parsing.
- Leverage efficient filtering and grouping to limit dataset sizes early in the pipeline.

## Troubleshooting Guide
Common issues and resolutions:
- Validation errors: Ensure all enumeration values are valid and types match expectations.
- Missing fields: Verify required fields are present in the request payload.
- Portfolio misconfiguration: Confirm grouping and ranking references align with workbook columns.
- Export failures: Validate export format and metadata alignment with downstream consumers.

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

## Conclusion
The request and response models provide a robust foundation for building, previewing, and exporting workbook and portfolio computations. By adhering to the defined data types, validation rules, and serialization formats, clients can reliably integrate with the API and receive predictable responses.