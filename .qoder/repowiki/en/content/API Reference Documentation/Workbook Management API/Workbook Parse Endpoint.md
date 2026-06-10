# Workbook Parse Endpoint

<cite>
**Referenced Files in This Document**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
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
This document provides comprehensive API documentation for the POST /workbooks/parse endpoint. It covers the multipart/form-data request format, workbook parsing and caching workflow, response schema including workbook_id generation, and the relationship with subsequent portfolio operations. It also explains error handling for missing sheets and required columns, and integrates cache management concepts.

## Project Structure
The workbook parse endpoint is implemented within the pcmEngine backend service. Key components include:
- API route handler for workbooks
- Workbook parser service for Excel processing
- Workbook cache service for storing parsed workbooks
- Pydantic schemas for request and response validation

```mermaid
graph TB
Client["Client Application"] --> API["POST /workbooks/parse<br/>routes_workbooks.py"]
API --> Parser["Workbook Parser<br/>workbook_parser.py"]
Parser --> Cache["Workbook Cache<br/>workbook_cache.py"]
API --> Schema["Response Schema<br/>workbook.py"]
API --> ReqSchema["Request Schema<br/>requests.py"]
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

## Core Components
The POST /workbooks/parse endpoint accepts a multipart/form-data request containing an UploadFile parameter named "file". Upon successful processing, it returns a structured JSON response with workbook_id and summary statistics.

Key capabilities:
- Accepts Excel (.xlsx) files via multipart/form-data
- Parses workbook into internal representation
- Generates workbook_id for cache association
- Returns product and brand totals, numeric_columns, option_fields, and warnings
- Integrates with workbook cache for persistence

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

## Architecture Overview
The endpoint follows a layered architecture with clear separation of concerns:
- API Layer: Handles HTTP request/response and validation
- Service Layer: Implements workbook parsing and caching logic
- Schema Layer: Defines request/response data contracts

```mermaid
sequenceDiagram
participant C as "Client"
participant R as "routes_workbooks.py"
participant P as "workbook_parser.py"
participant K as "workbook_cache.py"
C->>R : "POST /workbooks/parse"<br/>multipart/form-data with "file"
R->>R : "Validate request and extract UploadFile"
R->>P : "parse_workbook(file)"
P->>P : "Load workbook and validate sheets/columns"
P-->>R : "Parsed workbook data"
R->>K : "store_workbook(workbook_id, data)"
K-->>R : "Cache stored"
R-->>C : "JSON response with workbook_id and stats"
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

## Detailed Component Analysis

### Request Definition
The endpoint expects a multipart/form-data payload with a single field:
- Field Name: "file"
- Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet (Excel XLSX)
- Description: Complete workbook to be parsed and cached

Validation occurs at the API boundary to ensure proper content-type and presence of the file field.

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### Response Schema
On successful processing, the endpoint returns a JSON object containing:
- workbook_id: Unique identifier generated for the parsed workbook
- products_total: Total count of product records processed
- brands_total: Total count of brand records processed
- numeric_columns: List of column names identified as numeric
- option_fields: List of column names identified as categorical options
- warnings: Array of warning messages for non-fatal issues encountered during parsing

The workbook_id serves as the primary key for cache retrieval and subsequent portfolio operations.

**Section sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

### Parsing Workflow
The workbook parsing process involves several stages:

```mermaid
flowchart TD
Start(["Upload Received"]) --> Validate["Validate File Type and Presence"]
Validate --> Load["Load Excel Workbook"]
Load --> Sheets["Inspect Available Sheets"]
Sheets --> Required{"Required Sheets Present?"}
Required --> |No| ErrorSheets["Return Sheet Validation Error"]
Required --> |Yes| Columns["Validate Required Columns per Sheet"]
Columns --> ColumnOK{"Required Columns Present?"}
ColumnOK --> |No| ErrorColumns["Return Column Validation Error"]
ColumnOK --> |Yes| Extract["Extract Data from Sheets"]
Extract --> Coerce["Coerce Data Types"]
Coerce --> Aggregate["Aggregate Statistics"]
Aggregate --> GenerateID["Generate workbook_id"]
GenerateID --> Store["Store in Cache"]
Store --> Success["Return Response"]
ErrorSheets --> End(["End"])
ErrorColumns --> End
Success --> End
```

**Diagram sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

### Cache Management Integration
The parsed workbook is persisted in the workbook cache using the generated workbook_id as the key. Subsequent portfolio operations can reference this workbook_id to retrieve preprocessed data, avoiding redundant parsing overhead.

Key cache behaviors:
- workbook_id acts as cache key
- Cache stores parsed workbook data structure
- Retrieval by workbook_id enables efficient portfolio operations
- Cache lifecycle managed by cache service

**Section sources**
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

### Error Handling
The endpoint implements robust error handling for common validation failures:

Sheet validation errors:
- Missing required sheets in workbook
- Unexpected sheet names or structure
- Returns descriptive error messages indicating which sheets are missing

Column validation errors:
- Missing required columns in target sheets
- Incorrect column names or data types
- Returns specific column names and expected types

Non-fatal warnings:
- Optional data quality issues
- Suggested corrections or improvements
- Does not prevent successful response

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

### Example Workflow
Complete example from upload to cache storage:

1. Client sends POST /workbooks/parse with multipart/form-data containing Excel file
2. API validates request and extracts UploadFile parameter
3. Parser loads workbook and verifies required sheets exist
4. Parser validates required columns in each sheet
5. Parser extracts data, coerces types, and aggregates statistics
6. API generates unique workbook_id
7. Parser stores workbook in cache under workbook_id key
8. API returns JSON response with workbook_id and summary metrics
9. Client stores workbook_id for later portfolio operations

**Section sources**
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)

## Dependency Analysis
The endpoint has clear dependencies between components:

```mermaid
graph LR
Routes["routes_workbooks.py"] --> Parser["workbook_parser.py"]
Routes --> Schema["workbook.py"]
Routes --> ReqSchema["requests.py"]
Parser --> Cache["workbook_cache.py"]
Parser --> Schema
Cache --> Parser
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

## Performance Considerations
- File size limits: Large Excel files may impact parsing time and memory usage
- Sheet validation: Early exit on missing sheets prevents unnecessary processing
- Data type coercion: Efficient handling of numeric and categorical columns
- Cache reuse: Subsequent portfolio operations benefit from cached workbook data
- Streaming: Consider chunked processing for very large workbooks

## Troubleshooting Guide
Common issues and resolutions:

Missing sheets error:
- Verify workbook contains all required sheets
- Check sheet names match expected format
- Ensure workbook was not modified after export

Missing columns error:
- Confirm required columns exist in target sheets
- Validate column names are spelled correctly
- Check for extra spaces or special characters

Large file performance:
- Split workbook into smaller chunks
- Remove unnecessary sheets or rows
- Use compressed workbook format

Cache-related issues:
- Verify cache service is running
- Check workbook_id validity
- Clear cache if corrupted data persists

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

## Conclusion
The POST /workbooks/parse endpoint provides a robust foundation for workbook ingestion and caching. Its clear separation of concerns, comprehensive error handling, and integration with the workbook cache enable efficient subsequent portfolio operations. The endpoint's design supports both validation and flexibility, accommodating various workbook structures while maintaining consistent output schemas.