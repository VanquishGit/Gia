# Portfolio Construction API

<cite>
**Referenced Files in This Document**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- [api.md](file://pcmEngine/docs/api.md)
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
This document provides comprehensive API documentation for the portfolio construction endpoints. It covers three primary endpoints:
- POST /portfolios/preview: UI preview functionality for portfolio configurations
- POST /portfolios/build: Portfolio construction pipeline
- POST /portfolios/export: XLSX export generation

The documentation includes request/response schemas, portfolio configuration options, construction parameters, filter systems, and export functionality. It also provides practical examples and integration patterns for building portfolios programmatically.

## Project Structure
The portfolio construction API is implemented in the Python backend service under pcmEngine. Key components include:
- API routes for portfolio operations
- Schemas for request/response validation
- Portfolio engine service orchestrating construction steps
- Export service for XLSX generation
- Tests validating endpoint behavior

```mermaid
graph TB
subgraph "API Layer"
Routes["routes_portfolios.py"]
end
subgraph "Schema Layer"
PortfolioSchema["portfolio.py"]
RequestSchema["requests.py"]
FilterSchema["filters.py"]
Enums["enums.py"]
end
subgraph "Service Layer"
Engine["portfolio_engine.py"]
Exporter["xlsx_exporter.py"]
end
Routes --> Engine
Routes --> Exporter
Engine --> PortfolioSchema
Engine --> RequestSchema
Engine --> FilterSchema
Exporter --> PortfolioSchema
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Core Components
This section outlines the fundamental components involved in portfolio construction:

### Portfolio Schema
Defines the structure for portfolio configurations including:
- Portfolio metadata (name, description, creation date)
- Construction parameters (scoring weights, filters, grouping criteria)
- Results structure for preview and build operations
- Export configuration options

### Request Schemas
Provides validation for incoming requests:
- Preview request schema with configuration parameters
- Build request schema with workbook identifiers and filters
- Export request schema with format and output preferences

### Filter System
Implements flexible filtering capabilities:
- Multi-dimensional filtering across product attributes
- Dynamic filter composition and validation
- Support for categorical and numerical filter types

### Portfolio Engine
Orchestrates the complete construction pipeline:
- Validates input configurations
- Applies filters to datasets
- Executes scoring and ranking algorithms
- Generates portfolio results with metadata

### XLSX Exporter
Handles export functionality:
- Converts portfolio results to Excel format
- Supports configurable column mappings
- Provides download-ready artifacts

**Section sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Architecture Overview
The portfolio construction system follows a layered architecture with clear separation of concerns:

```mermaid
sequenceDiagram
participant Client as "Client Application"
participant API as "Routes Portfolios"
participant Engine as "Portfolio Engine"
participant Exporter as "XLSX Exporter"
participant Storage as "Workbook Cache"
Client->>API : POST /portfolios/preview
API->>Engine : validate_preview_config()
Engine->>Storage : fetch_workbook_data()
Storage-->>Engine : workbook_dataset
Engine->>Engine : apply_filters()
Engine->>Engine : calculate_scores()
Engine-->>API : preview_results
API-->>Client : 200 OK with preview data
Client->>API : POST /portfolios/build
API->>Engine : validate_build_request()
Engine->>Storage : fetch_workbook_data()
Storage-->>Engine : workbook_dataset
Engine->>Engine : construct_portfolio()
Engine-->>API : portfolio_with_metadata
API-->>Client : 201 Created with portfolio ID
Client->>API : POST /portfolios/export
API->>Exporter : validate_export_request()
Exporter->>Engine : fetch_portfolio_data()
Engine-->>Exporter : portfolio_results
Exporter->>Exporter : generate_xlsx()
Exporter-->>API : xlsx_file
API-->>Client : 200 OK with downloadable file
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

The architecture ensures:
- Clean separation between API, business logic, and data access
- Reusable components for preview, build, and export operations
- Extensible filter system supporting various product attributes
- Configurable export formats with standardized schemas

## Detailed Component Analysis

### POST /portfolios/preview Endpoint
The preview endpoint enables real-time portfolio configuration validation and visualization without permanent storage.

#### Request Schema
The preview request accepts configuration parameters including:
- Workbook identifier for dataset selection
- Filter definitions for product subset selection
- Scoring parameters for evaluation metrics
- Grouping criteria for result organization
- Preview-specific options (limit, offset, ordering)

#### Response Schema
Preview responses include:
- Configuration validation results
- Sample dataset with applied filters
- Calculated scores for preview items
- Metadata about filtering and scoring applied
- Estimated resource usage for full build

#### Processing Logic
```mermaid
flowchart TD
Start([Preview Request Received]) --> ValidateConfig["Validate Configuration"]
ValidateConfig --> ConfigValid{"Configuration Valid?"}
ConfigValid --> |No| ReturnError["Return Validation Error"]
ConfigValid --> |Yes| LoadDataset["Load Workbook Dataset"]
LoadDataset --> ApplyFilters["Apply Filter Criteria"]
ApplyFilters --> CalculateScores["Calculate Preview Scores"]
CalculateScores --> GenerateResults["Generate Preview Results"]
GenerateResults --> ReturnPreview["Return Preview Data"]
ReturnError --> End([End])
ReturnPreview --> End
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

### POST /portfolios/build Endpoint
The build endpoint executes the complete portfolio construction pipeline with persistent storage.

#### Request Schema
Build requests require:
- Workbook identification for source data
- Complete portfolio configuration
- Optional override parameters for scoring
- Metadata for portfolio tracking

#### Response Schema
Successful builds return:
- Unique portfolio identifier
- Full portfolio with all constructed assets
- Comprehensive metadata including timestamps
- Resource utilization statistics
- Link to export endpoint for downloadable formats

#### Construction Pipeline
```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Build Endpoint"
participant Engine as "Portfolio Engine"
participant DB as "Storage"
Client->>API : Build Request
API->>Engine : validate_and_parse()
Engine->>Engine : load_workbook_data()
Engine->>Engine : apply_filters()
Engine->>Engine : execute_scoring_pipeline()
Engine->>Engine : generate_rankings()
Engine->>DB : persist_portfolio()
DB-->>Engine : portfolio_id
Engine-->>API : portfolio_with_metadata
API-->>Client : 201 Created with portfolio_id
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

### POST /portfolios/export Endpoint
The export endpoint generates downloadable XLSX files from constructed portfolios.

#### Request Schema
Export requests specify:
- Portfolio identifier to export
- Format preferences (column mappings, styling)
- Output preferences (filename, compression)
- Access permissions for generated files

#### Response Schema
Exports return:
- Binary XLSX content
- Content-Disposition header for downloads
- MIME type application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
- File metadata including generation timestamp

#### Export Processing
```mermaid
flowchart TD
Start([Export Request]) --> ValidateRequest["Validate Export Request"]
ValidateRequest --> LoadPortfolio["Load Portfolio Data"]
LoadPortfolio --> TransformData["Transform to Export Format"]
TransformData --> ApplyFormatting["Apply Column Mappings"]
ApplyFormatting --> GenerateFile["Generate XLSX File"]
GenerateFile --> SetHeaders["Set Download Headers"]
SetHeaders --> ReturnFile["Return File Content"]
ReturnFile --> End([Export Complete])
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Dependency Analysis
The portfolio construction system exhibits strong modularity with well-defined dependencies:

```mermaid
graph TB
subgraph "External Dependencies"
FastAPI[FastAPI Framework]
Pydantic[Pydantic Validation]
Pandas[Pandas Data Processing]
Openpyxl[Openpyxl XLSX Generation]
end
subgraph "Internal Dependencies"
RoutesPortfolios[routes_portfolios.py]
PortfolioEngine[portfolio_engine.py]
XLSXExporter[xlsx_exporter.py]
PortfolioSchema[portfolio.py]
RequestSchema[requests.py]
FilterSchema[filters.py]
EnumSchema[enums.py]
end
RoutesPortfolios --> PortfolioEngine
RoutesPortfolios --> XLSXExporter
PortfolioEngine --> PortfolioSchema
PortfolioEngine --> RequestSchema
PortfolioEngine --> FilterSchema
XLSXExporter --> PortfolioSchema
XLSXExporter --> EnumSchema
RoutesPortfolios --> FastAPI
PortfolioEngine --> Pandas
XLSXExporter --> Openpyxl
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

Key dependency characteristics:
- Loose coupling between API routes and business logic
- Strong validation boundaries using Pydantic schemas
- Clear separation between data processing and export concerns
- Extensible filter system independent of core construction logic

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Performance Considerations
The portfolio construction system is designed for scalability and efficient resource utilization:

### Memory Management
- Streaming data processing for large datasets
- Lazy evaluation of computed scores
- Configurable batch sizes for filtering operations
- Efficient data structures for intermediate results

### Caching Strategies
- Workbook dataset caching with TTL
- Filtered result caching for repeated queries
- Export artifact caching to avoid recomputation
- Metadata caching for frequently accessed configurations

### Parallel Processing
- Concurrent filter application across multiple dimensions
- Parallel scoring calculations for large item sets
- Asynchronous export generation for heavy computations
- Connection pooling for database operations

### Optimization Recommendations
- Use preview endpoint for configuration validation before full builds
- Implement appropriate filter specificity to reduce dataset size
- Configure export parameters to minimize memory footprint
- Monitor resource usage during large-scale operations

## Troubleshooting Guide
Common issues and their resolutions:

### Validation Errors
**Issue**: Portfolio configuration validation failures
**Causes**: Invalid filter syntax, missing required fields, unsupported parameter combinations
**Resolution**: Review request schemas, validate against portfolio configuration examples, check filter syntax compliance

### Performance Issues
**Issue**: Slow preview or build operations
**Causes**: Broad filter criteria, large dataset sizes, insufficient system resources
**Resolution**: Narrow filter scope, optimize workbook structure, increase system resources, implement pagination

### Export Failures
**Issue**: XLSX generation errors
**Causes**: Memory constraints, invalid portfolio data, unsupported data types
**Resolution**: Reduce export scope, validate portfolio completeness, check data type compatibility

### Integration Patterns
Recommended workflow patterns for client applications:

#### Basic Portfolio Workflow
```mermaid
sequenceDiagram
participant Client as "Client Application"
participant API as "Portfolio API"
Client->>API : POST /portfolios/preview (configuration)
API-->>Client : Preview results with validation
alt Configuration Valid
Client->>API : POST /portfolios/build (workbook_id, filters)
API-->>Client : Portfolio ID with metadata
Client->>API : POST /portfolios/export (portfolio_id)
API-->>Client : XLSX file for download
else Configuration Invalid
Client->>Client : Adjust configuration and retry
end
```

#### Advanced Filtering Workflow
```mermaid
flowchart TD
Start([Start Advanced Filtering]) --> DefineScope["Define Product Scope"]
DefineScope --> ApplyCategory["Apply Category Filters"]
ApplyCategory --> ApplyPrice["Apply Price Range"]
ApplyPrice --> ApplyAttributes["Apply Attribute Filters"]
ApplyAttributes --> TestFilters["Test Filter Combinations"]
TestFilters --> OptimizeFilters["Optimize Filter Performance"]
OptimizeFilters --> ExecuteBuild["Execute Portfolio Build"]
ExecuteBuild --> ExportResults["Export to XLSX"]
ExportResults --> End([Complete])
```

Best practices for integration:
- Always use preview endpoint before executing full builds
- Implement proper error handling for validation failures
- Cache frequently used configurations for reuse
- Monitor API response times and adjust request patterns accordingly
- Use pagination for large result sets in preview operations

**Section sources**
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- [api.md](file://pcmEngine/docs/api.md)

## Conclusion
The portfolio construction API provides a robust, scalable solution for product portfolio management with comprehensive preview, build, and export capabilities. The system's layered architecture ensures maintainability while providing powerful filtering and scoring mechanisms. By following the documented schemas, workflows, and best practices, developers can integrate portfolio construction functionality effectively into their applications. The modular design supports future enhancements including additional export formats, advanced filtering options, and extended scoring algorithms.