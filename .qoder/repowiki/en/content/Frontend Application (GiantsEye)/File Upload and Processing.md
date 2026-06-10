# File Upload and Processing

<cite>
**Referenced Files in This Document**
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)
- [file-upload.tsx](file://GiantsEye/components/ui/file-upload.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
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
This document provides comprehensive coverage of the file upload and processing system, focusing on the frontend upload panel, Excel file handling, validation processes, progress tracking, and backend integration. It explains the build loader component, error handling strategies, asynchronous processing patterns, and the relationship with the portfolio builder and API integration patterns. The goal is to equip developers and stakeholders with practical guidance for implementing robust file ingestion workflows.

## Project Structure
The file upload and processing functionality spans three primary areas:
- Frontend React components for upload UI and progress indication
- Shared API client for backend communication
- Backend Python services for workbook parsing and export

```mermaid
graph TB
subgraph "Frontend"
FUP["file-upload-panel.tsx"]
FU["file-upload.tsx"]
BL["build-loader.tsx"]
PB["PortfolioBuilder.tsx"]
API["api.ts"]
end
subgraph "Backend"
RW["routes_workbooks.py"]
WP["workbook_parser.py"]
XE["xlsx_exporter.py"]
end
FUP --> FU
FUP --> BL
FUP --> API
PB --> API
API --> RW
RW --> WP
RW --> XE
```

**Diagram sources**
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [file-upload.tsx](file://GiantsEye/components/ui/file-upload.tsx)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)

**Section sources**
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

## Core Components
This section outlines the primary components involved in file upload and processing, their roles, and how they collaborate.

- File Upload Panel: Orchestrates user interactions, validation, and progress reporting during uploads.
- Build Loader: Provides visual feedback and progress tracking during asynchronous processing.
- UI File Upload: Reusable component for drag-and-drop or file selection with initial validation.
- API Client: Centralized HTTP client for backend communication with standardized request/response handling.
- Backend Workbook Routes: Exposes endpoints for workbook ingestion, parsing, and export.
- Workbook Parser: Processes uploaded Excel files and transforms them into structured data.
- Exporter: Generates downloadable Excel outputs after processing.

Key responsibilities:
- Validation: File type checks, size limits, and content verification.
- Progress Tracking: Real-time updates via loaders and state management.
- Asynchronous Processing: Non-blocking upload and processing flows.
- Error Handling: Clear user feedback and graceful degradation.
- Portfolio Builder Integration: Seamless handoff from upload to portfolio generation.

**Section sources**
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)
- [file-upload.tsx](file://GiantsEye/components/ui/file-upload.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)

## Architecture Overview
The upload and processing pipeline follows a layered architecture:
- Frontend: Upload UI, validation, and progress tracking
- API Layer: Request routing and response formatting
- Processing Layer: Workbook parsing and export generation
- State Management: Upload state, progress, and user feedback

```mermaid
sequenceDiagram
participant User as "User"
participant Panel as "FileUploadPanel"
participant UI as "UI FileUpload"
participant Loader as "BuildLoader"
participant APIClient as "api.ts"
participant Routes as "routes_workbooks.py"
participant Parser as "workbook_parser.py"
participant Exporter as "xlsx_exporter.py"
User->>Panel : Select or drop Excel file
Panel->>UI : Initialize upload with validation
UI-->>Panel : Validation result
Panel->>APIClient : POST /workbooks/upload (multipart/form-data)
APIClient-->>Routes : Forward request
Routes->>Parser : Parse workbook asynchronously
Parser-->>Routes : Parsed data + status
Routes-->>APIClient : JSON response {status, taskId}
APIClient-->>Panel : Upload initiated
Panel->>Loader : Start progress tracking
loop Polling until completion
Panel->>APIClient : GET /workbooks/status/{taskId}
APIClient-->>Panel : {status, progress, errors}
Panel->>Loader : Update progress
end
Panel-->>User : Show success/download or error
Panel->>APIClient : GET /workbooks/export/{taskId}
APIClient-->>User : Download processed workbook
```

**Diagram sources**
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [file-upload.tsx](file://GiantsEye/components/ui/file-upload.tsx)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Detailed Component Analysis

### File Upload Panel
The upload panel coordinates the entire workflow:
- Accepts Excel files via drag-and-drop or file selection
- Performs initial validation (type, size)
- Initiates upload to backend
- Manages upload state and progress
- Handles errors and retries
- Triggers download upon completion

Implementation highlights:
- State management for selected files, upload status, and progress
- Integration with the shared API client
- Progress tracking using polling or event-driven updates
- User feedback through loaders and notifications

```mermaid
flowchart TD
Start(["User selects Excel file"]) --> Validate["Validate file type and size"]
Validate --> Valid{"Valid?"}
Valid --> |No| ShowError["Show validation error"]
Valid --> |Yes| Upload["POST /workbooks/upload"]
Upload --> Track["Track progress via taskId"]
Track --> StatusCheck["Poll /workbooks/status/{taskId}"]
StatusCheck --> Processing{"Processing?"}
Processing --> |Yes| UpdateProgress["Update progress"]
Processing --> |No| Completion{"Success?"}
Completion --> |Yes| Download["GET /workbooks/export/{taskId}"]
Completion --> |No| HandleError["Show error and allow retry"]
UpdateProgress --> StatusCheck
Download --> End(["Done"])
HandleError --> End
ShowError --> End
```

**Diagram sources**
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

**Section sources**
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)

### Build Loader Component
The build loader provides continuous feedback during asynchronous processing:
- Visual progress indicators
- Status messages
- Optional cancellation or retry actions
- Integration with upload state management

Usage pattern:
- Rendered when upload starts
- Updated with progress percentage and current stage
- Hidden on completion or error

**Section sources**
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)

### UI File Upload Component
The reusable file upload component handles:
- Drag-and-drop area
- File selection dialog
- Initial validation (extension, size)
- Preview of selected files
- Event callbacks for success/error

Integration:
- Consumed by the upload panel
- Emits validated file lists to the panel

**Section sources**
- [file-upload.tsx](file://GiantsEye/components/ui/file-upload.tsx)

### API Client Integration
The API client centralizes HTTP interactions:
- Base URL configuration
- Request interceptors for auth and headers
- Response normalization
- Error mapping to user-friendly messages
- Retry logic and timeout handling

Endpoints used:
- POST /workbooks/upload: Upload Excel file
- GET /workbooks/status/{taskId}: Check processing status
- GET /workbooks/export/{taskId}: Download processed workbook

**Section sources**
- [api.ts](file://GiantsEye/lib/api.ts)

### Backend Workbook Routes
The backend exposes endpoints for workbook processing:
- Upload endpoint accepts multipart/form-data
- Returns a task identifier for tracking
- Status endpoint reports progress and completion
- Export endpoint serves the processed workbook

Processing stages:
- Validation: Schema and content checks
- Parsing: Workbook conversion to internal structures
- Scoring/Grouping/Ranking: Portfolio engine transformations
- Export: Generation of downloadable workbook

**Section sources**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

### Workbook Parser
The parser transforms Excel files into structured data:
- Column mapping and type coercion
- Filtering and grouping
- Brand scoring and ranking
- Metadata enrichment

Error handling:
- Row-level validation failures
- Schema mismatches
- Recovery strategies for missing or malformed data

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)

### Exporter
The exporter generates the final workbook:
- Applies transformations from the portfolio engine
- Writes sheets and formats
- Ensures compatibility with Excel standards

**Section sources**
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

### Portfolio Builder Integration
The portfolio builder consumes processed data:
- Receives task ID or processed dataset
- Renders results and insights
- Provides navigation to export/download

**Section sources**
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)

## Dependency Analysis
The upload and processing system exhibits clear separation of concerns:
- Frontend components depend on the API client
- API routes depend on backend services
- Services encapsulate domain logic (parsing, exporting)
- State flows from UI to API to backend and back

```mermaid
graph LR
FUP["file-upload-panel.tsx"] --> API["api.ts"]
FU["file-upload.tsx"] --> FUP
BL["build-loader.tsx"] --> FUP
API --> RW["routes_workbooks.py"]
RW --> WP["workbook_parser.py"]
RW --> XE["xlsx_exporter.py"]
PB["PortfolioBuilder.tsx"] --> API
```

**Diagram sources**
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [file-upload.tsx](file://GiantsEye/components/ui/file-upload.tsx)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)

**Section sources**
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

## Performance Considerations
- Asynchronous processing: Offload heavy work to backend tasks to keep UI responsive
- Chunked uploads: For very large files, consider chunked transfer strategies
- Caching: Cache parsed results when applicable to avoid redundant processing
- Parallelization: Process independent rows or sheets concurrently where safe
- Compression: Use efficient serialization formats for intermediate data
- Network efficiency: Minimize payload sizes and leverage compression

## Troubleshooting Guide
Common issues and resolutions:
- Invalid file type: Ensure Excel extension and supported format; show clear error messages
- Large file size: Implement size limits and streaming upload strategies
- Network timeouts: Add retry logic with exponential backoff
- Parsing errors: Validate schema early; provide row-level error reports
- Progress stalls: Implement heartbeat monitoring and fallback UI states
- Export failures: Verify backend permissions and disk space; offer manual retry

Error handling patterns:
- Frontend: Display actionable messages and retry options
- Backend: Log detailed errors, return structured error responses, and maintain audit trails

**Section sources**
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

## Conclusion
The file upload and processing system combines a robust frontend UI with a scalable backend pipeline. By leveraging asynchronous processing, structured validation, and clear progress feedback, it delivers a reliable user experience. Integrating with the portfolio builder ensures seamless transitions from upload to actionable insights, while the API client and backend services provide a solid foundation for extensibility and maintenance.