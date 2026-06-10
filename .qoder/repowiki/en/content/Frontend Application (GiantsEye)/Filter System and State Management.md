# Filter System and State Management

<cite>
**Referenced Files in This Document**
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [filter-multi-select.tsx](file://GiantsEye/components/portfolio/filter-multi-select.tsx)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [types.ts](file://GiantsEye/lib/types.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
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
10. [Appendices](#appendices)

## Introduction
This document explains the filter system and state management powering the portfolio builder. It covers the FilterContext implementation, state persistence, filter configuration patterns, the filter panel component architecture, multi-select functionality, preset filter management, state synchronization, filter validation, and user preference storage. Practical examples demonstrate customization, state updates, and integration with the portfolio builder for both beginners and experienced developers.

## Project Structure
The filter system spans React components, a Redux-style reducer, typed APIs, and backend filtering logic:
- Context and state: FilterContext manages global filter state and exposes actions/presets.
- UI panels: FilterPanel renders controls; FilterMultiSelect handles multi-selection.
- Request builders: filter-request converts state to API requests.
- Backend: pcmEngine applies deterministic filtering rules server-side.
- Integration: PortfolioBuilder orchestrates upload, filtering, preview/build, and results.

```mermaid
graph TB
subgraph "React UI"
FP["FilterPanel<br/>filter-panel.tsx"]
FMS["FilterMultiSelect<br/>filter-multi-select.tsx"]
FUP["FileUploadPanel<br/>file-upload-panel.tsx"]
RP["ResultsPanel<br/>results-panel.tsx"]
PB["PortfolioBuilder<br/>PortfolioBuilder.tsx"]
end
subgraph "State Layer"
FC["FilterContext<br/>FilterContext.tsx"]
FR["filter-request<br/>filter-request.ts"]
end
subgraph "API Layer"
API["api.ts"]
TYPES["types.ts"]
end
subgraph "Backend Engine"
PY["filtering.py"]
end
PB --> FP
PB --> FUP
PB --> RP
FP --> FMS
FP --> FC
FMS --> FC
PB --> FC
FC --> FR
FC --> API
API --> PY
FR --> TYPES
```

**Diagram sources**
- [FilterContext.tsx:1-444](file://GiantsEye/contexts/FilterContext.tsx#L1-L444)
- [filter-panel.tsx:1-657](file://GiantsEye/components/portfolio/filter-panel.tsx#L1-L657)
- [filter-multi-select.tsx:1-142](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L1-L142)
- [filter-request.ts:1-74](file://GiantsEye/lib/filter-request.ts#L1-L74)
- [PortfolioBuilder.tsx:1-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L1-L124)
- [file-upload-panel.tsx:1-151](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L1-L151)
- [results-panel.tsx:1-325](file://GiantsEye/components/portfolio/results-panel.tsx#L1-L325)
- [api.ts:1-140](file://GiantsEye/lib/api.ts#L1-L140)
- [filtering.py:1-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L1-L252)

**Section sources**
- [FilterContext.tsx:1-444](file://GiantsEye/contexts/FilterContext.tsx#L1-L444)
- [filter-panel.tsx:1-657](file://GiantsEye/components/portfolio/filter-panel.tsx#L1-L657)
- [filter-multi-select.tsx:1-142](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L1-L142)
- [filter-request.ts:1-74](file://GiantsEye/lib/filter-request.ts#L1-L74)
- [PortfolioBuilder.tsx:1-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L1-L124)
- [file-upload-panel.tsx:1-151](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L1-L151)
- [results-panel.tsx:1-325](file://GiantsEye/components/portfolio/results-panel.tsx#L1-L325)
- [api.ts:1-140](file://GiantsEye/lib/api.ts#L1-L140)
- [filtering.py:1-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L1-L252)

## Core Components
- FilterContext: Centralized state and actions for filters, presets, live counts, and persistence.
- FilterPanel: High-level UI organizing budget, grouping, include/exclude, and parameter ranges.
- FilterMultiSelect: Multi-select widget with chips, search, and batch operations.
- filter-request: Converts state to API requests and resolves include lists.
- types: Shared TypeScript types for requests, responses, and filter state.
- PortfolioBuilder: Integrates upload, filters, build, and results.
- file-upload-panel: Validates and parses workbooks, populating state.
- results-panel: Renders portfolio summaries and selections.
- api: Next.js proxy to pcmEngine endpoints.
- filtering.py: Backend deterministic filtering logic.

**Section sources**
- [FilterContext.tsx:27-58](file://GiantsEye/contexts/FilterContext.tsx#L27-L58)
- [filter-panel.tsx:310-657](file://GiantsEye/components/portfolio/filter-panel.tsx#L310-L657)
- [filter-multi-select.tsx:19-45](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L19-L45)
- [filter-request.ts:19-74](file://GiantsEye/lib/filter-request.ts#L19-L74)
- [types.ts:259-294](file://GiantsEye/lib/types.ts#L259-L294)
- [PortfolioBuilder.tsx:17-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L17-L124)
- [file-upload-panel.tsx:10-151](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L10-L151)
- [results-panel.tsx:277-325](file://GiantsEye/components/portfolio/results-panel.tsx#L277-L325)
- [api.ts:83-103](file://GiantsEye/lib/api.ts#L83-L103)
- [filtering.py:27-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L27-L186)

## Architecture Overview
The filter system follows a unidirectional data flow:
- UI components update FilterContext via actions.
- FilterContext persists presets to localStorage and hydrates on mount.
- FilterContext triggers live preview counts via pcmEngine preview endpoint.
- PortfolioBuilder builds requests from state and calls backend APIs.
- Backend filtering logic enforces deterministic include/exclude and parameter ranges.

```mermaid
sequenceDiagram
participant UI as "FilterPanel"
participant MS as "FilterMultiSelect"
participant Ctx as "FilterContext"
participant Req as "filter-request"
participant API as "api.ts"
participant BE as "pcmEngine filtering.py"
participant PB as "PortfolioBuilder"
UI->>Ctx : Dispatch actions (SET_* / SAVE_PRESET / LOAD_PRESET)
MS->>Ctx : SET_SET_VALUES
Ctx->>Req : buildFiltersFromState(state)
Ctx->>API : previewPortfolio(buildPreviewRequest(state))
API->>BE : POST /portfolios/preview
BE-->>API : PreviewResponse
API-->>Ctx : PreviewResponse
Ctx-->>UI : matchCounts, matchCountsLoading
PB->>Ctx : Read state
PB->>Req : buildFiltersFromState(state)
PB->>API : buildPortfolio(BuildRequest)
API->>BE : POST /portfolios/build
BE-->>API : BuildResponse
API-->>PB : BuildResponse
PB-->>UI : ResultsPanel(results)
```

**Diagram sources**
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)
- [filter-request.ts:49-74](file://GiantsEye/lib/filter-request.ts#L49-L74)
- [api.ts:83-103](file://GiantsEye/lib/api.ts#L83-L103)
- [filtering.py:188-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L188-L252)
- [PortfolioBuilder.tsx:23-54](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L23-L54)

## Detailed Component Analysis

### FilterContext Implementation
FilterContext defines:
- Initial state with defaults for budget, MOQ, discount, concentration, include/exclude sets, parameter ranges, presets, and loading flags.
- A reducer handling actions for toggling sets, setting numeric parameters, resetting filters, saving/loading/deleting presets, and hydration.
- Persistence helpers for localStorage-backed presets.
- Live preview counts via pcmEngine preview API with debounced requests and request cancellation.
- Provider exposes state, dispatch, preset creation, and live counts to consumers.

Key patterns:
- Immutable state updates via useReducer.
- lastUpdated timestamp to trigger previews efficiently.
- request deduplication via a monotonically increasing ID.
- Preset serialization/deserialization to/from localStorage.

**Section sources**
- [FilterContext.tsx:27-58](file://GiantsEye/contexts/FilterContext.tsx#L27-L58)
- [FilterContext.tsx:73-93](file://GiantsEye/contexts/FilterContext.tsx#L73-L93)
- [FilterContext.tsx:197-347](file://GiantsEye/contexts/FilterContext.tsx#L197-L347)
- [FilterContext.tsx:172-191](file://GiantsEye/contexts/FilterContext.tsx#L172-L191)
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)

### State Persistence Mechanisms
- Presets are stored under a fixed localStorage key and hydrated on provider mount.
- Saving presets updates both in-memory state and persisted storage atomically.
- Deleting presets removes them from both state and storage.
- Active preset is tracked separately to enable “reset to preset” behavior.

Best practices:
- Always update both in-memory and persisted state together.
- Use deterministic IDs and timestamps for ordering and freshness.
- Gracefully handle storage errors (no-op on failure).

**Section sources**
- [FilterContext.tsx:172-191](file://GiantsEye/contexts/FilterContext.tsx#L172-L191)
- [FilterContext.tsx:311-321](file://GiantsEye/contexts/FilterContext.tsx#L311-L321)
- [FilterContext.tsx:326-342](file://GiantsEye/contexts/FilterContext.tsx#L326-L342)

### Filter Configuration Patterns
- Numeric parameter ranges are derived from workbook metadata and grouped heuristically by label keywords.
- Include sets default to “all” for include fields; exclude sets default to empty.
- Grouping and presentation modes map to backend portfolio levels and modes.
- Budget/MOQ/discount/concentration are elevated parameters controlling construction.

Validation:
- File upload validates extension and size, reporting errors to state.
- Parameter inputs guard against invalid numeric values by falling back to defaults.

**Section sources**
- [FilterContext.tsx:99-111](file://GiantsEye/contexts/FilterContext.tsx#L99-L111)
- [filter-panel.tsx:315-318](file://GiantsEye/components/portfolio/filter-panel.tsx#L315-L318)
- [filter-multi-select.tsx:32-37](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L32-L37)
- [file-upload-panel.tsx:13-45](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L13-L45)
- [filter-panel.tsx:210-274](file://GiantsEye/components/portfolio/filter-panel.tsx#L210-L274)

### Filter Panel Component Architecture
FilterPanel organizes controls into collapsible sections:
- Toolbar: Reset, Save Preset dialog, Preset selector, live counts indicator.
- Display mode toggle.
- Budget filters: budget, MOQ, discount rate, max concentration.
- Grouping & presentation: portfolio level and presentation mode.
- Include/Exclude filters: categories, brands, ASINs, variation families, approval statuses.
- Parameter ranges: categorized by heuristic and rendered as numeric inputs.

Each control dispatches actions to update state, triggering previews and re-renders.

**Section sources**
- [filter-panel.tsx:310-657](file://GiantsEye/components/portfolio/filter-panel.tsx#L310-L657)

### Multi-Select Functionality
FilterMultiSelect wraps a combobox with chips:
- Displays selected items as removable chips with a summary.
- Provides “Select all”, “Unselect all”, and “Clear” actions.
- Uses defaultIncludeSet for include fields to initialize with all options.
- Dispatches SET_SET_VALUES to update the corresponding set in state.

Integration:
- Items come from workbook option_fields.
- Mode determines whether include or exclude semantics apply.

**Section sources**
- [filter-multi-select.tsx:19-45](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L19-L45)
- [filter-multi-select.tsx:67-140](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L67-L140)

### Preset Filter Management
- SavePresetDialog creates a preset from current state and saves it.
- PresetSelector loads or clears active presets.
- DELETE_PRESET removes from both state and storage.
- RESET_FILTERS restores either the active preset or defaults while preserving file context.

Persistence:
- Presets are serialized to localStorage and hydrated on mount.

**Section sources**
- [filter-panel.tsx:71-122](file://GiantsEye/components/portfolio/filter-panel.tsx#L71-L122)
- [filter-panel.tsx:124-166](file://GiantsEye/components/portfolio/filter-panel.tsx#L124-L166)
- [FilterContext.tsx:311-342](file://GiantsEye/contexts/FilterContext.tsx#L311-L342)

### State Synchronization
- lastUpdated timestamp drives preview debounce and ensures only the latest request is processed.
- previewRequestId prevents race conditions when switching filters rapidly.
- matchCountsLoading indicates when live counts are pending.
- File upload, parsing, and metadata populate state to enable filter controls.

**Section sources**
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)
- [file-upload-panel.tsx:13-45](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L13-L45)

### Filter Validation
- Frontend validation for file type and size.
- Backend validation enforced by pcmEngine filtering logic:
  - Deterministic order of hard exclusions.
  - Parameter range enforcement with explicit rejection reasons.
  - Allow missing behavior configurable per parameter.

**Section sources**
- [file-upload-panel.tsx:13-45](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L13-L45)
- [filtering.py:70-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L186)
- [filtering.py:188-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L188-L252)

### User Preference Storage
- Presets are stored in localStorage keyed by a constant identifier.
- Hydration occurs on provider mount to restore previous sessions.
- Errors during storage are handled gracefully.

**Section sources**
- [FilterContext.tsx:172-191](file://GiantsEye/contexts/FilterContext.tsx#L172-L191)
- [FilterContext.tsx:379-385](file://GiantsEye/contexts/FilterContext.tsx#L379-L385)

### Integration with Portfolio Builder
- PortfolioBuilder reads state and constructs BuildRequest/PreviewRequest.
- Calls buildPortfolio or exportPortfolio via api.ts.
- ResultsPanel displays filter summaries and portfolio selections.

**Section sources**
- [PortfolioBuilder.tsx:17-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L17-L124)
- [results-panel.tsx:277-325](file://GiantsEye/components/portfolio/results-panel.tsx#L277-L325)
- [api.ts:83-103](file://GiantsEye/lib/api.ts#L83-L103)

## Dependency Analysis
```mermaid
classDiagram
class FilterContext {
+state : PortfolioFilterState
+dispatch(action)
+createPreset(name) : FilterPreset
+matchCounts
+matchCountsLoading : boolean
}
class FilterPanel {
+renders controls
+dispatches actions
}
class FilterMultiSelect {
+items : string[]
+selected : Set<string>
+field : SetField
+mode : "include"|"exclude"
+defaultSelection()
}
class FilterRequest {
+buildFiltersFromState(state) : PortfolioFilterSet
+buildPreviewRequest(state) : PreviewRequest
+resolveIncludeList(selected, allItems) : string[]|null
}
class Types {
+PortfolioFilterState
+FilterPreset
+PortfolioFilterSet
+PreviewRequest
}
class PortfolioBuilder {
+reads state
+builds requests
+calls api
}
class FileUploadPanel {
+validates file
+parses workbook
+updates state
}
class ResultsPanel {
+renders summaries
+renders selections
}
class Api {
+previewPortfolio(req)
+buildPortfolio(req)
+exportPortfolio(req)
}
class FilteringPy {
+apply_hard_exclusions(products, exclusions)
+apply_parameter_filters(products, ranges, allow_missing)
}
FilterPanel --> FilterContext : "uses"
FilterMultiSelect --> FilterContext : "uses"
FilterContext --> FilterRequest : "uses"
FilterContext --> Api : "uses"
PortfolioBuilder --> FilterContext : "reads"
PortfolioBuilder --> FilterRequest : "uses"
PortfolioBuilder --> Api : "uses"
FileUploadPanel --> FilterContext : "updates"
ResultsPanel --> PortfolioBuilder : "displays"
Api --> FilteringPy : "calls"
FilterRequest --> Types : "uses"
FilterContext --> Types : "uses"
```

**Diagram sources**
- [FilterContext.tsx:353-444](file://GiantsEye/contexts/FilterContext.tsx#L353-L444)
- [filter-panel.tsx:310-657](file://GiantsEye/components/portfolio/filter-panel.tsx#L310-L657)
- [filter-multi-select.tsx:19-45](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L19-L45)
- [filter-request.ts:19-74](file://GiantsEye/lib/filter-request.ts#L19-L74)
- [types.ts:259-294](file://GiantsEye/lib/types.ts#L259-L294)
- [PortfolioBuilder.tsx:17-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L17-L124)
- [file-upload-panel.tsx:10-151](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L10-L151)
- [results-panel.tsx:277-325](file://GiantsEye/components/portfolio/results-panel.tsx#L277-L325)
- [api.ts:83-103](file://GiantsEye/lib/api.ts#L83-L103)
- [filtering.py:27-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L27-L186)

**Section sources**
- [FilterContext.tsx:353-444](file://GiantsEye/contexts/FilterContext.tsx#L353-L444)
- [filter-request.ts:19-74](file://GiantsEye/lib/filter-request.ts#L19-L74)
- [types.ts:259-294](file://GiantsEye/lib/types.ts#L259-L294)
- [api.ts:83-103](file://GiantsEye/lib/api.ts#L83-L103)
- [filtering.py:27-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L27-L186)

## Performance Considerations
- Debounce preview requests: A 350ms delay reduces network churn while typing parameter ranges.
- Request deduplication: Monotonic request IDs cancel stale previews.
- Efficient include list resolution: resolveIncludeList returns null when all items are included, minimizing payload size.
- Minimal re-renders: useReducer ensures immutable updates; only affected components subscribe via context.
- Local storage: Presets are batch-loaded on mount to avoid repeated writes.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and remedies:
- No options available in multi-select: Ensure workbook parsing succeeded and option_fields are populated.
- Live counts not updating: Verify workbookId is present and lastUpdated changes trigger previews.
- Preset not persisting: Confirm localStorage availability and that SAVE_PRESET updates both state and storage.
- Build fails: Check validation errors from file upload and API error messages; review backend rejection reasons.
- Parameter ranges ignored: Ensure ranges differ from defaults; otherwise they are omitted from filters.

**Section sources**
- [file-upload-panel.tsx:13-45](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L13-L45)
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)
- [FilterContext.tsx:311-321](file://GiantsEye/contexts/FilterContext.tsx#L311-L321)
- [api.ts:21-44](file://GiantsEye/lib/api.ts#L21-L44)
- [filtering.py:188-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L188-L252)

## Conclusion
The filter system combines a robust React context with deterministic backend filtering to deliver a responsive, customizable portfolio builder. Developers can extend parameter ranges, presets, and include/exclude logic while maintaining predictable performance and user experience. Beginners can leverage presets and defaults; advanced users can fine-tune numeric constraints and integrate with the backend pipeline.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Practical Examples

- Customize include/exclude sets
  - Use FilterMultiSelect to select categories/brands or exclude ASINs/variation families.
  - Toggle sets via TOGGLE_SET_ITEM or batch operations (Select all/Unselect all/Clear).

- Adjust budget and construction parameters
  - Modify budget, MOQ, discount rate, and max concentration to influence portfolio construction.

- Create and manage presets
  - Save current configuration as a preset; load or delete presets; reset to active preset.

- Integrate with portfolio builder
  - Build portfolio using current state; export results as XLSX; observe live counts during editing.

- Backend filtering behavior
  - Hard exclusions take precedence; parameter ranges enforce numeric bounds; allow_missing controls strictness.

**Section sources**
- [filter-multi-select.tsx:67-140](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L67-L140)
- [filter-panel.tsx:378-441](file://GiantsEye/components/portfolio/filter-panel.tsx#L378-L441)
- [filter-panel.tsx:71-122](file://GiantsEye/components/portfolio/filter-panel.tsx#L71-L122)
- [PortfolioBuilder.tsx:23-73](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L23-L73)
- [filtering.py:70-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L186)