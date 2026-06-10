# Portfolio Export Endpoint

<cite>
**Referenced Files in This Document**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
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
This document provides comprehensive technical documentation for the portfolio export endpoint functionality. It focuses on the `/portfolios/export` endpoint implementation, detailing the integration between portfolio building and XLSX export processes. The documentation covers the ExportRequest model, filename handling, response formatting, the export_portfolios_to_xlsx_bytes function, template processing, data transformation, file generation, file download handling, content disposition headers, browser compatibility considerations, error handling for export failures, and validation requirements.

## Project Structure
The portfolio export functionality spans three primary areas:
- API layer: Defines the `/portfolios/export` endpoint and request/response handling
- Services layer: Implements the XLSX export engine and data transformation pipeline
- Schemas layer: Provides typed models for export requests and portfolio configurations

```mermaid
graph TB
subgraph "API Layer"
Routes["routes_portfolios.py<br/>Portfolios API routes"]
end
subgraph "Services Layer"
Exporter["xlsx_exporter.py<br/>XLSX Export Engine"]
end
subgraph "Schemas Layer"
Requests["requests.py<br/>ExportRequest model"]
PortfolioSchema["portfolio.py<br/>Portfolio configuration models"]
end
Routes --> Exporter
Routes --> Requests
Requests --> PortfolioSchema
Exporter --> PortfolioSchema
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

## Core Components
The portfolio export system consists of several interconnected components that work together to transform portfolio data into downloadable XLSX files.

### ExportRequest Model
The ExportRequest model defines the structure for export operations, including:
- Portfolio selection criteria and filters
- Filename specification with automatic sanitization
- Export format configuration
- Optional metadata for audit trails

### XLSX Export Engine
The XLSX export engine handles the complete transformation pipeline from portfolio data to Excel format, including:
- Template-based workbook processing
- Dynamic data insertion and formatting
- Multi-sheet organization for complex portfolios
- Error handling and validation

### Portfolio Building Integration
The export process integrates seamlessly with the portfolio building system, allowing users to export either:
- Pre-built portfolios with saved configurations
- Real-time portfolio queries with dynamic filters
- Batch exports of multiple portfolio configurations

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

## Architecture Overview
The portfolio export architecture follows a layered approach with clear separation of concerns between API handling, business logic, and data transformation.

```mermaid
sequenceDiagram
participant Client as "Client Application"
participant API as "Portfolios API"
participant Exporter as "XLSX Exporter"
participant Storage as "Portfolio Storage"
participant Response as "HTTP Response"
Client->>API : POST /portfolios/export
API->>API : Validate ExportRequest
API->>Storage : Load portfolio configuration
Storage-->>API : Portfolio data & metadata
API->>Exporter : export_portfolios_to_xlsx_bytes(data, filename)
Exporter->>Exporter : Process templates & transform data
Exporter->>Exporter : Generate XLSX bytes
Exporter-->>API : XLSX binary data
API->>Response : Set Content-Disposition header
Response-->>Client : Downloadable XLSX file
Note over API,Exporter : Complete export pipeline from request to download
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

The architecture ensures loose coupling between components while maintaining clear data flow and error propagation mechanisms.

## Detailed Component Analysis

### ExportRequest Model Implementation
The ExportRequest model serves as the foundation for all export operations, providing structured input validation and configuration management.

```mermaid
classDiagram
class ExportRequest {
+List[str] portfolio_ids
+str filename
+Dict metadata
+validate_request() bool
+sanitize_filename() str
+get_export_options() Dict
}
class PortfolioConfig {
+str id
+str name
+List[Filter] filters
+Dict settings
}
class ExportMetadata {
+str exported_by
+datetime timestamp
+List[str] included_portfolios
+Dict audit_data
}
ExportRequest --> PortfolioConfig : "references"
ExportRequest --> ExportMetadata : "includes"
```

**Diagram sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

Key features of the ExportRequest model:
- Portfolio ID validation and existence checking
- Filename sanitization to prevent security issues
- Metadata enrichment for audit purposes
- Optional export configuration parameters

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

### XLSX Export Engine Functionality
The export_portfolios_to_xlsx_bytes function orchestrates the complete export process, transforming portfolio data into standardized Excel format.

