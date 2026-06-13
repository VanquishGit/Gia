# V2 Filter Schema Implementation

## Phase A: Backend - Typed Filter Definitions and Filter Engine

### Task A1: Define V2 filter type schemas
**File:** `pcmEngine/src/pcm_engine/schemas/filters_v2.py` (new)

Create typed Pydantic models for all 7 filter types and the 3 filter dictionaries:

- `RangeFilter` (min/max float, both nullable) - reused from existing
- `BooleanTriStateFilter` (value: bool | None, tri-state enum)
- `MultiSelectFilter` (allowed: set[str], excluded: set[str])
- `EnumFilter` (value: str | None)
- `TextSearchFilter` (query: str | None) - already exists
- `SerializedParameterFilter` - unified wire format with field_id, min, max, allowed, excluded, value

Define `AsinFilterSet` (67 fields across 9 groups), `BrandFilterSet` (19 fields across 3 groups), `CategoryFilterSet` (25 fields across 6 groups). Each field maps to one of the typed filter models.

Update `PortfolioFilterSet` to include the v2 typed dictionaries alongside the existing v1 fields for backward compatibility.

### Task A2: Implement 7 filter type predicates in core engine
**File:** `pcmEngine/src/pcm_engine/core/filtering.py` (extend)

Add new predicate functions:
- `apply_boolean_tristate_filters()` - handles include/any/exclude semantics
- `apply_multiselect_filters()` - handles allowed/excluded set logic with mutual exclusivity
- `apply_enum_filters()` - single-select enum matching
- `apply_text_search_filters()` - debounced text matching (contains/exact)
- `apply_v2_filters()` - master function that applies all typed filters from a `SerializedParameterFilter` list

Keep existing `apply_hard_exclusions()` and `apply_parameter_filters()` for backward compat.

### Task A3: Implement 3-tier cascade in portfolio engine
**File:** `pcmEngine/src/pcm_engine/services/portfolio_engine.py` (modify)

Update `_translate_filters()` to:
1. Parse `asin_filters`, `brand_filters`, `category_filters` from the v2 schema
2. Convert each into the unified `SerializedParameterFilter` format
3. Apply cascade: category_filters -> brand_filters -> asin_filters

Update `_build_result_for_universe()` to execute the 3-tier cascade before greedy selection.

### Task A4: Add `/parameter_ranges` endpoint
**File:** `pcmEngine/src/pcm_engine/api/routes_portfolios.py` (extend) or new `routes_filters.py`

Add endpoints:
- `GET /workbooks/{workbook_id}/parameter-ranges` - returns per-field statistics (min, max, p5, p25, p50, p75, p95, mean, stddev) for numeric fields and options lists for enum/multi-select fields
- `GET /workbooks/{workbook_id}/filter-options/{field_id}` - returns distinct values for a specific field (paginated)

Extend `metadata_builder.py` to compute p25, p75 (currently missing) and to build option lists from product data.

### Task A5: Backend tests
**File:** `pcmEngine/tests/test_phase4_filtering.py` (extend)

Add tests for:
- Each of the 7 filter types: boundary, null, missing-field cases
- BooleanTriState: all 9 combinations
- MultiSelect: allowed/excluded/mutual-exclusivity
- Cascade: category exclusion propagates, combined filters
- Property-based: monotonicity, idempotence, immutability

---

## Phase B: Frontend - Filter Metadata Registry and Types

### Task B1: Update TypeScript types for V2 schema
**File:** `GiantsEye/lib/types.ts`

Add:
- `FilterType` enum: `"range_numeric" | "range_currency" | "range_percentage" | "range_score" | "boolean_tristate" | "multiselect" | "enum_select" | "text_search"`
- `FilterFieldDefinition` interface: field_id, label, type, domain, defaultMin, defaultMax, group, tooltip, uiControl
- `SerializedParameterFilter` interface matching backend wire format
- Update `PortfolioFilterSet` with `asin_filters`, `brand_filters`, `category_filters` as `SerializedParameterFilter[]`
- Update `PortfolioFilterState` with `brandFilters`, `categoryFilters` parameter arrays
- Update `FilterPreset` with brand/category filter state
- Bump schema version to 2

### Task B2: Build complete 111-field filter metadata registry
**File:** `GiantsEye/lib/filter-metadata.ts` (rewrite)

Replace the current ad-hoc registry with the full 111-field `FILTER_METADATA` dictionary from V2 spec sections 4-6. Each entry includes: field_id, label, type, domain, defaultMin/defaultMax, group, tooltip, uiControl.

Organize by:
- ASIN filters (9 groups, 67 fields)
- Brand filters (3 groups, 19 fields)  
- Category filters (6 groups, 25 fields)

Export helper functions: `getAsinFilterGroups()`, `getBrandFilterGroups()`, `getCategoryFilterGroups()` that return grouped field definitions.

### Task B3: Update API client
**File:** `GiantsEye/lib/api.ts`

Add:
- `fetchParameterRanges(workbookId)` -> GET `/workbooks/{id}/parameter-ranges`
- `fetchFilterOptions(workbookId, fieldId, search?, page?)` -> GET `/workbooks/{id}/filter-options/{fieldId}`

### Task B4: Update filter request serialization
**File:** `GiantsEye/lib/filter-request.ts`

