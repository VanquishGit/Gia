# API Schemas and Data Models

<cite>
**Referenced Files in This Document**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [api.md](file://pcmEngine/docs/api.md)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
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
This document provides comprehensive documentation for the API data models and schemas used by the PCM Engine backend. It focuses on request and response models including WorkbookInspection, ParseWorkbookResponse, PreviewResponse, BuildResponse, and ExportRequest. It also documents schema_version requirements, portfolio configuration objects, filter parameter structures, enum definitions, validation rules, data types, and serialization formats across all API endpoints.

## Project Structure
The API schemas and models are organized under the Python package pcm_engine.schemas, with supporting service implementations under pcm_engine.services and API route handlers under pcm_engine.api. The documentation for API endpoints is maintained in pcmEngine/docs/api.md.

```mermaid
graph TB
subgraph "Schemas"
E["enums.py"]
F["filters.py"]
P["portfolio.py"]
R["requests.py"]
W["workbook.py"]
end
subgraph "API Routes"
RW["routes_workbooks.py"]
RP["routes_portfolios.py"]
end
subgraph "Services"
XE["xlsx_exporter.py"]
WP["workbook_parser.py"]
MB["metadata_builder.py"]
end
RW --> WP
RW --> MB
RP --> XE
RW --> E
RW --> F
RW --> W
RP --> E
RP --> F
RP --> P
R --> W
```

**Diagram sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)

**Section sources**
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
- [api.md](file://pcmEngine/docs/api.md)

## Core Components
This section documents the primary data models and their roles in API interactions.

- WorkbookInspection
  - Purpose: Describes inspection metadata and status for uploaded workbooks.
  - Key fields: identification of workbook, inspection status, timestamps, and optional error details.
  - Validation: Presence checks for required identifiers; status constrained by enum values.
  - Serialization: JSON representation for API responses.

- ParseWorkbookResponse
  - Purpose: Encapsulates parsing results after processing a workbook upload.
  - Key fields: workbook identifier, parsed metadata, column mappings, and processing status.
  - Validation: Required fields must be present; column mappings validated against schema_version.
  - Serialization: JSON payload returned by workbook parsing endpoints.

- PreviewResponse
  - Purpose: Provides preview data for filtered and scored results prior to export.
  - Key fields: preview rows, applied filters, scoring summary, and pagination metadata.
  - Validation: Pagination bounds enforced; filter applicability verified.
  - Serialization: JSON for client-side rendering.

- BuildResponse
  - Purpose: Aggregates portfolio configuration and build status after portfolio creation.
  - Key fields: portfolio identifier, configuration object, build steps, and completion status.
  - Validation: Portfolio configuration conforms to portfolio.py schema; build steps validated.
  - Serialization: JSON response for portfolio build endpoints.

- ExportRequest
  - Purpose: Specifies export parameters for generating downloadable files.
  - Key fields: workbook identifier, selected filters, output format, and export options.
  - Validation: Required identifiers; format constrained by supported enumerations.
  - Serialization: JSON body for export endpoints.

**Section sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

## Architecture Overview
The API schema layer interacts with route handlers and services to process workbook uploads, apply filters, score brands, and produce exports. The following diagram maps the primary components and their relationships.

```mermaid
graph TB
Client["Client"]
RW["routes_workbooks.py"]
RP["routes_portfolios.py"]
WP["workbook_parser.py"]
MB["metadata_builder.py"]
XE["xlsx_exporter.py"]
E["enums.py"]
F["filters.py"]
P["portfolio.py"]
W["workbook.py"]
R["requests.py"]
Client --> RW
Client --> RP
RW --> WP
RW --> MB
RP --> XE
RW --> E
RW --> F
RW --> W
RP --> E
RP --> F
RP --> P
R --> W
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

## Detailed Component Analysis

### Enum Definitions
Enums define constrained sets of values used across filters, statuses, and export formats. They ensure consistent validation and serialization across endpoints.

- Status enums: Used to represent processing states (e.g., pending, parsing, ready, error).
- Filter operator enums: Define supported comparison operators for filter expressions.
- Export format enums: Restrict output formats to supported types.

Validation rules:
- Enum values must match predefined constants.
- Unknown values are rejected during deserialization.

Serialization:
- Enums serialize to their string representations in JSON.

**Section sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

### Filter Parameter Structures
Filters enable dynamic selection and scoring of data rows. The filter schema supports:
- Field-based comparisons using operator enums.
- Logical combinations (AND/OR) for composite conditions.
- Numeric ranges, string patterns, and boolean selections.

Validation rules:
- Each filter expression validates operator compatibility with field type.
- Composite filters enforce balanced logical groupings.
- Range filters require min <= max.

Serialization:
- Filters serialize to nested JSON structures with operator and value fields.

```mermaid
classDiagram
class FilterExpression {
+field : string
+operator : Enum
+value : any
}
class CompositeFilter {
+logical_operator : Enum
+expressions : FilterExpression[]
}
FilterExpression <.. CompositeFilter : "used in"
```

**Diagram sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

**Section sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

### Portfolio Configuration Objects
Portfolio configurations define how workbooks are transformed into actionable scoring portfolios. The schema includes:
- Column mappings for required metrics.
- Scoring rules and thresholds.
- Grouping and ranking parameters.
- Export preferences.

Validation rules:
- Required columns must be present in the workbook.
- Scoring thresholds must be numeric and within acceptable ranges.
- Grouping keys must correspond to mapped columns.

Serialization:
- Configuration serializes to JSON with explicit typing for numeric and boolean fields.

```mermaid
classDiagram
class PortfolioConfig {
+name : string
+column_mappings : dict
+scoring_rules : dict
+grouping_params : dict
+ranking_params : dict
+export_prefs : dict
}
```

**Diagram sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

**Section sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

### Request and Response Models
This section documents the primary request and response models used by the API.

- WorkbookInspection
  - Fields: workbook_id, status, created_at, updated_at, error_details (optional).
  - Validation: workbook_id required; status must be a valid enum; timestamps must be ISO 8601.
  - Serialization: JSON object with snake_case keys.

- ParseWorkbookResponse
  - Fields: workbook_id, metadata, column_mappings, parsing_status.
  - Validation: metadata completeness; column_mappings aligned with schema_version.
  - Serialization: JSON payload for parse endpoint responses.

- PreviewResponse
  - Fields: rows, filters_applied, scoring_summary, pagination.
  - Validation: rows conform to expected schema; pagination bounds checked.
  - Serialization: JSON for client rendering.

- BuildResponse
  - Fields: portfolio_id, configuration, build_steps, status.
  - Validation: configuration adheres to portfolio schema; build_steps validated.
  - Serialization: JSON for portfolio build responses.

- ExportRequest
  - Fields: workbook_id, filters, format, export_options.
  - Validation: workbook_id exists; filters serialized from filter schema; format enum-checked.
  - Serialization: JSON body for export endpoints.

```mermaid
classDiagram
class WorkbookInspection {
+workbook_id : string
+status : Enum
+created_at : datetime
+updated_at : datetime
+error_details : string
}
class ParseWorkbookResponse {
+workbook_id : string
+metadata : dict
+column_mappings : dict
+parsing_status : Enum
}
class PreviewResponse {
+rows : list
+filters_applied : dict
+scoring_summary : dict
+pagination : dict
}
class BuildResponse {
+portfolio_id : string
+configuration : dict
+build_steps : list
+status : Enum
}
class ExportRequest {
+workbook_id : string
+filters : dict
+format : Enum
+export_options : dict
}
```

**Diagram sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

**Section sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### API Endpoint Workflows
The following sequence diagrams illustrate typical request/response flows for key endpoints.

#### Workbook Parsing Workflow
```mermaid
sequenceDiagram
participant C as "Client"
participant RW as "routes_workbooks.py"
participant WP as "workbook_parser.py"
participant MB as "metadata_builder.py"
C->>RW : "POST /workbooks/parse"
RW->>WP : "parse_workbook(file)"
WP->>MB : "build_metadata(parsed_data)"
MB-->>WP : "metadata"
WP-->>RW : "ParseWorkbookResponse"
RW-->>C : "200 OK with ParseWorkbookResponse"
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)

