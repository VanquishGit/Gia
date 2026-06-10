# Frontend Application (GiantsEye)

<cite>
**Referenced Files in This Document**
- [layout.tsx](file://GiantsEye/app/layout.tsx)
- [theme-provider.tsx](file://GiantsEye/components/theme-provider.tsx)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [types.ts](file://GiantsEye/lib/types.ts)
- [utils.ts](file://GiantsEye/lib/utils.ts)
- [page.tsx](file://GiantsEye/app/portfolio/page.tsx)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [filter-multi-select.tsx](file://GiantsEye/components/portfolio/filter-multi-select.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [combobox.tsx](file://GiantsEye/components/ui/combobox.tsx)
- [globals.css](file://GiantsEye/app/globals.css)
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
This document explains the frontend application for GiantsEye, a Next.js/React interface for Amazon wholesale portfolio construction and analysis. It covers the application architecture, routing structure, component organization, the portfolio builder workflow, filter system implementation, state management patterns, UI component library, theme provider system, and responsive design. Practical examples demonstrate component usage, API integration patterns, and user interaction flows suitable for both beginners and experienced developers.

## Project Structure
The frontend is organized around a Next.js App Router layout with a global theme provider, a sidebar navigation, and modular pages under the app directory. The portfolio builder is the primary interactive page, backed by a centralized filter context and a rich set of UI components.

```mermaid
graph TB
subgraph "App Router"
L["layout.tsx"]
P["portfolio/page.tsx"]
PB["portfolio/PortfolioBuilder.tsx"]
end
subgraph "State Management"
FC["contexts/FilterContext.tsx"]
end
subgraph "UI Library"
CB["components/ui/combobox.tsx"]
FP["components/portfolio/filter-panel.tsx"]
FMS["components/portfolio/filter-multi-select.tsx"]
RSP["components/portfolio/results-panel.tsx"]
FUP["components/portfolio/file-upload-panel.tsx"]
end
subgraph "API Layer"
API["lib/api.ts"]
FR["lib/filter-request.ts"]
TYP["lib/types.ts"]
end
subgraph "Styling"
CSS["app/globals.css"]
TP["components/theme-provider.tsx"]
end
L --> P
P --> PB
PB --> FC
PB --> API
PB --> FR
PB --> TYP
FC --> API
FC --> FR
FP --> FMS
FP --> FC
FMS --> CB
RSP --> TYP
FUP --> API
L --> TP
L --> CSS
```

**Diagram sources**
- [layout.tsx:1-64](file://GiantsEye/app/layout.tsx#L1-L64)
- [page.tsx:1-11](file://GiantsEye/app/portfolio/page.tsx#L1-L11)
- [PortfolioBuilder.tsx:1-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L1-L124)
- [FilterContext.tsx:1-444](file://GiantsEye/contexts/FilterContext.tsx#L1-L444)
- [filter-panel.tsx:1-657](file://GiantsEye/components/portfolio/filter-panel.tsx#L1-L657)
- [filter-multi-select.tsx:1-142](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L1-L142)
- [results-panel.tsx:1-325](file://GiantsEye/components/portfolio/results-panel.tsx#L1-L325)
- [file-upload-panel.tsx:1-151](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L1-L151)
- [api.ts:1-140](file://GiantsEye/lib/api.ts#L1-L140)
- [filter-request.ts:1-74](file://GiantsEye/lib/filter-request.ts#L1-L74)
- [types.ts:1-294](file://GiantsEye/lib/types.ts#L1-L294)
- [combobox.tsx:1-300](file://GiantsEye/components/ui/combobox.tsx#L1-L300)
- [globals.css:1-198](file://GiantsEye/app/globals.css#L1-L198)
- [theme-provider.tsx:1-12](file://GiantsEye/components/theme-provider.tsx#L1-L12)

**Section sources**
- [layout.tsx:1-64](file://GiantsEye/app/layout.tsx#L1-L64)
- [page.tsx:1-11](file://GiantsEye/app/portfolio/page.tsx#L1-L11)

## Core Components
- Layout and Shell: The root layout sets up fonts, theme provider, sidebar, header, and tooltip provider. It wraps the entire app with providers enabling theme switching, tooltips, and sidebar interactions.
- Theme Provider: A thin wrapper around next-themes to manage light/dark/system themes with smooth transitions.
- Portfolio Builder Page: The main page composes the FilterProvider with the PortfolioBuilder component, orchestrating file upload, filter controls, and results rendering.
- Filter Context: Centralized state management for workbook parsing, filters, presets, live counts, and preview updates.
- UI Components: A comprehensive shadcn-inspired component library with combobox, chips, inputs, buttons, cards, and more.
- API Client: Typed wrappers for health, workbook inspection/parsing, portfolio preview/build/export, and download utilities.

**Section sources**
- [layout.tsx:26-63](file://GiantsEye/app/layout.tsx#L26-L63)
- [theme-provider.tsx:6-11](file://GiantsEye/components/theme-provider.tsx#L6-L11)
- [page.tsx:4-10](file://GiantsEye/app/portfolio/page.tsx#L4-L10)
- [FilterContext.tsx:365-441](file://GiantsEye/contexts/FilterContext.tsx#L365-L441)
- [api.ts:8-140](file://GiantsEye/lib/api.ts#L8-L140)

## Architecture Overview
The application follows a layered architecture:
- UI Layer: Pages and components render views and collect user input.
- State Layer: FilterContext manages complex filter state, presets, and live preview counts.
- API Layer: Encapsulates HTTP calls to the backend proxy, handling errors and typed responses.
- Types Layer: Shared TypeScript types mirror backend schemas for strong typing across layers.

```mermaid
graph TB
UI["UI Components<br/>PortfolioBuilder, Panels, Inputs"]
State["FilterContext<br/>useReducer + localStorage"]
API["API Client<br/>fetch wrappers"]
Types["Shared Types<br/>schemas, enums"]
Backend["pcmEngine Backend<br/>via /api/v1 proxy"]
UI --> State
UI --> API
State --> API
API --> Types
API --> Backend
```

**Diagram sources**
- [PortfolioBuilder.tsx:17-123](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L17-L123)
- [FilterContext.tsx:365-433](file://GiantsEye/contexts/FilterContext.tsx#L365-L433)
- [api.ts:83-124](file://GiantsEye/lib/api.ts#L83-L124)
- [types.ts:120-206](file://GiantsEye/lib/types.ts#L120-L206)

## Detailed Component Analysis

### Portfolio Builder Workflow
The PortfolioBuilder coordinates the end-to-end workflow:
- File Upload: Validates file type/size, parses workbook, and hydrates filter state.
- Filter Controls: Real-time filter adjustments update live preview counts.
- Build: Constructs a build request from current state and calls the backend.
- Results: Renders portfolio summaries and selectable items with expandable details.
- Export: Generates downloadable XLSX files.

```mermaid
sequenceDiagram
participant U as "User"
participant PB as "PortfolioBuilder"
participant API as "API Client"
participant BE as "pcmEngine"
U->>PB : "Upload workbook"
PB->>API : "parseWorkbook(file)"
API->>BE : "POST /api/v1/workbooks/parse"
BE-->>API : "ParseWorkbookResponse"
API-->>PB : "ParseWorkbookResponse"
PB->>PB : "Dispatch SET_FILE"
U->>PB : "Adjust filters"
PB->>API : "previewPortfolio(req)"
API->>BE : "POST /api/v1/portfolios/preview"
BE-->>API : "PreviewResponse"
API-->>PB : "Live counts"
U->>PB : "Click Build"
PB->>API : "buildPortfolio(req)"
API->>BE : "POST /api/v1/portfolios/build"
BE-->>API : "BuildResponse"
API-->>PB : "BuildResponse"
PB->>U : "Render results"
U->>PB : "Export XLSX"
PB->>API : "exportPortfolio(req)"
API->>BE : "POST /api/v1/portfolios/export"
BE-->>API : "Blob"
API-->>PB : "Blob"
PB->>U : "Download file"
```

**Diagram sources**
- [PortfolioBuilder.tsx:23-73](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L23-L73)
- [api.ts:68-124](file://GiantsEye/lib/api.ts#L68-L124)
- [filter-request.ts:49-69](file://GiantsEye/lib/filter-request.ts#L49-L69)

**Section sources**
- [PortfolioBuilder.tsx:17-123](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L17-L123)
- [file-upload-panel.tsx:10-151](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L10-L151)
- [results-panel.tsx:277-325](file://GiantsEye/components/portfolio/results-panel.tsx#L277-L325)

### Filter System Implementation
The filter system is built on a reducer pattern with a context provider:
- State Shape: Includes workbook metadata, include/exclude sets, parameter ranges, presets, and loading flags.
- Actions: Mutations for toggling sets, updating numeric ranges, managing presets, and resetting filters.
- Live Counts: Debounced preview API calls compute eligible brands/asins while users adjust filters.
- Persistence: Presets are serialized to localStorage and hydrated on mount.

```mermaid
flowchart TD
Start(["Filter Change"]) --> BuildReq["Build Preview Request"]
BuildReq --> CallAPI["Call previewPortfolio()"]
CallAPI --> Debounce["Debounce 350ms"]
Debounce --> Resp{"API Success?"}
Resp --> |Yes| UpdateCounts["Update matchCounts"]
Resp --> |No| Fallback["Fallback to metadata totals"]
UpdateCounts --> Render["Re-render counts in UI"]
Fallback --> Render
Render --> End(["Ready"])
```

**Diagram sources**
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)
- [filter-request.ts:49-69](file://GiantsEye/lib/filter-request.ts#L49-L69)
- [api.ts:83-92](file://GiantsEye/lib/api.ts#L83-L92)

**Section sources**
- [FilterContext.tsx:27-58](file://GiantsEye/contexts/FilterContext.tsx#L27-L58)
- [FilterContext.tsx:73-93](file://GiantsEye/contexts/FilterContext.tsx#L73-L93)
- [FilterContext.tsx:197-347](file://GiantsEye/contexts/FilterContext.tsx#L197-L347)
- [FilterContext.tsx:379-420](file://GiantsEye/contexts/FilterContext.tsx#L379-L420)

### State Management Patterns
- useReducer: Centralized state transitions for predictable updates.
- useContext: Access to shared state and dispatch across components.
- localStorage: Preset persistence with hydration on mount.
- useRef: Request de-duplication to avoid stale results after rapid changes.

```mermaid
classDiagram
class FilterContext {
+state : PortfolioFilterState
+dispatch(action)
+createPreset(name)
+matchCounts
+matchCountsLoading
}
class PortfolioFilterState {
+uploadedFile
+workbookId
+fileMetadata
+validationErrors
+groupBy
+groupMode
+displayMode
+budget
+moq
+purchaseDiscount
+maxConcentrationPct
+includeCategories
+includeBrands
+excludeCategories
+excludeBrands
+excludeAsins
+excludeVariationFamilies
+excludeApprovalStatuses
+brandParameters
+asinParameters
+activePreset
+savedPresets
+isLoading
+lastUpdated
}
FilterContext --> PortfolioFilterState : "manages"
```

**Diagram sources**
- [FilterContext.tsx:363-441](file://GiantsEye/contexts/FilterContext.tsx#L363-L441)
- [types.ts:259-293](file://GiantsEye/lib/types.ts#L259-L293)

**Section sources**
- [FilterContext.tsx:365-441](file://GiantsEye/contexts/FilterContext.tsx#L365-L441)
- [types.ts:259-293](file://GiantsEye/lib/types.ts#L259-L293)

### UI Component Library
Key reusable components:
- Combobox: Multi-select chips with searchable items, clear, and select-all functionality.
- FilterMultiSelect: Specialized combobox for include/exclude lists with defaults.
- FilterPanel: Collapsible sections for budget filters, grouping, include/exclude, and parameter ranges.
- ResultsPanel: Expandable cards for portfolio summaries and selectable items with nested ASIN details.
- FileUploadPanel: Drag-and-drop upload with validation and metadata display.

```mermaid
classDiagram
class Combobox {
+multiple
+items
+value
+onValueChange()
}
class FilterMultiSelect {
+items
+selected
+field
+mode
+label
+defaultSelection()
}
class FilterPanel {
+displayMode
+budget/moq/discount/concentration
+grouping/presentation
+include/exclude selectors
+parameter ranges
}
class ResultsPanel {
+filter summary
+portfolio cards
+expandable rows
}
class FileUploadPanel {
+drag/drop
+validation
+metadata display
}
FilterMultiSelect --> Combobox : "uses"
FilterPanel --> FilterMultiSelect : "composes"
ResultsPanel --> PortfolioResult : "renders"
PortfolioBuilder --> FilterPanel
PortfolioBuilder --> ResultsPanel
PortfolioBuilder --> FileUploadPanel
```

**Diagram sources**
- [combobox.tsx:16-299](file://GiantsEye/components/ui/combobox.tsx#L16-L299)
- [filter-multi-select.tsx:39-142](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L39-L142)
- [filter-panel.tsx:310-657](file://GiantsEye/components/portfolio/filter-panel.tsx#L310-L657)
- [results-panel.tsx:277-325](file://GiantsEye/components/portfolio/results-panel.tsx#L277-L325)
- [file-upload-panel.tsx:10-151](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L10-L151)

**Section sources**
- [combobox.tsx:16-299](file://GiantsEye/components/ui/combobox.tsx#L16-L299)
- [filter-multi-select.tsx:39-142](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L39-L142)
- [filter-panel.tsx:310-657](file://GiantsEye/components/portfolio/filter-panel.tsx#L310-L657)
- [results-panel.tsx:277-325](file://GiantsEye/components/portfolio/results-panel.tsx#L277-L325)
- [file-upload-panel.tsx:10-151](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L10-L151)

### Theme Provider System
- Provider Wrapper: A minimal wrapper around next-themes to supply theme-aware context.
- Global Styles: Tailwind-based CSS with oklch color tokens and dark mode variants.
- Hydration Safety: The layout suppresses hydration warnings for smoother SSR.

```mermaid
graph LR
TP["ThemeProvider (wrapper)"] --> NT["next-themes"]
L["Root Layout"] --> TP
L --> CSS["globals.css"]
CSS --> Tokens["oklch tokens<br/>light/dark variants"]
```

**Diagram sources**
- [theme-provider.tsx:6-11](file://GiantsEye/components/theme-provider.tsx#L6-L11)
- [layout.tsx:36-59](file://GiantsEye/app/layout.tsx#L36-L59)
- [globals.css:76-185](file://GiantsEye/app/globals.css#L76-L185)

**Section sources**
- [theme-provider.tsx:6-11](file://GiantsEye/components/theme-provider.tsx#L6-L11)
- [layout.tsx:36-59](file://GiantsEye/app/layout.tsx#L36-L59)
- [globals.css:76-185](file://GiantsEye/app/globals.css#L76-L185)

### Responsive Design Implementation
- Typography: Google Fonts loaded via Next/font with custom CSS variables for font families.
- Spacing and Shadows: CSS variables define spacing units and shadow scales for consistent sizing.
- Dark Mode: Full palette overrides in .dark selector for seamless theme switching.
- Component Sizing: Small, consistent sizes across inputs, chips, and buttons for compact layouts.

**Section sources**
- [layout.tsx:11-19](file://GiantsEye/app/layout.tsx#L11-L19)
- [globals.css:76-185](file://GiantsEye/app/globals.css#L76-L185)
- [utils.ts:4-6](file://GiantsEye/lib/utils.ts#L4-L6)

## Dependency Analysis
The system exhibits clean separation of concerns:
- UI depends on FilterContext and API client.
- FilterContext depends on API client and filter-request builders.
- API client depends on shared types.
- UI library components depend on shared utilities and base UI primitives.

```mermaid
graph TB
UI["UI Components"] --> CTX["FilterContext"]
UI --> API["API Client"]
CTX --> API
CTX --> FR["filter-request"]
API --> TYP["types"]
UI --> UTIL["utils"]
UI --> COMBO["ui/combobox"]
```

**Diagram sources**
- [PortfolioBuilder.tsx:3-15](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L3-L15)
- [FilterContext.tsx:13-21](file://GiantsEye/contexts/FilterContext.tsx#L13-L21)
- [api.ts:8-17](file://GiantsEye/lib/api.ts#L8-L17)
- [filter-request.ts:1-5](file://GiantsEye/lib/filter-request.ts#L1-L5)
- [types.ts:1-3](file://GiantsEye/lib/types.ts#L1-L3)
- [utils.ts:1-7](file://GiantsEye/lib/utils.ts#L1-L7)
- [combobox.tsx:1-14](file://GiantsEye/components/ui/combobox.tsx#L1-L14)

**Section sources**
- [PortfolioBuilder.tsx:3-15](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L3-L15)
- [FilterContext.tsx:13-21](file://GiantsEye/contexts/FilterContext.tsx#L13-L21)
- [api.ts:8-17](file://GiantsEye/lib/api.ts#L8-L17)
- [filter-request.ts:1-5](file://GiantsEye/lib/filter-request.ts#L1-L5)
- [types.ts:1-3](file://GiantsEye/lib/types.ts#L1-L3)
- [utils.ts:1-7](file://GiantsEye/lib/utils.ts#L1-L7)
- [combobox.tsx:1-14](file://GiantsEye/components/ui/combobox.tsx#L1-L14)

## Performance Considerations
- Debounced Preview: A 350ms debounce prevents excessive API calls while adjusting filters.
- Request Deduplication: Incremental request IDs ensure stale results do not overwrite newer ones.
- Minimal Re-renders: useReducer consolidates state updates; memoized callbacks reduce prop churn.
- Lazy Loading: Results panels and collapsible sections defer heavy rendering until expanded.
- Local Storage: Presets are persisted to avoid re-computation and improve UX on reload.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and remedies:
- API Errors: The API client throws typed errors with status and detail; surface messages to users and log details for debugging.
- Validation Errors: File upload validates extension and size; display validation messages and clear previous errors.
- Live Count Failures: On preview failures, fallback to metadata-provided totals; indicate loading state clearly.
- Theme Hydration: Suppress hydration warnings in the root layout to prevent mismatched SSR/CSS.

**Section sources**
- [api.ts:21-44](file://GiantsEye/lib/api.ts#L21-L44)
- [file-upload-panel.tsx:13-45](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L13-L45)
- [FilterContext.tsx:409-416](file://GiantsEye/contexts/FilterContext.tsx#L409-L416)
- [layout.tsx:32-32](file://GiantsEye/app/layout.tsx#L32-L32)

## Conclusion
GiantsEye’s frontend combines a robust state management model with a flexible UI component library and a strongly typed API layer. The portfolio builder workflow integrates file ingestion, real-time filtering, live previews, and export capabilities into a cohesive user experience. The theme provider and responsive design ensure consistent visuals across devices and user preferences. This architecture supports extensibility, maintainability, and scalability for future enhancements.