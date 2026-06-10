# Workbook Management API

<cite>
**Referenced Files in This Document**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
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
This document describes the workbook management API responsible for uploading, inspecting, parsing, and caching Excel workbooks. It explains the validation pipeline, schema extraction, data transformation, caching strategy, and integration with the portfolio construction system. Practical workflows and error handling patterns are included to support both basic operations and advanced parsing scenarios.

## Project Structure
The workbook management system spans three primary areas:
- API layer: FastAPI endpoints for workbook inspection and parsing
- Services layer: Workbook parser and cache implementations
- Schemas layer: Data models for inspection and parsed workbook responses

```mermaid
graph TB
subgraph "API Layer"
RW["routes_workbooks.py"]
end
subgraph "Services Layer"
WP["workbook_parser.py"]
WC["workbook_cache.py"]
end
subgraph "Schemas Layer"
WBS["workbook.py"]
end
subgraph "Tests"
T1["test_api_workbooks.py"]
T2["test_phase3_workbook_parser_smoke.py"]
end
RW --> WP
RW --> WC
RW --> WBS
T1 --> RW
T2 --> WP
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

## Core Components
- API endpoints for workbook inspection and parsing
- Workbook parser with sheet detection and validation
- Workbook cache for storing parsed workbooks
- Data schemas for inspection and parsed workbook responses

Key responsibilities:
- Validate uploaded XLSX files and extract metadata
- Detect ranked products and brand analysis sheets
- Parse workbook data into a normalized structure
- Cache parsed workbooks for downstream portfolio operations
- Return structured responses with counts, numeric columns, and option fields

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

## Architecture Overview
The workbook management API follows a layered architecture:
- Clients upload XLSX files via multipart form data
- Inspection endpoint quickly validates structure and extracts sheet metadata
- Parsing endpoint performs full data extraction, validation, and normalization
- Parsed workbook is cached for reuse
- Downstream systems reference cached workbooks by ID

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI Routes"
participant Parser as "Workbook Parser"
participant Cache as "Workbook Cache"
Client->>API : "POST /api/v1/workbooks/inspect" (multipart XLSX)
API->>Parser : "build_workbook_inspection()"
Parser-->>API : "WorkbookInspection"
API-->>Client : "200 OK with sheets and warnings"
Client->>API : "POST /api/v1/workbooks/parse" (multipart XLSX)
API->>Parser : "parse_workbook_from_xlsx_bytes()"
Parser-->>API : "ParsedWorkbook"
API->>Cache : "put(ParsedWorkbook)"
API-->>Client : "ParseWorkbookResponse with workbook_id"
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

## Detailed Component Analysis

### API Endpoints: Inspection and Parsing
The API exposes two primary endpoints:
- POST /api/v1/workbooks/inspect: Lightweight inspection returning sheet metadata and warnings
- POST /api/v1/workbooks/parse: Full parse, validation, and caching, returning workbook_id and summary statistics

Processing logic highlights:
- Reads uploaded file content into memory
- Uses read-only mode with openpyxl for safety and performance
- Detects ranked products and brand analysis sheets
- Extracts header rows and estimates row counts per sheet
- Converts cell values to strings for header representation
- On successful parse, stores the result in the workbook cache and returns a concise response

```mermaid
flowchart TD
Start(["Upload XLSX"]) --> InspectOrParse{"Choose Operation"}
InspectOrParse --> |Inspect| LoadRO["Load XLSX (read-only)"]
LoadRO --> DetectSheets["Detect Ranked/Brand Sheets"]
DetectSheets --> BuildInspection["Build WorkbookInspection"]
BuildInspection --> ReturnInspection["Return Inspection"]
InspectOrParse --> |Parse| LoadFull["Load XLSX (read-only)"]
LoadFull --> ParseData["Parse Workook Data"]
ParseData --> ValidateSchema{"Validate Required Columns"}
ValidateSchema --> |Fail| Raise422["Raise HTTP 422"]
ValidateSchema --> |Pass| CachePut["Cache ParsedWorkbook"]
CachePut --> ReturnParse["Return ParseWorkbookResponse"]
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

### Workbook Parser: Validation, Schema Extraction, and Transformation
The parser orchestrates:
- Sheet detection to identify ranked products and brand analysis sheets
- Header extraction and row count estimation
- Data validation against required columns
- Normalization into a structured workbook model

