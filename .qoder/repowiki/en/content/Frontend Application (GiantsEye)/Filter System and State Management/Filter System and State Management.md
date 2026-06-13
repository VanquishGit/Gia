# Filter System and State Management

<cite>
**Referenced Files in This Document**
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [filter-panel.tsx](file://GiantsEye/components/portfolio/filter-panel.tsx)
- [filter-multi-select.tsx](file://GiantsEye/components/portfolio/filter-multi-select.tsx)
- [allow-block-filters.tsx](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx)
- [filter-section-gate.tsx](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx)
- [filter-request.ts](file://GiantsEye/lib/filter-request.ts)
- [types.ts](file://GiantsEye/lib/types.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [file-upload-panel.tsx](file://GiantsEye/components/portfolio/file-upload-panel.tsx)
- [results-panel.tsx](file://GiantsEye/components/portfolio/results-panel.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [README.md](file://GiantsEye/components/portfolio/filter-sections/README.md)
- [index.ts](file://GiantsEye/components/portfolio/filter-sections/index.ts)
</cite>

## Update Summary
**Changes Made**
- Updated FilterContext state management to use allowCategories/allowBrands instead of includeCategories/includeBrands
- Enhanced FilterMultiSelect component to support three-state filtering (neutral/allowed/excluded)
- Updated FilterPanel to use unified allow/block terminology
- Modified filter-sections architecture with AllowBlockFiltersSection component
- Added FilterSectionGate gating mechanism for conditional filter rendering
- Updated state persistence and preset management to reflect new allow/block paradigm
- Comprehensive modular architecture documentation for filter sections

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Modular Filter Sections Architecture](#modular-filter-sections-architecture)
7. [Dependency Analysis](#dependency-analysis)
8. [Performance Considerations](#performance-considerations)
9. [Troubleshooting Guide](#troubleshooting-guide)
10. [Conclusion](#conclusion)
11. [Appendices](#appendices)

## Introduction
This document explains the filter system and state management powering the portfolio builder. The system has undergone a major transformation from include/exclude to allow/block filtering paradigm, providing clearer user intent and more intuitive filter management. It covers the FilterContext implementation, state persistence, filter configuration patterns, the filter panel component architecture, multi-select functionality with three-state filtering, preset filter management, state synchronization, filter validation, and user preference storage. The new modular architecture introduces AllowBlockFiltersSection and FilterSectionGate components that provide better separation of concerns and conditional rendering capabilities. Practical examples demonstrate customization, state updates, and integration with the portfolio builder for both beginners and experienced developers.

## Project Structure
The filter system spans React components, a Redux-style reducer, typed APIs, and backend filtering logic:
- Context and state: FilterContext manages global filter state with allow/block semantics and exposes actions/presets.
- UI panels: FilterPanel renders controls organized into allow/block sections; FilterMultiSelect handles three-state multi-selection.
- Modular sections: AllowBlockFiltersSection provides dedicated allow/block filter controls with gating logic.
- Request builders: filter-request converts state to API requests with include/exclude backend compatibility.
- Backend: pcmEngine applies deterministic filtering rules server-side with include/exclude semantics.
- Integration: PortfolioBuilder orchestrates upload, filtering, preview/build, and results.

```mermaid
graph TB
subgraph "React UI"
FP["FilterPanel<br/>filter-panel.tsx"]
FMS["FilterMultiSelect<br/>filter-multi-select.tsx"]
ABF["AllowBlockFiltersSection<br/>allow-block-filters.tsx"]
FSG["FilterSectionGate<br/>filter-section-gate.tsx"]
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
FP --> ABF
ABF --> FMS
ABF --> FSG
FP --> FC
FMS --> FC
PB --> FC
FC --> FR
FC --> API
API --> PY
FR --> TYPES
```

**Diagram sources**
- [FilterContext.tsx:1-446](file://GiantsEye/contexts/FilterContext.tsx#L1-L446)
- [filter-panel.tsx:1-612](file://GiantsEye/components/portfolio/filter-panel.tsx#L1-L612)
- [filter-multi-select.tsx:1-280](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L1-L280)
- [allow-block-filters.tsx:1-118](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx#L1-L118)
- [filter-section-gate.tsx:1-54](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx#L1-L54)
- [filter-request.ts:1-78](file://GiantsEye/lib/filter-request.ts#L1-L78)
- [PortfolioBuilder.tsx:1-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L1-L124)
- [file-upload-panel.tsx:1-151](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L1-L151)
- [results-panel.tsx:1-325](file://GiantsEye/components/portfolio/results-panel.tsx#L1-L325)
- [api.ts:1-140](file://GiantsEye/lib/api.ts#L1-L140)
- [filtering.py:1-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L1-L252)

**Section sources**
- [FilterContext.tsx:1-446](file://GiantsEye/contexts/FilterContext.tsx#L1-L446)
- [filter-panel.tsx:1-612](file://GiantsEye/components/portfolio/filter-panel.tsx#L1-L612)
- [filter-multi-select.tsx:1-280](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L1-L280)
- [allow-block-filters.tsx:1-118](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx#L1-L118)
- [filter-section-gate.tsx:1-54](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx#L1-L54)
- [filter-request.ts:1-78](file://GiantsEye/lib/filter-request.ts#L1-L78)
- [PortfolioBuilder.tsx:1-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L1-L124)
- [file-upload-panel.tsx:1-151](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L1-L151)
- [results-panel.tsx:1-325](file://GiantsEye/components/portfolio/results-panel.tsx#L1-L325)
- [api.ts:1-140](file://GiantsEye/lib/api.ts#L1-L140)
- [filtering.py:1-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L1-L252)

## Core Components
- FilterContext: Centralized state and actions for filters with allow/block semantics, presets, live counts, and persistence.
- FilterPanel: High-level UI organizing budget, grouping, allow/block filters, and parameter ranges.
- AllowBlockFiltersSection: Dedicated section for allow/block filter controls with gating logic.
- FilterSectionGate: Conditional rendering component that shows placeholders when filters are not yet configurable.
- FilterMultiSelect: Three-state multi-select widget with chips, search, and batch operations (neutral/allowed/excluded).
- filter-request: Converts state to API requests with include/exclude backend compatibility.
- types: Shared TypeScript types for requests, responses, and filter state with allow/block fields.
- PortfolioBuilder: Integrates upload, filters, build, and results.
- file-upload-panel: Validates and parses workbooks, populating state.
- results-panel: Renders portfolio summaries and selections.
- api: Next.js proxy to pcmEngine endpoints.
- filtering.py: Backend deterministic filtering logic with include/exclude semantics.

**Section sources**
- [FilterContext.tsx:27-58](file://GiantsEye/contexts/FilterContext.tsx#L27-L58)
- [filter-panel.tsx:321-612](file://GiantsEye/components/portfolio/filter-panel.tsx#L321-L612)
- [allow-block-filters.tsx:28-118](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx#L28-L118)
- [filter-section-gate.tsx:6-54](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx#L6-L54)
- [filter-multi-select.tsx:15-35](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L15-L35)
- [filter-request.ts:22-78](file://GiantsEye/lib/filter-request.ts#L22-L78)
- [types.ts:259-294](file://GiantsEye/lib/types.ts#L259-L294)
- [PortfolioBuilder.tsx:17-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L17-L124)
- [file-upload-panel.tsx:10-151](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L10-L151)
- [results-panel.tsx:277-325](file://GiantsEye/components/portfolio/results-panel.tsx#L277-L325)
- [api.ts:83-103](file://GiantsEye/lib/api.ts#L83-L103)
- [filtering.py:27-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L27-L186)

## Architecture Overview
The filter system follows a unidirectional data flow with allow/block state management and modular section architecture:
- UI components update FilterContext via actions with allow/block semantics.
- FilterContext persists presets to localStorage and hydrates on mount.
- FilterContext triggers live preview counts via pcmEngine preview endpoint.
- filter-request converts allow/block state to include/exclude API format for backend compatibility.
- Backend filtering logic enforces deterministic include/exclude and parameter ranges.
- Modular filter sections provide better separation of concerns and conditional rendering.

```mermaid
sequenceDiagram
participant UI as "FilterPanel"
participant ABF as "AllowBlockFiltersSection"
participant FSG as "FilterSectionGate"
participant MS as "FilterMultiSelect"
participant Ctx as "FilterContext"
participant Req as "filter-request"
participant API as "api.ts"
participant BE as "pcmEngine filtering.py"
participant PB as "PortfolioBuilder"
UI->>ABF : Render allow/block sections
ABF->>FSG : Apply gating logic
FSG->>MS : Pass allow/exclude sets
MS->>Ctx : SET_SET_VALUES (allow/exclude)
Ctx->>Req : buildFiltersFromState(state)
Req->>Req : resolveIncludeList(allow, allItems)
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
- [allow-block-filters.tsx:56-110](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx#L56-L110)
- [filter-section-gate.tsx:19-36](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx#L19-L36)
- [filter-multi-select.tsx:74-102](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L74-L102)
- [filter-request.ts:22-51](file://GiantsEye/lib/filter-request.ts#L22-L51)
- [api.ts:83-103](file://GiantsEye/lib/api.ts#L83-L103)
- [filtering.py:188-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L188-L252)
- [PortfolioBuilder.tsx:23-54](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L23-L54)

## Detailed Component Analysis

### FilterContext Implementation
FilterContext defines:
- Initial state with defaults for budget, MOQ, discount, concentration, allow/block sets, parameter ranges, presets, and loading flags.
- A reducer handling actions for toggling sets, setting numeric parameters, resetting filters, saving/loading/deleting presets, and hydration.
- Persistence helpers for localStorage-backed presets.
- Live preview counts via pcmEngine preview API with debounced requests and request cancellation.
- Provider exposes state, dispatch, preset creation, and live counts to consumers.

Key patterns:
- Immutable state updates via useReducer with allow/block field names.
- lastUpdated timestamp to trigger previews efficiently.
- request deduplication via a monotonically increasing ID.
- Preset serialization/deserialization to/from localStorage with allow/block fields.

**Updated** State management now uses allowCategories/allowBrands instead of includeCategories/includeBrands, providing clearer user intent for positive filtering.

**Section sources**
- [FilterContext.tsx:27-58](file://GiantsEye/contexts/FilterContext.tsx#L27-L58)
- [FilterContext.tsx:64-71](file://GiantsEye/contexts/FilterContext.tsx#L64-L71)
- [FilterContext.tsx:197-347](file://GiantsEye/contexts/FilterContext.tsx#L197-L347)
- [FilterContext.tsx:172-191](file://GiantsEye/contexts/FilterContext.tsx#L172-L191)
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)

### State Persistence Mechanisms
- Presets are stored under a fixed localStorage key and hydrated on provider mount.
- Saving presets updates both in-memory state and persisted storage atomically.
- Deleting presets removes them from both state and storage.
- Active preset is tracked separately to enable "reset to preset" behavior.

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
- Allow sets default to empty for allow fields (empty = all allowed); exclude sets default to empty.
- Grouping and presentation modes map to backend portfolio levels and modes.
- Budget/MOQ/discount/concentration are elevated parameters controlling construction.

Validation:
- File upload validates extension and size, reporting errors to state.
- Parameter inputs guard against invalid numeric values by falling back to defaults.

**Updated** Configuration now uses allow/block terminology consistently across the UI and state management.

**Section sources**
- [FilterContext.tsx:99-111](file://GiantsEye/contexts/FilterContext.tsx#L99-L111)
- [filter-panel.tsx:321-612](file://GiantsEye/components/portfolio/filter-panel.tsx#L321-L612)
- [filter-multi-select.tsx:15-35](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L15-L35)
- [file-upload-panel.tsx:13-45](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L13-L45)
- [filter-panel.tsx:210-274](file://GiantsEye/components/portfolio/filter-panel.tsx#L210-L274)

### Filter Panel Component Architecture
FilterPanel organizes controls into collapsible sections:
- Toolbar: Reset, Save Preset dialog, Preset selector, live counts indicator.
- Display mode toggle.
- Budget filters: budget, MOQ, discount rate, max concentration.
- Grouping & presentation: portfolio level and presentation mode.
- Allow/Block filters: categories, brands, ASINs, variation families, approval statuses.
- Parameter ranges: categorized by heuristic and rendered as numeric inputs.

Each control dispatches actions to update state, triggering previews and re-renders.

**Updated** FilterPanel now uses AllowBlockFiltersSection component with unified allow/block terminology and integrates with FilterSectionGate for conditional rendering.

**Section sources**
- [filter-panel.tsx:321-612](file://GiantsEye/components/portfolio/filter-panel.tsx#L321-L612)

### Allow/Block Filters Section
AllowBlockFiltersSection provides dedicated controls for allow/block filtering:
- Categories: FilterMultiSelect with allowCategories/excludeCategories sets.
- Brands: FilterMultiSelect with allowBrands/excludeBrands sets.
- ASINs: FilterMultiSelect with excludeAsins only (no allow list).
- Variation Families: FilterMultiSelect with excludeVariationFamilies only.
- Approval Status: FilterMultiSelect with excludeApprovalStatuses only.

The section is gated behind Grouping & Presentation configuration to prevent premature interaction.

**New** Component specifically designed for the allow/block filtering paradigm with integrated gating logic.

**Section sources**
- [allow-block-filters.tsx:28-118](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx#L28-L118)

### FilterSectionGate Component
FilterSectionGate provides conditional rendering for filter sections:
- Shows placeholder content with lock icon and explanatory message when not configured.
- Returns children when isConfigured is true.
- Includes MetricsSectionGate variant for parameter metrics with shorter placeholder text.
- Prevents user interaction with filters that depend on prerequisite settings.

**New** Component that encapsulates gating logic for better separation of concerns.

**Section sources**
- [filter-section-gate.tsx:6-54](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx#L6-L54)

### Multi-Select Functionality
FilterMultiSelect wraps a combobox with chips and supports three states:
- Displays selected items as removable chips with a summary.
- Provides "Allow All", "Reset", and "Exclude All" actions.
- Uses three-state logic: neutral → allowed → excluded → neutral.
- Supports allow/exclude sets for categories/brands, exclude-only for ASINs/variation families/approval statuses.
- Dispatches SET_SET_VALUES to update the corresponding sets in state.

Integration:
- Items come from workbook option_fields.
- Mode determines whether allow/exclude semantics apply.

**Updated** Enhanced to support three-state filtering with clear visual indicators for each state.

**Section sources**
- [filter-multi-select.tsx:15-35](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L15-L35)
- [filter-multi-select.tsx:66-102](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L66-L102)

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

## Modular Filter Sections Architecture

The filter system now employs a modular architecture that promotes separation of concerns and easy extensibility:

### Architecture Principles
- **Modular**: Each filter section is in its own file
- **Composable**: Sections can be easily combined in the FilterPanel
- **Extensible**: Adding new filter sections is straightforward
- **AI-friendly**: Clear patterns and conventions

### Component Structure
The filter-sections directory contains:
- `allow-block-filters.tsx`: Complete filter section for allow/block filters
- `filter-section-gate.tsx`: Shared gating logic for conditional rendering
- `index.ts`: Exports all components for easy import
- `README.md`: Comprehensive documentation for the modular architecture

### Gating Mechanism
FilterSectionGate provides two variants:
- Standard FilterSectionGate: Shows detailed placeholder with lock icon
- MetricsSectionGate: Simplified gate for parameter metrics with shorter message

Both components prevent user interaction until prerequisite configuration is complete.

### Adding New Filter Sections
The architecture supports easy extension through a clear pattern:
1. Create a new file in `filter-sections/your-section-filters.tsx`
2. Export a component that accepts FilterSection and isConfigured props
3. Import and use in filter-panel.tsx
4. Update the index.ts export list

**Section sources**
- [README.md:1-127](file://GiantsEye/components/portfolio/filter-sections/README.md#L1-L127)
- [index.ts:1-14](file://GiantsEye/components/portfolio/filter-sections/index.ts#L1-L14)
- [filter-section-gate.tsx:19-54](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx#L19-L54)
- [allow-block-filters.tsx:28-118](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx#L28-L118)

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
class AllowBlockFiltersSection {
+renders allow/block controls
+uses FilterMultiSelect
+uses FilterSectionGate
}
class FilterSectionGate {
+conditional rendering
+shows placeholders
}
class FilterMultiSelect {
+items : string[]
+allowed : Set<string>
+excluded : Set<string>
+field : SetField
+mode : "allow"|"exclude"
+threeStateToggle()
}
class FilterRequest {
+buildFiltersFromState(state) : PortfolioFilterSet
+buildPreviewRequest(state) : PreviewRequest
+resolveIncludeList(allowed, allItems) : string[]|null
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
FilterPanel --> AllowBlockFiltersSection : "uses"
AllowBlockFiltersSection --> FilterMultiSelect : "uses"
AllowBlockFiltersSection --> FilterSectionGate : "uses"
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
- [FilterContext.tsx:353-446](file://GiantsEye/contexts/FilterContext.tsx#L353-L446)
- [filter-panel.tsx:321-612](file://GiantsEye/components/portfolio/filter-panel.tsx#L321-L612)
- [allow-block-filters.tsx:28-118](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx#L28-L118)
- [filter-section-gate.tsx:6-54](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx#L6-L54)
- [filter-multi-select.tsx:15-35](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L15-L35)
- [filter-request.ts:22-78](file://GiantsEye/lib/filter-request.ts#L22-L78)
- [types.ts:259-294](file://GiantsEye/lib/types.ts#L259-L294)
- [PortfolioBuilder.tsx:17-124](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L17-L124)
- [file-upload-panel.tsx:10-151](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L10-L151)
- [results-panel.tsx:277-325](file://GiantsEye/components/portfolio/results-panel.tsx#L277-L325)
- [api.ts:83-103](file://GiantsEye/lib/api.ts#L83-L103)
- [filtering.py:27-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L27-L186)

**Section sources**
- [FilterContext.tsx:353-446](file://GiantsEye/contexts/FilterContext.tsx#L353-L446)
- [filter-request.ts:22-78](file://GiantsEye/lib/filter-request.ts#L22-L78)
- [types.ts:259-294](file://GiantsEye/lib/types.ts#L259-L294)
- [api.ts:83-103](file://GiantsEye/lib/api.ts#L83-L103)
- [filtering.py:27-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L27-L186)

## Performance Considerations
- Debounce preview requests: A 350ms delay reduces network churn while typing parameter ranges.
- Request deduplication: Monotonic request IDs cancel stale previews.
- Efficient include list resolution: resolveIncludeList returns null when all items are allowed, minimizing payload size.
- Minimal re-renders: useReducer ensures immutable updates; only affected components subscribe via context.
- Local storage: Presets are batch-loaded on mount to avoid repeated writes.
- Three-state optimization: FilterMultiSelect efficiently tracks neutral/allowed/excluded states without redundant computations.
- Lazy loading: FilterMultiSelect implements virtual scrolling for large option lists.
- Conditional rendering: FilterSectionGate prevents unnecessary computation when filters are not yet configurable.

## Troubleshooting Guide
Common issues and remedies:
- No options available in multi-select: Ensure workbook parsing succeeded and option_fields are populated.
- Live counts not updating: Verify workbookId is present and lastUpdated changes trigger previews.
- Preset not persisting: Confirm localStorage availability and that SAVE_PRESET updates both state and storage.
- Build fails: Check validation errors from file upload and API error messages; review backend rejection reasons.
- Parameter ranges ignored: Ensure ranges differ from defaults; otherwise they are omitted from filters.
- Allow/block confusion: Remember that empty allow sets mean "all allowed" while non-empty sets specify subsets.
- Filters not appearing: Check that Grouping & Presentation is configured before allow/block filters become available.
- Gating issues: Verify FilterSectionGate is properly wrapping filter sections that depend on configuration.

**Section sources**
- [file-upload-panel.tsx:13-45](file://GiantsEye/components/portfolio/file-upload-panel.tsx#L13-L45)
- [FilterContext.tsx:387-420](file://GiantsEye/contexts/FilterContext.tsx#L387-L420)
- [FilterContext.tsx:311-321](file://GiantsEye/contexts/FilterContext.tsx#L311-L321)
- [api.ts:21-44](file://GiantsEye/lib/api.ts#L21-L44)
- [filtering.py:188-252](file://pcmEngine/src/pcm_engine/core/filtering.py#L188-L252)
- [filter-section-gate.tsx:19-36](file://GiantsEye/components/portfolio/filter-sections/filter-section-gate.tsx#L19-L36)

## Conclusion
The filter system combines a robust React context with deterministic backend filtering to deliver a responsive, customizable portfolio builder. The major transformation to allow/block filtering paradigm provides clearer user intent and more intuitive filter management while maintaining backward compatibility with include/exclude backend semantics. The new modular architecture with AllowBlockFiltersSection and FilterSectionGate components enhances maintainability and extensibility. Developers can extend parameter ranges, presets, and allow/block logic while maintaining predictable performance and user experience. The gating mechanism ensures proper configuration sequencing, preventing user confusion. Beginners can leverage presets and defaults; advanced users can fine-tune numeric constraints and integrate with the backend pipeline using the new allow/block terminology. The modular design makes it straightforward to add new filter sections and maintain clean separation of concerns.

## Appendices

### Practical Examples

- Customize allow/block sets
  - Use FilterMultiSelect to select categories/brands (allow) or exclude ASINs/variation families/approval statuses (block).
  - Toggle sets via three-state logic: neutral → allowed → excluded → neutral.
  - Use "Allow All" for categories/brands or "Exclude All" for block-only filters.

- Adjust budget and construction parameters
  - Modify budget, MOQ, discount rate, and max concentration to influence portfolio construction.

- Create and manage presets
  - Save current configuration as a preset; load or delete presets; reset to active preset.
  - Presets automatically use allow/block fields for consistency.

- Integrate with portfolio builder
  - Build portfolio using current state; export results as XLSX; observe live counts during editing.

- Backend filtering behavior
  - Hard exclusions take precedence; parameter ranges enforce numeric bounds; allow_missing controls strictness.
  - Backend receives include/exclude format while frontend uses allow/block state internally.

- Add new filter sections
  - Create a new file in filter-sections/ directory following the established pattern.
  - Implement the section component with proper gating logic.
  - Export from index.ts and import in filter-panel.tsx.

**Section sources**
- [filter-multi-select.tsx:66-102](file://GiantsEye/components/portfolio/filter-multi-select.tsx#L66-L102)
- [allow-block-filters.tsx:56-110](file://GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx#L56-L110)
- [filter-panel.tsx:378-441](file://GiantsEye/components/portfolio/filter-panel.tsx#L378-L441)
- [filter-panel.tsx:71-122](file://GiantsEye/components/portfolio/filter-panel.tsx#L71-L122)
- [PortfolioBuilder.tsx:23-73](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx#L23-L73)
- [filtering.py:70-186](file://pcmEngine/src/pcm_engine/core/filtering.py#L70-L186)
- [README.md:49-110](file://GiantsEye/components/portfolio/filter-sections/README.md#L49-L110)