#### Portfolio Build Workflow
```mermaid
sequenceDiagram
participant C as "Client"
participant RP as "routes_portfolios.py"
participant XE as "xlsx_exporter.py"
C->>RP : "POST /portfolios/build"
RP->>XE : "export_to_xlsx(portfolio_config)"
XE-->>RP : "BuildResponse"
RP-->>C : "200 OK with BuildResponse"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

### Schema Version Requirements
schema_version governs compatibility between workbook uploads and parser expectations. It ensures:
- Column presence and types align with expected versions.
- Backward-compatible parsing rules.
- Graceful handling of unknown or unsupported versions.

Validation rules:
- schema_version must be present and recognized.
- Unsupported versions trigger a structured error response.

Serialization:
- schema_version included in workbook metadata and parse responses.

**Section sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

## Dependency Analysis
The schema layer depends on enums, filters, portfolio, requests, and workbook modules. Route handlers depend on services that implement workbook parsing, metadata building, and exporting. The dependency graph below reflects these relationships.

```mermaid
graph LR
E["enums.py"] --> RW["routes_workbooks.py"]
F["filters.py"] --> RW
W["workbook.py"] --> RW
P["portfolio.py"] --> RP
R["requests.py"] --> RW
R --> RP
RW --> WP["workbook_parser.py"]
RW --> MB["metadata_builder.py"]
RP --> XE["xlsx_exporter.py"]
```

**Diagram sources**
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

## Performance Considerations
- Prefer streaming or chunked processing for large workbook uploads to reduce memory overhead.
- Cache parsed metadata and intermediate results to avoid redundant computations.
- Validate filters early to minimize downstream processing costs.
- Use pagination in PreviewResponse to limit payload sizes for client rendering.

## Troubleshooting Guide
Common issues and resolutions:
- Invalid schema_version: Ensure workbook matches a supported schema_version; update client or server accordingly.
- Missing required fields: Verify workbook contains all required columns and metadata.
- Unsupported filter operators: Confirm operator enums are valid and compatible with target field types.
- Export failures: Validate ExportRequest fields and ensure workbook_id exists and is in a ready state.

**Section sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

## Conclusion
The API schemas and models provide a robust foundation for workbook ingestion, filtering, scoring, and export. By enforcing strict validation rules, using enumerated types, and maintaining clear serialization formats, the system ensures reliable interoperability across clients and services. Adhering to schema_version requirements and leveraging pagination and caching improves performance and scalability.