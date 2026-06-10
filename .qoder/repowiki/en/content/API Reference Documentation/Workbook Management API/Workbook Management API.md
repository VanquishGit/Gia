# Workbook Management API

<cite>
**Referenced Files in This Document**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [API Endpoints](#api-endpoints)
7. [Multipart Form-Data Handling](#multipart-form-data-handling)
8. [Response Schemas](#response-schemas)
9. [Error Handling Patterns](#error-handling-patterns)
10. [Practical Examples](#practical-examples)
11. [Cache Management](#cache-management)
12. [Troubleshooting Guide](#troubleshooting-guide)
13. [Conclusion](#conclusion)

## Introduction
This document provides comprehensive API documentation for workbook management endpoints in the PCM Engine system. It focuses on two primary endpoints: POST /workbooks/inspect for lightweight inspection and POST /workbooks/parse for full parsing and caching. The documentation covers request/response formats, multipart/form-data handling, workbook inspection response schema with sheet metadata, workbook parse response with workbook_id generation, error handling patterns, and practical examples for file upload workflows and cache management.

## Project Structure
The workbook management functionality is implemented within the pcmEngine module, organized into distinct layers:

```mermaid
graph TB
subgraph "PCM Engine API Layer"
RW[routes_workbooks.py]
end
subgraph "Services Layer"
WP[workbook_parser.py]
WC[workbook_cache.py]
end
subgraph "Schemas Layer"
WS[workbook.py]
end
subgraph "Tests"
TST[test_api_workbooks.py]
end
RW --> WP
RW --> WC
WP --> WS
WC --> WS
TST --> RW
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

## Core Components
The workbook management system consists of three primary components working together:

### API Routes Handler
The routes_workbooks.py module serves as the entry point for workbook-related HTTP endpoints, handling request routing and response formatting.

### Workbook Parser Service
The workbook_parser.py module provides core workbook processing capabilities, including inspection and parsing operations with support for various Excel formats.

### Workbook Cache Service
The workbook_cache.py module manages workbook data persistence, retrieval, and lifecycle management with efficient caching mechanisms.

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

## Architecture Overview
The workbook management architecture follows a layered approach with clear separation of concerns:

```mermaid
sequenceDiagram
participant Client as "Client Application"
participant API as "Routes Workbooks"
participant Parser as "Workbook Parser"
participant Cache as "Workbook Cache"
participant Storage as "Storage Backend"
Client->>API : POST /workbooks/inspect
API->>Parser : inspect_workbook(file_data)
Parser->>Parser : Parse workbook structure
Parser->>API : Inspection metadata
API->>Client : 200 OK with sheet metadata
Client->>API : POST /workbooks/parse
API->>Parser : parse_and_cache(file_data)
Parser->>Parser : Full workbook processing
Parser->>Cache : store_workbook(workbook_id, data)
Cache->>Storage : persist workbook data
Cache->>API : workbook_id
API->>Client : 201 Created with workbook_id
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

## Detailed Component Analysis

### Routes Workbooks Module
The routes_workbooks.py module implements the HTTP endpoint handlers for workbook operations. It provides two primary endpoints:

#### Endpoint Registration
The module registers routes with appropriate HTTP methods and URL patterns, implementing proper request validation and response formatting.

#### Request Processing Pipeline
Each endpoint follows a standardized processing pipeline:
1. File upload validation
2. Content type verification
3. Workbook processing
4. Response formatting
5. Error handling

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

### Workbook Parser Service
The workbook_parser.py module contains the core workbook processing logic:

#### Inspection Functionality
The inspection process extracts workbook metadata without full parsing:
- Sheet enumeration and metadata collection
- Column header identification
- Basic workbook structure validation
- Format detection and compatibility checking

#### Parsing Functionality
Full workbook parsing includes:
- Complete data extraction
- Type coercion and validation
- Data transformation
- Quality assurance checks

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)

### Workbook Cache Service
The workbook_cache.py module manages workbook data lifecycle:

#### Cache Operations
- Workbook storage with unique identifiers
- Retrieval by workbook_id
- Expiration and cleanup management
- Concurrent access handling

#### Data Persistence
- File format conversion
- Metadata preservation
- Index creation for fast lookup
- Compression for storage efficiency

**Section sources**
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

## API Endpoints

### POST /workbooks/inspect
The inspection endpoint provides lightweight workbook analysis without full data processing.

#### Request Format
- Method: POST
- Path: /workbooks/inspect
- Content-Type: multipart/form-data
- Required Fields:
  - file: Excel workbook file (XLSX/XLSM/XLSB)
  - filename: Original filename (optional but recommended)

#### Response Format
Successful responses return HTTP 200 with workbook inspection metadata.

#### Processing Workflow
```mermaid
flowchart TD
Start([Request Received]) --> ValidateFile["Validate File Upload"]
ValidateFile --> ExtractMetadata["Extract Workbook Metadata"]
ExtractMetadata --> AnalyzeSheets["Analyze Sheet Structure"]
AnalyzeSheets --> ValidateHeaders["Validate Column Headers"]
ValidateHeaders --> BuildResponse["Build Inspection Response"]
BuildResponse --> Success([Return 200 OK])
ValidateFile --> |Invalid| ErrorResponse["Return Error Response"]
ErrorResponse --> End([End])
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)

### POST /workbooks/parse
The parse endpoint performs full workbook processing and creates a cached version.

#### Request Format
- Method: POST
- Path: /workbooks/parse
- Content-Type: multipart/form-data
- Required Fields:
  - file: Excel workbook file (XLSX/XLSM/XLSB)
  - filename: Original filename (optional)

#### Response Format
Successful responses return HTTP 201 with workbook_id in the response body.

#### Processing Workflow
```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Workbooks API"
participant Parser as "Workbook Parser"
participant Cache as "Workbook Cache"
participant Storage as "Storage"
Client->>API : POST /workbooks/parse
API->>Parser : parse_and_cache(file_data)
Parser->>Parser : Process workbook data
Parser->>Cache : store_workbook(data)
Cache->>Storage : Persist workbook
Storage->>Cache : Confirm storage
Cache->>API : workbook_id
API->>Client : 201 Created { workbook_id }
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

## Multipart Form-Data Handling
The API implements robust multipart/form-data handling for file uploads:

### Field Specifications
- **file** (required): Contains the workbook file content
- **filename** (recommended): Original filename for reference
- **Content-Disposition**: Proper form field specification
- **Content-Type**: Automatic detection of file type

### Validation Process
1. File presence verification
2. MIME type validation
3. File size limits enforcement
4. Format compatibility checking
5. Security scanning for malicious content

### Error Scenarios
- Missing file field
- Unsupported file format
- File size exceeding limits
- Corrupted workbook data

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

## Response Schemas

### Workbook Inspection Response Schema
The inspection endpoint returns comprehensive workbook metadata:

```mermaid
classDiagram
class WorkbookInspectionResponse {
+string workbook_id
+string filename
+string original_filename
+string detected_format
+int total_sheets
+array sheet_metadata
+datetime processed_at
+object validation_result
}
class SheetMetadata {
+string name
+int row_count
+int column_count
+array column_headers
+boolean has_merged_regions
+array data_types
}
class ValidationResult {
+boolean is_valid
+array warnings
+array errors
+string confidence_score
}
WorkbookInspectionResponse --> SheetMetadata : "contains multiple"
WorkbookInspectionResponse --> ValidationResult : "includes"
```

**Diagram sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

### Workbook Parse Response Schema
The parse endpoint generates a workbook_id for subsequent operations:

```mermaid
classDiagram
class WorkbookParseResponse {
+string workbook_id
+string status
+datetime created_at
+object processing_info
}
class ProcessingInfo {
+string original_filename
+string detected_format
+int total_sheets
+int total_rows
+int total_columns
+array processed_sheets
+datetime completion_time
}
WorkbookParseResponse --> ProcessingInfo : "includes"
```

**Diagram sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

**Section sources**
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

## Error Handling Patterns
The API implements comprehensive error handling across all endpoints:

### Common Error Responses
- **400 Bad Request**: Invalid request format, missing fields, unsupported format
- **413 Payload Too Large**: File exceeds size limits
- **415 Unsupported Media Type**: Invalid file type
- **500 Internal Server Error**: Unexpected server errors
- **504 Gateway Timeout**: Processing timeout errors

### Error Response Structure
```mermaid
classDiagram
class ErrorResponse {
+string error_code
+string message
+string request_id
+datetime timestamp
+object details
}
class ValidationErrorDetails {
+string field_name
+string error_message
+string suggested_action
}
ErrorResponse --> ValidationErrorDetails : "may include"
```

### Processing Error Categories
1. **Validation Errors**: Input validation failures
2. **Processing Errors**: Workbook parsing failures
3. **System Errors**: Infrastructure or resource issues
4. **Timeout Errors**: Long-running operation failures

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

## Practical Examples

### File Upload Workflow Example
Complete workflow for uploading and processing a workbook:

```mermaid
sequenceDiagram
participant Client as "Client Application"
participant API as "Workbooks API"
participant Parser as "Parser Service"
participant Cache as "Cache Service"
Client->>API : POST /workbooks/inspect
API->>Parser : inspect_workbook(file)
Parser->>API : {sheet_metadata, validation}
API->>Client : 200 OK with inspection data
Client->>API : POST /workbooks/parse
API->>Parser : parse_and_cache(file)
Parser->>Cache : store_workbook(parsed_data)
Cache->>API : workbook_id
API->>Client : 201 Created { workbook_id }
Client->>API : GET /workbooks/{workbook_id}/metadata
API->>Cache : retrieve_workbook_metadata(workbook_id)
Cache->>API : metadata
API->>Client : 200 OK with workbook metadata
```

### Cache Management Example
Demonstrates workbook caching and retrieval:

```mermaid
flowchart TD
Upload[Upload Workbook] --> Inspect[Inspect Workbook]
Inspect --> Parse[Parse & Cache]
Parse --> Store[Store in Cache]
Store --> Access[Access Cached Data]
Access --> Update[Update Cache]
Update --> Store
Store --> Cleanup[Periodic Cleanup]
Cleanup --> Store
```

**Diagram sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

## Cache Management
The workbook cache service provides efficient data persistence and retrieval:

### Cache Lifecycle
1. **Creation**: New workbook processing creates cache entry
2. **Storage**: Parsed data stored with workbook_id
3. **Retrieval**: Cached data accessed by workbook_id
4. **Expiration**: Automatic cleanup of stale entries
5. **Cleanup**: Periodic maintenance of cache storage

### Cache Configuration
- **TTL Settings**: Configurable expiration periods
- **Storage Limits**: Maximum cache size constraints
- **Memory Management**: Efficient memory allocation
- **Concurrent Access**: Thread-safe operations

### Cache Operations
- **Get**: Retrieve workbook by workbook_id
- **Set**: Store workbook with metadata
- **Delete**: Remove expired or unused workbooks
- **Clear**: Bulk cache clearing operations

**Section sources**
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

## Troubleshooting Guide

### Common Issues and Solutions
- **File Upload Failures**: Verify multipart/form-data format and file size limits
- **Parsing Errors**: Check workbook format compatibility and data integrity
- **Cache Issues**: Monitor cache storage and TTL configurations
- **Performance Problems**: Optimize concurrent access and memory usage

### Debug Information
- **Request IDs**: Unique identifiers for tracing requests
- **Timestamps**: Request and response timing information
- **Error Codes**: Standardized error classification
- **Validation Messages**: Specific validation failure details

### Monitoring and Logging
- **Request Logging**: Complete request/response logging
- **Performance Metrics**: Response times and throughput measurements
- **Error Tracking**: Error frequency and resolution tracking
- **Cache Metrics**: Cache hit rates and storage utilization

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)

## Conclusion
The workbook management API provides a robust foundation for Excel workbook processing with comprehensive inspection and parsing capabilities. The system supports efficient file upload workflows through multipart/form-data handling, provides detailed inspection responses with sheet metadata, and implements full workbook parsing with automatic caching. The architecture ensures scalability, reliability, and maintainability while supporting various Excel formats and providing comprehensive error handling and monitoring capabilities.