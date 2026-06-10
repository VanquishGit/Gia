# Portfolio Export Endpoint

<cite>
**Referenced Files in This Document**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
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
This document provides comprehensive API documentation for the POST /portfolios/export endpoint. It explains the ExportRequest schema, XLSX export functionality, file generation process, and response format. It also includes practical examples, filename handling guidelines, and integration patterns for automated report generation and download functionality.

## Project Structure
The export endpoint is implemented within the pcmEngine service. Key components involved in the export workflow include:
- API route handler for portfolios
- XLSX exporter service
- Request schemas for export requests
- Portfolio-related schemas
- Automated tests validating export behavior

```mermaid
graph TB
Client["Client Application"] --> API["POST /portfolios/export<br/>routes_portfolios.py"]
API --> Exporter["XLSX Exporter<br/>xlsx_exporter.py"]
Exporter --> Workbook["Workbook Data<br/>portfolio.py"]
Exporter --> Schema["Export Request Schema<br/>requests.py"]
API --> Tests["Export Tests<br/>test_api_export.py"]
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)

## Core Components
- ExportRequest schema: Defines the payload for export requests, including filename and workbook_id requirements.
- XLSX Exporter service: Implements the file generation logic for XLSX workbooks.
- Portfolio route handler: Exposes the POST /portfolios/export endpoint and orchestrates the export process.
- Portfolio schemas: Provide data structures for portfolio-related operations and workbook metadata.

Key responsibilities:
- Validate incoming export requests
- Retrieve workbook data and portfolio results
- Generate XLSX content
- Stream binary response to clients

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

## Architecture Overview
The export workflow follows a layered architecture:
- API layer handles HTTP requests and responses
- Service layer performs XLSX generation
- Schema layer validates request payloads
- Test layer ensures correctness and reliability

```mermaid
sequenceDiagram
participant C as "Client"
participant R as "Routes Portfolios"
participant S as "XLSX Exporter"
participant P as "Portfolio Schemas"
C->>R : "POST /portfolios/export {filename, workbook_id}"
R->>R : "Validate ExportRequest"
R->>S : "Generate XLSX workbook"
S->>P : "Retrieve portfolio/workbook data"
S-->>R : "Binary XLSX content"
R-->>C : "HTTP 200 with binary body"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

## Detailed Component Analysis

### ExportRequest Schema
The ExportRequest defines the structure for export requests:
- filename: Required string specifying the desired output filename. The server may append or modify extensions as needed during processing.
- workbook_id: Required identifier for the workbook to be exported.

Validation rules:
- Both filename and workbook_id must be present and non-empty.
- workbook_id must correspond to an existing workbook in the system.

Filename handling:
- The server preserves the requested filename but may normalize or adjust it for compatibility.
- Prefer using .xlsx extension to ensure compatibility with client expectations.

Integration pattern:
- Clients should construct the request payload with explicit filename and workbook_id.
- For automated workflows, include workbook_id from prior workbook creation or retrieval operations.

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### XLSX Export Functionality
The XLSX exporter service generates workbook content from portfolio data:
- Reads portfolio results and workbook metadata
- Writes data into spreadsheet worksheets
- Streams binary XLSX content as the HTTP response

Processing logic highlights:
- Data aggregation from portfolio results
- Worksheet creation and formatting
- Binary serialization for HTTP streaming

Response format:
- Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
- Body: Binary XLSX content
- Status: 200 OK on success

Error handling:
- Returns appropriate HTTP status codes for invalid requests or missing resources
- Ensures graceful failure when workbook_id is invalid or data is unavailable

**Section sources**
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

### API Route Handler
The route handler for POST /portfolios/export:
- Accepts JSON payloads conforming to ExportRequest
- Validates inputs and resolves workbook data
- Invokes the XLSX exporter service
- Streams the generated XLSX as a binary response

Workflow steps:
1. Parse and validate ExportRequest
2. Load workbook and portfolio data
3. Generate XLSX content via exporter service
4. Set appropriate headers and stream binary response

Automated report generation:
- Integrate workbook_id retrieval from workbook creation APIs
- Schedule export jobs after portfolio computation completes
- Store filenames in external systems for audit and retrieval

Download functionality:
- Clients can trigger exports programmatically
- Responses are immediately downloadable as XLSX files

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

### Example Workflows

#### Workflow 1: Basic Export
- Step 1: Obtain workbook_id from workbook creation or listing API
- Step 2: Send POST /portfolios/export with filename and workbook_id
- Step 3: Receive binary XLSX response and save to disk or process in memory

#### Workflow 2: Automated Report Generation
- Step 1: Compute portfolio results
- Step 2: Trigger export with a standardized filename pattern (e.g., report-{timestamp}.xlsx)
- Step 3: Store export metadata and notify stakeholders
- Step 4: Provide download links or push files to shared storage

#### Workflow 3: Batch Export
- Step 1: Iterate over multiple workbook_ids
- Step 2: Queue export requests with distinct filenames
- Step 3: Collect responses and consolidate reports if needed

[No sources needed since this section describes conceptual workflows]

### API Definition

Endpoint: POST /portfolios/export  
Content-Type: application/json  
Response: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet (binary)

Request payload (ExportRequest):
- filename: string (required)
- workbook_id: string (required)

Success response:
- Status: 200 OK
- Body: Binary XLSX content
- Headers: Content-Disposition: attachment; filename={filename}

Error responses:
- 400 Bad Request: Validation errors (missing or invalid fields)
- 404 Not Found: workbook_id not found
- 500 Internal Server Error: Unexpected server errors during export

[No sources needed since this section summarizes API behavior without quoting specific code]

## Dependency Analysis
The export endpoint integrates several components with clear dependencies:
- routes_portfolios.py depends on ExportRequest schema and XLSX exporter service
- xlsx_exporter.py depends on portfolio schemas and workbook metadata
- tests validate end-to-end export behavior

```mermaid
graph TB
Routes["routes_portfolios.py"] --> Schema["requests.py"]
Routes --> Exporter["xlsx_exporter.py"]
Exporter --> Portfolio["portfolio.py"]
Tests["test_api_export.py"] --> Routes
Tests --> Exporter
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)

## Performance Considerations
- Streaming binary responses reduces memory overhead for large workbooks
- Validate workbook_id early to avoid unnecessary processing
- Consider caching frequently accessed workbook metadata
- Monitor export duration and resource usage for optimization

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Invalid workbook_id: Ensure workbook exists and is accessible
- Missing filename: Provide a non-empty filename with .xlsx extension
- Large workbook timeouts: Split exports or increase timeout thresholds
- Client download issues: Verify Content-Disposition header and filename

Test coverage:
- Automated tests validate export behavior and error conditions

**Section sources**
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)

## Conclusion
The POST /portfolios/export endpoint provides a robust mechanism for generating XLSX workbooks from portfolio data. By adhering to the ExportRequest schema, implementing proper filename handling, and leveraging the XLSX exporter service, teams can integrate automated reporting and download capabilities seamlessly into their workflows.