```mermaid
flowchart TD
Start([Function Entry]) --> ValidateRequest["Validate ExportRequest"]
ValidateRequest --> RequestValid{"Request Valid?"}
RequestValid --> |No| ReturnError["Return Validation Error"]
RequestValid --> |Yes| LoadPortfolios["Load Portfolio Data"]
LoadPortfolios --> TransformData["Transform Data Structure"]
TransformData --> ProcessTemplates["Process XLSX Templates"]
ProcessTemplates --> ApplyFormatting["Apply Cell Formatting"]
ApplyFormatting --> GenerateBytes["Generate XLSX Bytes"]
GenerateBytes --> ReturnSuccess["Return Binary Response"]
ReturnError --> End([Function Exit])
ReturnSuccess --> End
```

**Diagram sources**
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

The export engine performs several critical transformations:
- Normalizes diverse portfolio data into unified structures
- Applies consistent formatting across all exported sheets
- Handles complex nested data relationships
- Maintains referential integrity during transformation

**Section sources**
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

### API Endpoint Implementation
The `/portfolios/export` endpoint serves as the primary interface for initiating export operations, handling request validation, coordinating with the export engine, and managing response delivery.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Route as "Export Route Handler"
participant Validator as "Request Validator"
participant Exporter as "Export Engine"
participant Response as "HTTP Response"
Client->>Route : HTTP POST /portfolios/export
Route->>Validator : Validate ExportRequest
Validator-->>Route : Validation Result
alt Valid Request
Route->>Exporter : export_portfolios_to_xlsx_bytes()
Exporter-->>Route : XLSX Bytes + Metadata
Route->>Response : Set Headers & Status
Response-->>Client : File Download
else Invalid Request
Route->>Response : Set Error Status
Response-->>Client : Error Details
end
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

### Practical Export Scenarios

#### Scenario 1: Single Portfolio Export
Basic export of a single pre-built portfolio with default filename generation.

#### Scenario 2: Multi-Portfolio Batch Export  
Export multiple portfolios with custom filename specification and consolidated formatting.

#### Scenario 3: Dynamic Query Export
Export results of real-time portfolio queries with complex filter combinations.

#### Scenario 4: Custom Filename Export
Export with user-specified filename including special characters and spaces.

Each scenario demonstrates different aspects of the export pipeline while maintaining consistent error handling and response formatting.

**Section sources**
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)

## Dependency Analysis
The export functionality exhibits well-defined dependencies that support maintainability and extensibility.

```mermaid
graph TB
subgraph "External Dependencies"
OpenPyXL["openpyxl<br/>Excel Processing"]
Pandas["pandas<br/>Data Manipulation"]
Pydantic["pydantic<br/>Model Validation"]
end
subgraph "Internal Dependencies"
Routes["routes_portfolios.py"]
Exporter["xlsx_exporter.py"]
Requests["requests.py"]
PortfolioSchema["portfolio.py"]
end
Routes --> Exporter
Routes --> Requests
Exporter --> PortfolioSchema
Exporter --> OpenPyXL
Exporter --> Pandas
Requests --> Pydantic
Routes -.-> ExternalDeps["External Dependencies"]
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

## Performance Considerations
The export system incorporates several performance optimizations to handle large datasets efficiently:

- Streaming XLSX generation to minimize memory usage
- Parallel processing for multi-portfolio exports
- Intelligent caching of frequently accessed portfolio data
- Lazy evaluation of complex calculations during export
- Optimized template rendering for repeated data structures

## Troubleshooting Guide
Common export issues and their resolution strategies:

### Validation Errors
- **Symptom**: Export requests rejected with validation errors
- **Cause**: Invalid portfolio IDs or malformed request structure
- **Resolution**: Verify portfolio existence and request format compliance

### Template Processing Failures
- **Symptom**: XLSX generation fails during template processing
- **Cause**: Missing or corrupted template files
- **Resolution**: Validate template integrity and regenerate if necessary

### Memory Issues
- **Symptom**: Out-of-memory errors during large exports
- **Cause**: Insufficient system resources for dataset size
- **Resolution**: Implement chunked processing or increase system resources

### Browser Compatibility
- **Symptom**: Download issues in specific browsers
- **Cause**: Content-disposition header variations
- **Resolution**: Test across supported browsers and adjust headers as needed

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Conclusion
The portfolio export endpoint provides a robust, scalable solution for transforming portfolio data into downloadable XLSX files. The implementation demonstrates strong architectural principles with clear separation of concerns, comprehensive error handling, and flexible configuration options. The system supports various export scenarios while maintaining performance and reliability standards essential for production environments.