Key behaviors:
- Loads workbook in read-only mode for performance and safety
- Iterates over the first row to extract headers
- Estimates row counts using worksheet metadata
- Builds a workbook inspection object with detected sheets and warnings
- Performs full parsing to produce a normalized ParsedWorkbook

```mermaid
flowchart TD
A["Open XLSX Bytes"] --> B["Load Workbook (read-only)"]
B --> C["Iterate Sheets"]
C --> D["Extract Headers (Row 1)"]
D --> E["Estimate Row Counts"]
E --> F["Detect Ranked/Brand Sheets"]
F --> G{"Required Columns Present?"}
G --> |No| H["Raise Validation Error"]
G --> |Yes| I["Normalize Data Rows"]
I --> J["Build ParsedWorkbook"]
J --> K["Return ParsedWorkbook"]
```

**Diagram sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)

### Workbook Cache: Storage, Retrieval, and Memory Management
The cache stores parsed workbooks keyed by workbook_id for efficient reuse. It supports:
- put(): Store a ParsedWorkbook instance
- get(): Retrieve a ParsedWorkbook by workbook_id
- Memory management through controlled retention policies

Integration points:
- After successful parsing, the API calls cache.put(parsed)
- Downstream components reference workbooks by workbook_id
- Cache keys align with workbook_id in the parsed structure

```mermaid
classDiagram
class WorkbookCache {
+put(parsed : ParsedWorkbook) void
+get(workbook_id : str) ParsedWorkbook
}
class ParsedWorkbook {
+workbook_id : str
+filename : str
+products : list
+brands : list
+numeric_columns : dict
+option_fields : dict
+warnings : list
}
WorkbookCache --> ParsedWorkbook : "stores"
```

**Diagram sources**
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

**Section sources**
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

### Data Models: Inspection and Parsed Workbook
The schemas define the structure of inspection and parsed workbook responses:
- WorkbookInspection: Includes filename, workbook version, detected sheets, ranked products sheet, brand analysis sheet, and warnings
- ParseWorkbookResponse: Includes workbook_id, filename, totals for products and categories, numeric columns, option fields, and warnings

These models ensure consistent serialization and validation across the API boundary.

**Section sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

### Frontend Integration: File Upload Panel
The frontend provides a user interface for workbook uploads and displays validation errors and loading states during parsing. It coordinates with the backend endpoints to present feedback to users.

**Section sources**
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)

## Dependency Analysis
The workbook management API depends on:
- FastAPI router for HTTP endpoints
- openpyxl for XLSX parsing in read-only mode
- Workbook parser service for validation and transformation
- Workbook cache service for storage and retrieval
- Schemas for typed request/response models

```mermaid
graph LR
API["routes_workbooks.py"] --> Parser["workbook_parser.py"]
API --> Cache["workbook_cache.py"]
API --> Schemas["workbook.py"]
Parser --> OpenPyXL["openpyxl"]
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

## Performance Considerations
- Read-only mode: Both inspection and parsing load workbooks in read-only mode to reduce overhead and avoid write locks
- Minimal header sampling: Inspection reads only the first row to estimate headers and row counts
- Lazy evaluation: Data transformations occur during parsing to avoid unnecessary computations
- Caching: Parsed workbooks are cached to eliminate repeated parsing for subsequent operations
- Memory limits: Enforce reasonable file size limits at the API boundary (e.g., 50 MB as indicated in blueprint)

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Invalid XLSX or unrecognized sheets: The API raises HTTP 422 with the underlying error message
- Missing required columns: Specific error messages indicate missing required columns; adjust workbook schema accordingly
- Parsing failures: Catch-all 422 responses surface exceptions; review logs for detailed causes

Validation and error handling patterns:
- Inspection endpoint returns warnings for potential issues without raising errors
- Parsing endpoint converts specific validation errors into HTTP 422 responses with descriptive details
- Tests demonstrate expected behavior for valid files and assert presence of workbook_id and numeric columns

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)

## Conclusion
The workbook management API provides a robust pipeline for validating, parsing, and caching Excel workbooks. Its layered design separates concerns between API orchestration, data parsing, and caching, enabling scalable integration with portfolio construction workflows. By leveraging read-only parsing, targeted inspection, and a caching strategy, the system achieves reliable performance and maintainable error handling.