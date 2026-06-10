# Data Models and Schemas

<cite>
**Referenced Files in This Document**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [filter_request.ts](file://GiantsEye/lib/filter-request.ts)
- [types.ts](file://GiantsEye/lib/types.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
- [api.md](file://pcmEngine/docs/api.md)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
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
This document describes the data models and schemas used by the PCM Engine API and the GiantsEye frontend. It focuses on Pydantic models for request and response validation, workbook schema definitions, portfolio models, and filter configurations. It also covers serialization patterns, validation logic, and practical usage examples for API consumers.

## Project Structure
The data modeling layer is primarily implemented in the PCM Engine Python package under the schemas module. The frontend (GiantsEye) defines TypeScript types and request builders that align with the backend schemas.

```mermaid
graph TB
subgraph "PCM Engine Backend"
S["schemas/"]
S --> E["enums.py"]
S --> F["filters.py"]
S --> P["portfolio.py"]
S --> RQ["requests.py"]
S --> W["workbook.py"]
API["api/"]
API --> RP["routes_portfolios.py"]
API --> RW["routes_workbooks.py"]
SVC["services/"]
SVC --> PE["portfolio_engine.py"]
SVC --> WP["workbook_parser.py"]
end
subgraph "GiantsEye Frontend"
TS["lib/types.ts"]
TR["lib/filter-request.ts"]
UI["app/portfolio/PortfolioBuilder.tsx"]
FP["components/portfolio/filter-panel.tsx"]
RP2["components/portfolio/results-panel.tsx"]
end
TS --> TR
TR --> API
UI --> API
FP --> TR
RP2 --> API
```

**Diagram sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [types.ts](file://GiantsEye/lib/types.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)

**Section sources**
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
- [api.md](file://pcmEngine/docs/api.md)

## Core Components
This section outlines the primary schema modules and their roles:

- Enums: Defines categorical constants used across models.
- Filters: Encapsulates filter configuration structures for workbook and portfolio queries.
- Portfolio: Specifies portfolio creation, update, and result data structures.
- Requests: Declares API request bodies and query parameters validated by Pydantic.
- Workbook: Describes workbook metadata and parsed row structures.

These modules are consumed by FastAPI route handlers and service layers, ensuring consistent validation and serialization.

**Section sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

## Architecture Overview
The data model architecture enforces validation at the API boundary and ensures consistent transformation between raw inputs and internal representations.

```mermaid
graph TB
Client["Client Request"] --> Route["FastAPI Route Handler"]
Route --> Validator["Pydantic Model Validation"]
Validator --> Service["Service Layer"]
Service --> DB["Internal Data Structures"]
DB --> Response["Serialized Response"]
Response --> Client
subgraph "Schema Modules"
E["enums.py"]
F["filters.py"]
P["portfolio.py"]
RQ["requests.py"]
W["workbook.py"]
end
Route --> E
Route --> F
Route --> P
Route --> RQ
Route --> W
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

## Detailed Component Analysis

### Enumerations
Defines shared categorical values used across filters and models.

- Purpose: Centralized enumeration of categories such as status, type, and dimension values.
- Usage: Imported by filters and models to constrain allowable values.
- Validation: Enforced by Pydantic during deserialization.

**Section sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

### Filter Models
Encapsulates filter configuration structures for workbook and portfolio queries.

- FilterBase: Shared base fields for workbook and portfolio filters.
- WorkbookFilter: Adds workbook-specific fields (e.g., sheet selection, date range).
- PortfolioFilter: Adds portfolio-specific fields (e.g., scoring criteria, grouping keys).
- Validation: Ensures only supported operators and values are accepted.

```mermaid
classDiagram
class FilterBase {
+string operator
+any value
}
class WorkbookFilter {
+string sheet_name
+date_range date_range
}
class PortfolioFilter {
+string group_by
+string scoring_method
}
FilterBase <|-- WorkbookFilter
FilterBase <|-- PortfolioFilter
```

**Diagram sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

**Section sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

### Portfolio Models
Defines portfolio creation, update, and result structures.

- PortfolioCreate: Request body for creating a new portfolio.
- PortfolioUpdate: Request body for updating an existing portfolio.
- PortfolioOut: Response body for portfolio details and computed metrics.
- Validation: Ensures required fields are present and types match expectations.

```mermaid
classDiagram
class PortfolioCreate {
+string name
+string description
+dict filters
}
class PortfolioUpdate {
+dict filters
}
class PortfolioOut {
+uuid id
+string name
+dict metrics
}
PortfolioCreate --> PortfolioOut : "creates"
PortfolioUpdate --> PortfolioOut : "updates"
```

**Diagram sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

**Section sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

### Request Models
Declares API request bodies and query parameters.

- WorkbookUpload: Multipart form fields for workbook upload.
- PortfolioQueryParams: Query parameters for portfolio listing and filtering.
- Validation: Validates presence and types of fields; coerces types where applicable.

```mermaid
classDiagram
class WorkbookUpload {
+str file
+str metadata
}
class PortfolioQueryParams {
+int limit
+int offset
+list filters
}
WorkbookUpload <.. routes_workbooks.py : "validated by"
PortfolioQueryParams <.. routes_portfolios.py : "validated by"
```

**Diagram sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### Workbook Schema
Describes workbook metadata and parsed row structures.

- WorkbookMeta: Metadata extracted from uploaded workbooks.
- WorkbookRow: Normalized row representation after parsing.
- Validation: Ensures required columns exist and types are coherent.

```mermaid
classDiagram
class WorkbookMeta {
+uuid id
+string filename
+datetime created_at
}
class WorkbookRow {
+dict fields
+dict metadata
}
WorkbookMeta --> WorkbookRow : "parses"
```

**Diagram sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

**Section sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

### Frontend Types and Request Builders
The frontend defines TypeScript types and a filter request builder aligned with backend schemas.

- types.ts: TypeScript equivalents of backend models for client-side typing.
- filter-request.ts: Builds HTTP requests for filters and integrates with route handlers.
- Usage: Used by UI components to construct requests and render results.

```mermaid
sequenceDiagram
participant UI as "PortfolioBuilder.tsx"
participant FR as "filter-request.ts"
participant API as "routes_portfolios.py"
UI->>FR : Build filter payload
FR->>API : POST /portfolios?filters=...
API-->>FR : PortfolioOut JSON
FR-->>UI : Render results
```

**Diagram sources**
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

**Section sources**
- [types.ts](file://GiantsEye/lib/types.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)

## Dependency Analysis
The schema modules depend on Pydantic for validation and are consumed by route handlers and services.

```mermaid
graph LR
E["enums.py"] --> F["filters.py"]
E --> P["portfolio.py"]
E --> RQ["requests.py"]
E --> W["workbook.py"]
F --> RP["routes_portfolios.py"]
P --> RP
RQ --> RW["routes_workbooks.py"]
W --> RW
RP --> PE["portfolio_engine.py"]
RW --> WP["workbook_parser.py"]
```

**Diagram sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)

**Section sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)

## Performance Considerations
- Prefer minimal validation overhead by limiting nested model construction when not needed.
- Use Pydantic’s field-level validators judiciously to avoid expensive computations on every request.
- Batch operations for workbook parsing to reduce repeated validations.
- Cache frequently accessed workbook metadata to minimize re-parsing costs.

## Troubleshooting Guide
Common validation errors and resolutions:

- Invalid enum value: Ensure the value matches the allowed set defined in enums.
- Missing required fields: Verify all required fields are present in the request body.
- Type mismatch: Confirm the payload types align with model definitions (e.g., UUID format, datetime parsing).
- Unsupported filter operator: Use only operators permitted by the filter schema.

Operational tips:
- Enable FastAPI’s built-in validation error responses to surface detailed messages.
- Log raw payloads and validation exceptions for debugging.
- Use frontend filter-request.ts to serialize filters consistently before sending to the backend.

**Section sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)

## Conclusion
The PCM Engine employs a robust schema layer using Pydantic to enforce strong validation and serialization across API boundaries. The GiantsEye frontend complements this with TypeScript types and request builders that mirror backend models. Together, they provide a consistent contract for workbook ingestion, portfolio construction, and filtered querying, enabling reliable and maintainable integrations.