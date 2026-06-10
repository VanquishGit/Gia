# Workbook Parsing

<cite>
**Referenced Files in This Document**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)
- [inspect_workbook.py](file://asinRanking/tools/inspect_workbook.py)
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
This document describes the workbook parsing system responsible for transforming raw Excel workbooks into structured product data. It covers the ingestion flow from uploaded bytes, column mapping, type coercion, validation, and export. It also documents error handling, data quality checks, and performance considerations for processing large workbooks efficiently.

## Project Structure
The workbook parsing system spans several modules:
- API layer: exposes endpoints for workbook uploads and retrieval
- Services: orchestrates parsing, caching, and exporting
- Core: defines column mapping and type coercion logic
- Schemas: models the expected workbook structure and parsed outputs
- Tests: validate parsing behavior and transformations

```mermaid
graph TB
subgraph "API Layer"
RW["routes_workbooks.py"]
end
subgraph "Services"
WP["workbook_parser.py"]
WC["workbook_cache.py"]
XE["xlsx_exporter.py"]
end
subgraph "Core"
CM["column_mapping.py"]
TC["type_coercion.py"]
end
subgraph "Schemas"
WBS["workbook.py"]
end
RW --> WP
WP --> CM
WP --> TC
WP --> WC
WP --> XE
WC --> XE
XE --> WBS
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Core Components
- Column mapping: transforms raw column names to canonical keys and validates presence of required columns
- Type coercion: converts string values to appropriate Python types (numbers, booleans, dates) with fallbacks
- Workbook parser: orchestrates reading, mapping, and transforming workbook data
- Workbook cache: stores parsed workbooks for reuse and export
- Exporter: serializes parsed data into Excel format for downstream consumers
- Schemas: define the shape of parsed workbook data and validation rules

**Section sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

## Architecture Overview
The workbook ingestion pipeline accepts uploaded Excel bytes, parses them into rows, normalizes column names, coerces types, validates required fields, caches the result, and optionally exports to Excel.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_workbooks.py"
participant Parser as "workbook_parser.py"
participant Mapper as "column_mapping.py"
participant Coercer as "type_coercion.py"
participant Cache as "workbook_cache.py"
participant Exporter as "xlsx_exporter.py"
Client->>API : "POST upload workbook"
API->>Parser : "parse_workbook(bytes)"
Parser->>Mapper : "normalize_and_validate_columns(rows)"
Mapper-->>Parser : "mapped_rows or errors"
Parser->>Coercer : "coerce_types(mapped_rows)"
Coercer-->>Parser : "typed_rows"
Parser->>Cache : "store(worksheet_name, typed_rows)"
Parser-->>API : "parsed_workbook_id"
API-->>Client : "201 Created {id}"
Client->>API : "GET exported workbook"
API->>Exporter : "build_xlsx(parsed_workbook_id)"
Exporter-->>API : "Excel bytes"
API-->>Client : "200 OK Excel file"
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Detailed Component Analysis

### Workbook Parser
Responsibilities:
- Accept raw Excel bytes and parse into rows
- Apply column mapping and validation
- Coerce types according to schema expectations
- Store parsed data in cache for later export
- Produce structured workbook records consumable by downstream systems

Key behaviors:
- Reads the first worksheet by default
- Skips empty rows
- Validates required columns and raises explicit errors for missing ones
- Applies type coercion per column
- Returns a workbook identifier for caching and export

```mermaid
flowchart TD
Start(["parse_workbook(bytes)"]) --> ReadWS["Read first worksheet"]
ReadWS --> Rows["Iterate rows"]
Rows --> EmptyRow{"Empty row?"}
EmptyRow --> |Yes| Skip["Skip row"]
EmptyRow --> |No| Normalize["Normalize and validate columns"]
Normalize --> RequiredCols{"Has required columns?"}
RequiredCols --> |No| Error["Raise validation error"]
RequiredCols --> |Yes| Coerce["Coerce types per schema"]
Coerce --> Store["Store in workbook_cache"]
Store --> ReturnID["Return workbook id"]
Skip --> Rows
Error --> End(["Exit"])
ReturnID --> End
```

**Diagram sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)

### Column Mapping
Responsibilities:
- Map raw column names to canonical keys
- Enforce presence of required columns
- Report mismatches and suggest corrections

Behavior highlights:
- Case-insensitive normalization
- Fuzzy matching support for common typos
- Strict validation for mandatory fields
- Produces a validated header set for downstream processing

```mermaid
flowchart TD
A["Raw headers"] --> B["Normalize case"]
B --> C{"Known canonical?"}
C --> |Yes| D["Map to canonical key"]
C --> |No| E{"Fuzzy match acceptable?"}
E --> |Yes| F["Map via fuzzy match"]
E --> |No| G["Flag invalid header"]
D --> H["Assemble mapped headers"]
F --> H
G --> H
H --> I["Validate required columns present"]
I --> J{"Missing required?"}
J --> |Yes| K["Report missing columns"]
J --> |No| L["Proceed"]
```

**Diagram sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)

**Section sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)

### Type Coercion
Responsibilities:
- Convert string values to appropriate types (int, float, bool, datetime)
- Provide safe defaults for invalid or empty values
- Maintain data integrity and schema compliance

Highlights:
- Numeric fields coerce to int/float with NaN-to-empty handling
- Boolean fields accept common variants and normalize
- Date fields parse with robust fallbacks
- Unknown types remain as strings with warnings

```mermaid
flowchart TD
Start(["Row with string values"]) --> ForEach["For each column"]
ForEach --> Detect["Detect target type from schema"]
Detect --> Coerce["Apply coercion function"]
Coerce --> Valid{"Coercion valid?"}
Valid --> |Yes| Store["Store typed value"]
Valid --> |No| Fallback["Apply fallback/default"]
Store --> Next["Next column"]
Fallback --> Next
Next --> Done(["Typed row"])
```

**Diagram sources**
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)

**Section sources**
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)

### Workbook Cache
Responsibilities:
- Persist parsed workbook data under a generated id
- Retrieve cached workbooks for export
- Manage lifecycle and cleanup policies

Behavior:
- Stores worksheet name and typed rows
- Exposes lookup by workbook id
- Integrates with exporter for Excel generation

**Section sources**
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

### Exporter
Responsibilities:
- Build an Excel workbook from cached parsed data
- Serialize headers and rows into sheets
- Support download of standardized output

Integration:
- Consumes cached workbook id
- Outputs Excel bytes for client download

**Section sources**
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

### API Routes
Responsibilities:
- Define endpoints for uploading workbooks and retrieving exports
- Delegate parsing and export to services
- Return structured responses and status codes

Endpoints:
- Upload: POST upload workbook
- Download: GET exported workbook

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

### Schemas
Responsibilities:
- Define the expected structure of parsed workbook data
- Provide validation rules for required fields and types
- Serve as contract between parser and downstream consumers

Highlights:
- Strongly-typed models for workbook entries
- Constraints on enumerations and optional fields
- Used by exporter to maintain consistent output

**Section sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

## Dependency Analysis
The system exhibits clear separation of concerns:
- API depends on services
- Services depend on core modules and schemas
- Core modules are stateless and reusable
- Cache and exporter are service-level collaborators

```mermaid
graph LR
API["routes_workbooks.py"] --> Parser["workbook_parser.py"]
Parser --> Mapper["column_mapping.py"]
Parser --> Coercer["type_coercion.py"]
Parser --> Cache["workbook_cache.py"]
Parser --> Exporter["xlsx_exporter.py"]
Exporter --> Schemas["workbook.py"]
Cache --> Exporter
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

## Performance Considerations
- Streaming reads: Prefer streaming or chunked processing to avoid loading entire workbooks into memory at once
- Lazy evaluation: Defer expensive operations until necessary (e.g., type coercion only after column mapping)
- Memory pools: Reuse buffers and minimize intermediate copies
- Parallelization: Process multiple worksheets concurrently if supported by the underlying library
- Caching: Use the workbook cache to avoid re-parsing identical inputs
- Export batching: For large datasets, batch rows during export to reduce peak memory usage
- Garbage collection: Explicitly drop large temporary structures after use

## Troubleshooting Guide
Common issues and resolutions:
- Missing required columns: Ensure the workbook contains all required headers; the mapper will report missing fields
- Unrecognized headers: Verify spelling and capitalization; the mapper supports normalized and fuzzy matching
- Type coercion failures: Confirm data types align with schema expectations; numeric and date fields require specific formats
- Empty or blank rows: The parser skips empty rows; confirm data starts after any header rows
- Large workbook slowness: Enable caching and consider chunked processing; monitor memory usage during export

Validation and quality checks:
- Required columns presence verified before processing
- Type coercion applied uniformly; invalid values fall back to defaults
- Exporter ensures consistent headers and row ordering

Diagnostic utilities:
- Use inspection tools to preview workbook structure and headers before parsing
- Review test suites for expected behaviors and edge cases

**Section sources**
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)
- [inspect_workbook.py](file://asinRanking/tools/inspect_workbook.py)

## Conclusion
The workbook parsing system provides a robust pipeline from raw Excel bytes to structured product data. Its modular design separates concerns across API, parsing, mapping, coercion, caching, and export layers. Built-in validation and error reporting help maintain data quality, while caching and export capabilities enable efficient downstream processing. Following the performance and troubleshooting recommendations will ensure reliable operation at scale.