Update `buildFiltersFromState()` to serialize the full v2 filter payload:
- Convert `brandParameters` and `categoryFilters` to `SerializedParameterFilter[]`
- Include `asin_filters`, `brand_filters`, `category_filters` in the request
- Bump `schema_version` to `"2.0"`

---

## Phase C: Frontend - Filter Components and UI

### Task C1: Create reusable filter input components
**Files:** New components in `GiantsEye/components/ui/` or `GiantsEye/components/portfolio/`

Create 10 UI control types per V2 spec section 7:
1. `gradient-slider.tsx` - dual-thumb with red/yellow/green gradient for [0,1] scores
2. `range-slider-input.tsx` - standard dual-thumb for numeric ranges (wraps existing slider.tsx)
3. `currency-slider-input.tsx` - slider with pound prefix inputs
4. `pct-slider-input.tsx` - slider bounded [0,100] with % suffix
5. `range-input.tsx` - paired min/max text inputs (no slider)
6. `currency-input.tsx` - text input with pound prefix
7. `tri-toggle.tsx` - Include/Any/Exclude 3-state button group
8. `allow-block-list.tsx` - searchable paginated list with per-item allow/neutral/exclude (evolve from existing filter-multi-select.tsx)
9. `enum-select.tsx` - segmented button group for enum values
10. `search-input.tsx` - debounced text input with clear button

Also create `percentile-buttons.tsx` - quick-set buttons (p5, p25, p50, p75, p95)

### Task C2: Create filter section components
**Files:** New files in `GiantsEye/components/portfolio/filter-sections/`

Create one component per filter group (from V2 spec):
- `scoring-filters.tsx` - 9 ASIN scoring fields
- `demand-filters.tsx` - 9 demand fields
- `competition-filters.tsx` - 3 competition fields
- `economics-filters.tsx` - 9 economics fields
- `listing-filters.tsx` - 6 listing quality fields
- `risk-filters.tsx` - 9 risk flag fields (mostly tri-toggles)
- `identity-filters.tsx` - 11 product identity fields
- `budget-filters.tsx` - 6 budget/unit economics fields
- `context-filters.tsx` - 5 dataset context fields
- `brand-scoring-filters.tsx` - 5 brand scoring fields
- `brand-economics-filters.tsx` - 4 brand economics fields
- `brand-composition-filters.tsx` - 10 brand composition fields
- `category-opportunity-filters.tsx` - 5 category opportunity fields
- `category-volume-filters.tsx` - 5 category volume fields
- `category-economics-filters.tsx` - 1 category economics field
- `category-fulfillment-filters.tsx` - 4 fulfillment fields
- `category-landscape-filters.tsx` - 8 brand landscape fields
- `category-selection-filters.tsx` - 2 category include/exclude fields

Each section: collapsible, shows active filter count badge, renders appropriate input components based on field type.

### Task C3: Update filter panel layout
**File:** `GiantsEye/components/portfolio/filter-panel.tsx` (major refactor)

Reorganize to use the new section components. Add:
- Brand filters tab/section (gated behind grouping config)
- Category filters tab/section (gated behind grouping config)
- Active filter count badges on all section headers
- Proper grouping of all 18 filter sections

### Task C4: Update FilterContext for V2 state
**File:** `GiantsEye/contexts/FilterContext.tsx`

Extend state with:
- `brandParameters: ParameterFilter[]` (already exists but unused)
- `categoryFilters: SerializedParameterFilter[]`
- New actions: `SET_BRAND_PARAM_RANGE`, `SET_CATEGORY_PARAM_RANGE`, `SET_BOOLEAN_FILTER`, `SET_ENUM_FILTER`, `SET_TEXT_SEARCH`
- Update `SET_FILE` to initialize brand/category params from metadata
- Update `stateToPreset`/`applyPresetToState` for v2 fields
- Update session persistence to include brand/category filter state
- Schema version checking on hydration (discard stale state)

---

## Phase D: Tests and Verification

### Task D1: Run existing backend tests
Verify no regressions in existing test suite.

### Task D2: Run frontend build
Verify TypeScript compiles and Next.js builds successfully.

### Task D3: Manual verification
Upload a workbook and verify filter controls render, parameter ranges populate, and filter cascade works end-to-end.

---

## Key Files Summary

| File | Action |
|------|--------|
| `pcmEngine/src/pcm_engine/schemas/filters_v2.py` | Create |
| `pcmEngine/src/pcm_engine/schemas/filters.py` | Modify |
| `pcmEngine/src/pcm_engine/core/filtering.py` | Extend |
| `pcmEngine/src/pcm_engine/services/portfolio_engine.py` | Modify |
| `pcmEngine/src/pcm_engine/services/metadata_builder.py` | Extend |
| `pcmEngine/src/pcm_engine/api/routes_portfolios.py` | Extend |
| `pcmEngine/tests/test_phase4_filtering.py` | Extend |
| `GiantsEye/lib/types.ts` | Modify |
| `GiantsEye/lib/filter-metadata.ts` | Rewrite |
| `GiantsEye/lib/filter-request.ts` | Modify |
| `GiantsEye/lib/api.ts` | Extend |
| `GiantsEye/contexts/FilterContext.tsx` | Modify |
| `GiantsEye/components/portfolio/filter-panel.tsx` | Major refactor |
| `GiantsEye/components/portfolio/filter-sections/*.tsx` | Create ~18 files |
| `GiantsEye/components/ui/` | Create ~6 new control components |
