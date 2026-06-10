# Portfolio Builder Component

<cite>
**Referenced Files in This Document**
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [api.ts](file://GiantsEye/lib/api.ts)
- [types.ts](file://GiantsEye/lib/types.ts)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [filter-multi-select.tsx](file://GiantsEye/components/portfolio/filter-multi-select.tsx)
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
- [build-loader.tsx](file://GiantsEye/components/portfolio/build-loader.tsx)
- [page.tsx](file://GiantsEye/app/portfolio/page.tsx)
- [combobox.tsx](file://GiantsEye/components/ui/combobox.tsx)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [State Management Patterns](#state-management-patterns)
7. [Workflow Orchestration](#workflow-orchestration)
8. [Integration with FilterContext](#integration-with-filtercontext)
9. [Real-time Preview Functionality](#real-time-preview-functionality)
10. [Portfolio Construction Logic](#portfolio-construction-logic)
11. [Component Usage Examples](#component-usage-examples)
12. [Error Handling Strategies](#error-handling-strategies)
13. [Performance Optimization Techniques](#performance-optimization-techniques)
14. [API Integration and Data Flow](#api-integration-and-data-flow)
15. [Common Implementation Challenges](#common-implementation-challenges)
16. [Troubleshooting Guide](#troubleshooting-guide)
17. [Conclusion](#conclusion)

## Introduction

The Portfolio Builder component is a sophisticated React application designed to construct investment portfolios from workbook data. It provides an intuitive interface for filtering, previewing, building, and exporting portfolio configurations while maintaining real-time feedback and comprehensive error handling.

This component serves as the primary user interface for the portfolio construction workflow, integrating multiple specialized panels and leveraging a centralized state management system powered by React's Context API and useReducer hook.

## Project Structure

The portfolio builder follows a modular architecture with clear separation of concerns:

```mermaid
graph TB
subgraph "Application Layer"
Page[Portfolio Page]
Builder[PortfolioBuilder Component]
end
subgraph "State Management"
Context[FilterContext Provider]
State[PortfolioFilterState]
end
subgraph "UI Components"
Upload[FileUploadPanel]
Filters[FilterPanel]
Results[ResultsPanel]
Loader[BuildLoader]
MultiSelect[FilterMultiSelect]
end
subgraph "Services Layer"
API[API Client]
Types[Type Definitions]
Utils[Utility Functions]
end
subgraph "External Services"
Engine[pcmEngine API]
end
Page --> Builder
Builder --> Context
Builder --> Upload
Builder --> Filters
Builder --> Results
Builder --> Loader
Filters --> MultiSelect
Context --> API
API --> Engine
Builder --> API
API --> Types
Context --> Utils
```

**Diagram sources**
- [page.tsx:1-11](file://GiantsEye/app/portfolio/page.tsx#L1-L11)
- [PortfolioBuilder.tsx:17-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L17-L124)
- [FilterContext.tsx:365-444](file://GiantsEye/contexts/FilterContext.tsx#L365-L444)

**Section sources**
- [page.tsx:1-11](file://GiantsEye/app/portfolio/page.tsx#L1-L11)
- [PortfolioBuilder.tsx:17-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L17-L124)

## Core Components

The portfolio builder consists of several interconnected components that work together to provide a seamless user experience:

### Primary Components

1. **PortfolioBuilder** - Main orchestrator component
2. **FilterContext** - Centralized state management
3. **FileUploadPanel** - Workbook ingestion interface
4. **FilterPanel** - Dynamic filtering interface
5. **ResultsPanel** - Portfolio visualization
6. **BuildLoader** - Real-time progress indication

### Supporting Components

- **FilterMultiSelect** - Advanced multi-selection interface
- **FilterRequest Utilities** - Request construction helpers
- **API Client** - Service layer abstraction
- **Type Definitions** - TypeScript contract enforcement

**Section sources**
- [PortfolioBuilder.tsx:9-15](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L9-L15)
- [FilterContext.tsx:27-58](file://GiantsEye/contexts/FilterContext.tsx#L27-L58)

## Architecture Overview

The portfolio builder implements a unidirectional data flow architecture with centralized state management:

```mermaid
sequenceDiagram
participant User as User
participant Builder as PortfolioBuilder
participant Context as FilterContext
participant API as API Client
participant Engine as pcmEngine
User->>Builder : Upload Workbook
Builder->>Context : SET_FILE action
Context->>API : parseWorkbook()
API->>Engine : POST /api/v1/workbooks/parse
Engine-->>API : Parse response
API-->>Context : Parse result
Context-->>Builder : Updated state
User->>Builder : Configure filters
Builder->>Context : Filter actions
Context->>Context : State update
Context->>API : previewPortfolio()
API->>Engine : POST /api/v1/portfolios/preview
Engine-->>API : Preview response
API-->>Context : Preview data
Context-->>Builder : Live counts
User->>Builder : Click Build
Builder->>API : buildPortfolio()
API->>Engine : POST /api/v1/portfolios/build
Engine-->>API : Build response
API-->>Builder : Portfolio results
Builder-->>User : Display results
```

**Diagram sources**
- [PortfolioBuilder.tsx:23-54](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L23-L54)
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)
- [api.ts:83-103](file://GiantsEye/lib/api.ts#L83-L103)

## Detailed Component Analysis

### PortfolioBuilder Component

The PortfolioBuilder serves as the main orchestrator, coordinating state updates, API calls, and UI rendering:

```mermaid
classDiagram
class PortfolioBuilder {
+state : PortfolioFilterState
+results : BuildResponse | null
+building : boolean
+buildError : string | null
+handleBuild() void
+handleExport() void
}
class FilterContext {
+state : PortfolioFilterState
+dispatch(action) void
+matchCounts : object
+matchCountsLoading : boolean
}
class API {
+buildPortfolio(request) Promise
+exportPortfolio(request) Promise
+previewPortfolio(request) Promise
+downloadBlob(blob, filename) void
}
PortfolioBuilder --> FilterContext : uses
PortfolioBuilder --> API : calls
FilterContext --> API : delegates
```

**Diagram sources**
- [PortfolioBuilder.tsx:17-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L17-L124)
- [FilterContext.tsx:353-444](file://GiantsEye/contexts/FilterContext.tsx#L353-L444)
- [api.ts:83-137](file://GiantsEye/lib/api.ts#L83-L137)

Key implementation patterns include:

- **Callback Memoization**: Uses `useCallback` for event handlers to prevent unnecessary re-renders
- **State Management**: Maintains local state for build progress and error handling
- **Conditional Rendering**: Dynamically shows/hides UI elements based on state conditions
- **Error Boundaries**: Comprehensive error handling with user-friendly messages

**Section sources**
- [PortfolioBuilder.tsx:17-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L17-L124)

### FilterContext State Management

The FilterContext implements a sophisticated state management system using useReducer:

```mermaid
stateDiagram-v2
[*] --> InitialState
InitialState --> FileUploaded : SET_FILE
FileUploaded --> ActiveFilters : Configure filters
ActiveFilters --> PreviewMode : Live preview
ActiveFilters --> BuildingPortfolio : Build action
PreviewMode --> ActiveFilters : State change
BuildingPortfolio --> ResultsAvailable : Build complete
ResultsAvailable --> ActiveFilters : Reset filters
ResultsAvailable --> FileUploaded : Clear file
state "ActiveFilters" as ActiveFilters {
[*] --> GroupBy
GroupBy --> GroupMode
GroupMode --> BudgetSettings
BudgetSettings --> IncludeFilters
IncludeFilters --> ExcludeFilters
ExcludeFilters --> ParameterRanges
ParameterRanges --> [*]
}
```

**Diagram sources**
- [FilterContext.tsx:197-347](file://GiantsEye/contexts/FilterContext.tsx#L197-L347)

**Section sources**
- [FilterContext.tsx:197-347](file://GiantsEye/contexts/FilterContext.tsx#L197-L347)

## State Management Patterns

### Centralized State Architecture

The portfolio builder employs a hierarchical state management approach:

1. **Global State**: Managed by FilterContext using useReducer
2. **Local State**: Handled by individual components for UI-specific data
3. **Persistent State**: Stored in localStorage for filter presets

### State Update Flow

```mermaid
flowchart TD
UserInteraction[User Interaction] --> ActionCreator[Action Creator]
ActionCreator --> Reducer[Reducer Function]
Reducer --> StateUpdate[State Update]
StateUpdate --> Effect[Side Effects]
Effect --> API[API Call]
API --> Response[Response Handler]
Response --> UIUpdate[UI Update]
UIUpdate --> UserFeedback[User Feedback]
```

**Diagram sources**
- [FilterContext.tsx:197-347](file://GiantsEye/contexts/FilterContext.tsx#L197-L347)

### Preset Management System

The system includes robust preset functionality:

- **Automatic Serialization**: Presets saved to localStorage
- **Hydration on Load**: Presets restored on component mount
- **Conflict Resolution**: Handles preset conflicts gracefully
- **Version Control**: Tracks creation/update timestamps

**Section sources**
- [FilterContext.tsx:172-191](file://GiantsEye/contexts/FilterContext.tsx#L172-L191)
- [FilterContext.tsx:422-424](file://GiantsEye/contexts/FilterContext.tsx#L422-L424)

## Workflow Orchestration

### Complete Build Workflow

The portfolio builder orchestrates a multi-stage workflow:

```mermaid
flowchart TD
Start([User Uploads Workbook]) --> Parse[Parse Workbook]
Parse --> Validate[Validate Metadata]
Validate --> Configure[Configure Filters]
Configure --> Preview[Live Preview]
Preview --> Build[Build Portfolio]
Build --> Export[Export Results]
Export --> End([Complete])
Configure --> Adjust[Adjust Filters]
Adjust --> Preview
Adjust --> Build
Validate --> Error[Show Validation Error]
Error --> Configure
Build --> Error
Error --> Configure
```

**Diagram sources**
- [file-upload-panel.tsx:13-45](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L13-L45)
- [PortfolioBuilder.tsx:23-54](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L23-L54)

### Real-time Preview Mechanism

The system implements debounced live preview functionality:

- **Debounce Timer**: 350ms delay to prevent excessive API calls
- **Request Cancellation**: Prevents race conditions with concurrent requests
- **Fallback Mechanisms**: Graceful degradation when API calls fail
- **Loading States**: Visual feedback during preview calculations

**Section sources**
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)

## Integration with FilterContext

### Context Provider Setup

The FilterContext wraps the entire portfolio builder with comprehensive state management:

```mermaid
graph LR
Provider[FilterProvider] --> State[useReducer State]
Provider --> Preview[Preview Counts]
Provider --> Effects[Side Effects]
Provider --> Presets[Preset Management]
State --> Upload[File Upload]
State --> Filters[Filter Configuration]
State --> Results[Build Results]
Effects --> Debounce[Debounced Preview]
Effects --> Storage[Local Storage]
Effects --> Cleanup[Cleanup Effects]
```

**Diagram sources**
- [FilterContext.tsx:365-433](file://GiantsEye/contexts/FilterContext.tsx#L365-L433)

### Consumer Pattern

Components consume context through custom hooks:

- **useFilter Hook**: Provides state, dispatch, and computed values
- **Selective Updates**: Components only re-render when relevant state changes
- **Error Boundaries**: Proper error handling when context is unavailable

**Section sources**
- [FilterContext.tsx:435-441](file://GiantsEye/contexts/FilterContext.tsx#L435-L441)

## Real-time Preview Functionality

### Preview Architecture

The preview system provides immediate feedback on filter effectiveness:

```mermaid
sequenceDiagram
participant UI as Filter UI
participant Context as FilterContext
participant Debouncer as Debounce Timer
participant API as API Client
participant Engine as pcmEngine
UI->>Context : State Change
Context->>Debouncer : Start 350ms timer
Debouncer->>API : buildPreviewRequest()
API->>Engine : POST /api/v1/portfolios/preview
Engine-->>API : Preview response
API-->>Context : Eligible counts
Context-->>UI : Update match counts
```

**Diagram sources**
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)
- [filter-request.ts:49-69](file://GiantsEye/lib/filter-request.ts#L49-L69)

### Performance Optimizations

- **Request Deduplication**: Prevents multiple simultaneous preview requests
- **Fallback Values**: Uses file metadata when preview API fails
- **Loading States**: Visual indicators for preview operations
- **Memory Management**: Proper cleanup of timers and effects

**Section sources**
- [FilterContext.tsx:374-417](file://GiantsEye/contexts/FilterContext.tsx#L374-L417)

## Portfolio Construction Logic

### Build Request Construction

The portfolio builder constructs complex build requests from user state:

```mermaid
flowchart TD
State[Filter State] --> BuildRequest[Build Request]
BuildRequest --> Filters[Filter Set]
BuildRequest --> Portfolio[Portfolio Config]
BuildRequest --> Construction[Construction Params]
Filters --> IncludeCategories[Include Categories]
Filters --> IncludeBrands[Include Brands]
Filters --> ExcludeCategories[Exclude Categories]
Filters --> ExcludeBrands[Exclude Brands]
Filters --> ExcludeAsins[Exclude ASINs]
Filters --> ExcludeVariations[Exclude Variations]
Filters --> ExcludeStatuses[Exclude Statuses]
Filters --> ParameterRanges[Parameter Ranges]
Portfolio --> Level[Portfolio Level]
Portfolio --> Presentation[Presentation Mode]
Construction --> Budget[Budget]
Construction --> Discount[Discount Rate]
Construction --> MOQ[Minimum Order Quantity]
Construction --> Concentration[Max Concentration]
```

**Diagram sources**
- [PortfolioBuilder.tsx:30-44](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L30-L44)
- [filter-request.ts:19-47](file://GiantsEye/lib/filter-request.ts#L19-L47)

### Export Functionality

The export system generates downloadable Excel files:

- **Dynamic Filenames**: Based on current date
- **Blob Generation**: Efficient binary data handling
- **Browser Compatibility**: Cross-browser download support
- **Error Handling**: Graceful failure scenarios

**Section sources**
- [PortfolioBuilder.tsx:56-73](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L56-L73)
- [api.ts:105-124](file://GiantsEye/lib/api.ts#L105-L124)

## Component Usage Examples

### Basic Integration

```typescript
// Basic usage in Next.js page
import { FilterProvider } from "@/contexts/FilterContext";
import { PortfolioBuilder } from "./PortfolioBuilder";

export default function PortfolioPage() {
  return (
    <FilterProvider>
      <PortfolioBuilder />
    </FilterProvider>
  );
}
```

### State Update Patterns

```typescript
// Example of updating filter state
const { dispatch } = useFilter();

// Update budget filter
dispatch({
  type: "SET_BUDGET",
  payload: 5000
});

// Toggle include/exclude filter
dispatch({
  type: "TOGGLE_SET_ITEM",
  payload: {
    field: "includeCategories",
    value: "Electronics"
  }
});
```

### Error Handling Examples

```typescript
// Handle build errors
const handleBuild = useCallback(async () => {
  try {
    const response = await buildPortfolio(request);
    setResults(response);
  } catch (error) {
    if (error instanceof ApiError) {
      setBuildError(error.detail);
    } else {
      setBuildError("An unexpected error occurred");
    }
  }
}, [request]);
```

**Section sources**
- [page.tsx:4-10](file://GiantsEye/app/portfolio/page.tsx#L4-L10)
- [FilterContext.tsx:73-93](file://GiantsEye/contexts/FilterContext.tsx#L73-L93)

## Error Handling Strategies

### Multi-layered Error Handling

The portfolio builder implements comprehensive error handling:

1. **Validation Layer**: File type and size validation
2. **API Layer**: Network and service error handling
3. **State Layer**: User-friendly error messages
4. **Recovery Layer**: Graceful degradation strategies

### Error Recovery Patterns

```mermaid
flowchart TD
Error[Error Occurs] --> Type{Error Type}
Type --> |Network| NetworkError[Network Error]
Type --> |API| APIError[API Error]
Type --> |Validation| ValidationError[Validation Error]
Type --> |Unknown| UnknownError[Unknown Error]
NetworkError --> Retry[Retry Logic]
APIError --> Fallback[Fallback Data]
ValidationError --> UserFix[User Fix Required]
UnknownError --> GenericError[Generic Error Message]
Retry --> UserNotification[Notify User]
Fallback --> UserNotification
UserFix --> UserNotification
GenericError --> UserNotification
```

**Diagram sources**
- [api.ts:21-44](file://GiantsEye/lib/api.ts#L21-L44)
- [file-upload-panel.tsx:37-42](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L37-L42)

### User Experience Considerations

- **Progressive Disclosure**: Only show relevant error information
- **Actionable Messages**: Provide clear next steps for resolution
- **Visual Feedback**: Loading states and success indicators
- **Accessibility**: Screen reader friendly error messages

**Section sources**
- [api.ts:21-44](file://GiantsEye/lib/api.ts#L21-L44)
- [PortfolioBuilder.tsx:110-115](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L110-L115)

## Performance Optimization Techniques

### Memory Management

1. **Callback Memoization**: Uses `useCallback` to prevent unnecessary re-renders
2. **State Normalization**: Efficient state structure to minimize updates
3. **Resource Cleanup**: Proper cleanup of timers and subscriptions
4. **Lazy Loading**: Components load only when needed

### Network Optimization

1. **Request Debouncing**: 350ms debounce for preview requests
2. **Request Cancellation**: Prevents race conditions
3. **Error Caching**: Fallback to file metadata when API fails
4. **Connection Pooling**: Reuses connections where possible

### UI Performance

1. **Virtual Scrolling**: Large lists use virtualization
2. **Component Splitting**: Heavy components split into smaller pieces
3. **Optimized Rendering**: Conditional rendering based on state changes
4. **Efficient State Updates**: Minimal state updates per user action

**Section sources**
- [PortfolioBuilder.tsx:23-54](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L23-L54)
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)

## API Integration and Data Flow

### API Client Architecture

The API client provides a clean abstraction layer:

```mermaid
classDiagram
class ApiClient {
+checkHealth() HealthResponse
+inspectWorkbook(file) WorkbookInspection
+parseWorkbook(file) ParseWorkbookResponse
+previewPortfolio(req) PreviewResponse
+buildPortfolio(req) BuildResponse
+exportPortfolio(req) Blob
+downloadBlob(blob, filename) void
}
class RequestBuilder {
+buildFiltersFromState(state) PortfolioFilterSet
+buildPreviewRequest(state) PreviewRequest
+resolveIncludeList(selected, allItems) string[]
}
class TypeSystem {
+PortfolioFilterState
+BuildRequest
+BuildResponse
+ApiError
}
ApiClient --> RequestBuilder : uses
ApiClient --> TypeSystem : validates
RequestBuilder --> TypeSystem : creates
```

**Diagram sources**
- [api.ts:83-137](file://GiantsEye/lib/api.ts#L83-L137)
- [filter-request.ts:19-74](file://GiantsEye/lib/filter-request.ts#L19-L74)
- [types.ts:127-202](file://GiantsEye/lib/types.ts#L127-L202)

### Data Flow Patterns

1. **Unidirectional Data Flow**: State updates flow from UI to API to UI
2. **Immutable Updates**: State modifications create new objects
3. **Async Operations**: All network calls handled asynchronously
4. **Type Safety**: Full TypeScript coverage for all data structures

**Section sources**
- [api.ts:83-137](file://GiantsEye/lib/api.ts#L83-L137)
- [filter-request.ts:19-74](file://GiantsEye/lib/filter-request.ts#L19-L74)

## Common Implementation Challenges

### Challenge 1: State Synchronization

**Problem**: Keeping UI state synchronized with backend state
**Solution**: Debounced preview requests with request ID tracking

### Challenge 2: Large Dataset Handling

**Problem**: Performance issues with large workbook uploads
**Solution**: Virtual scrolling, lazy loading, and efficient state updates

### Challenge 3: Complex Filter Logic

**Problem**: Managing numerous filter combinations
**Solution**: Centralized filter state with preset system

### Challenge 4: Real-time Collaboration

**Problem**: Multiple users modifying the same filters
**Solution**: Local-first state with server-side validation

### Challenge 5: Error Recovery

**Problem**: Graceful handling of network failures
**Solution**: Fallback mechanisms and retry logic

**Section sources**
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)
- [file-upload-panel.tsx:23-29](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L23-L29)

## Troubleshooting Guide

### Common Issues and Solutions

#### Issue: Build Requests Fail
**Symptoms**: Build button disabled, error messages appear
**Causes**: 
- Missing workbook file
- Invalid filter combinations
- API service downtime
**Solutions**:
- Verify workbook upload completion
- Check filter validity
- Monitor API health endpoint

#### Issue: Preview Not Updating
**Symptoms**: Live counts not changing after filter updates
**Causes**:
- Debounce timer preventing updates
- API request cancellation
- Network connectivity issues
**Solutions**:
- Wait for debounce period (350ms)
- Check browser console for errors
- Verify API service availability

#### Issue: Export Fails
**Symptoms**: Download button disabled, error notifications
**Causes**:
- No build results available
- Browser download restrictions
- File size limitations
**Solutions**:
- Ensure successful build completion
- Try different browser
- Check file size limits

### Debugging Techniques

1. **Console Logging**: Enable detailed logging for state changes
2. **Network Inspection**: Monitor API requests and responses
3. **State Inspection**: Use React DevTools to inspect component state
4. **Error Boundaries**: Implement comprehensive error catching

**Section sources**
- [PortfolioBuilder.tsx:48-53](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L48-L53)
- [FilterContext.tsx:409-416](file://GiantsEye/contexts/FilterContext.tsx#L409-L416)

## Conclusion

The Portfolio Builder component represents a sophisticated implementation of modern React patterns combined with enterprise-grade state management and API integration. Its modular architecture, comprehensive error handling, and real-time preview capabilities make it a robust solution for portfolio construction workflows.

Key strengths include:

- **Scalable Architecture**: Modular design supports future enhancements
- **User Experience**: Intuitive interface with comprehensive feedback
- **Performance**: Optimized for large datasets and complex operations
- **Reliability**: Comprehensive error handling and recovery mechanisms
- **Maintainability**: Clean code structure and extensive type safety

The component serves as an excellent example of how to build complex, data-driven applications while maintaining performance, usability, and reliability standards suitable for production environments.