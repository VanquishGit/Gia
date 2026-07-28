import { SCHEMA_VERSION } from "./types";
import type {
  PortfolioFilterSet,
  PortfolioFilterState,
  PreviewRequest,
  SerializedParameterFilter,
} from "./types";

function normalizeStringList(values: Iterable<string> | null | undefined): string[] | null {
  if (values == null) return null;

  const normalized = Array.from(values)
    .map((value) => value?.toString().trim())
    .filter((value): value is string => Boolean(value));

  if (normalized.length === 0) return null;
  return Array.from(new Set(normalized)).sort();
}

function normalizeSerializedFilter(
  filter: SerializedParameterFilter
): SerializedParameterFilter {
  return {
    ...filter,
    min: filter.min ?? null,
    max: filter.max ?? null,
    allowed: normalizeStringList(filter.allowed),
    excluded: normalizeStringList(filter.excluded),
    value: filter.value ?? null,
    match_mode: filter.match_mode ?? null,
    allow_missing: Boolean(filter.allow_missing),
  };
}

/** Resolve include allowlist for API: null = no constraint (all allowed), [] = none allowed, array = subset. */
export function resolveIncludeList(
  allowed: Set<string>,
  allItems: string[]
): string[] | null {
  if (allItems.length === 0) return null;

  const normalizedAllowed = normalizeStringList(allowed);
  if (!normalizedAllowed) return null;

  const allowedSet = new Set(normalizedAllowed);
  const allAllowed = allItems.every((item) => allowedSet.has(item));
  if (allAllowed) return null;

  return normalizedAllowed;
}

/**
 * Check if a SerializedParameterFilter has any non-default constraint.
 */
function filterIsActive(f: SerializedParameterFilter): boolean {
  if (f.min !== null || f.max !== null) return true;
  if (f.allowed && f.allowed.length > 0) return true;
  if (f.excluded && f.excluded.length > 0) return true;
  if (f.value !== null) return true;
  return false;
}

/**
 * Extract only the active (non-default) filters from a tier.
 */
function activeFilters(
  filters: SerializedParameterFilter[]
): SerializedParameterFilter[] {
  return filters.map(normalizeSerializedFilter).filter(filterIsActive);
}

export function buildFiltersFromState(
  state: PortfolioFilterState
): PortfolioFilterSet {
  const opts = state.fileMetadata?.option_fields ?? {};
  const allCategories = opts["category"] ?? [];
  const allBrands = opts["brand"] ?? [];

  // V2 typed filter sets (only send active filters)
  const asinFilters = activeFilters(state.asinFilters);
  const brandFilters = activeFilters(state.brandFilters);
  const categoryFilters = activeFilters(state.categoryFilters);

  // V1 backward compat: convert asinFilters to parameter_ranges
  const parameterRanges = asinFilters
    .filter(
      (f) =>
        (f.type === "range_numeric" ||
          f.type === "range_currency" ||
          f.type === "range_percentage" ||
          f.type === "range_score") &&
        (f.min !== null || f.max !== null)
    )
    .map((f) => ({
      field_id: f.field_id,
      min: f.min,
      max: f.max,
      level: "asin" as const,
      allow_missing: f.allow_missing,
    }));

  return {
    // V1 list-based filters
    include_categories: resolveIncludeList(
      state.allowCategories,
      allCategories
    ),
    include_brands: resolveIncludeList(state.allowBrands, allBrands),
    exclude_categories: Array.from(state.excludeCategories),
    exclude_brands: Array.from(state.excludeBrands),
    exclude_asins: Array.from(state.excludeAsins),
    exclude_variation_families: Array.from(state.excludeVariationFamilies),
    // approval status exclusions are ASIN-presentation-only
    exclude_approval_statuses:
      state.groupMode === "asin" ? Array.from(state.excludeApprovalStatuses) : [],
    parameter_ranges: parameterRanges,
    // V2 typed filter sets
    asin_filters: asinFilters.length > 0 ? asinFilters : null,
    brand_filters: brandFilters.length > 0 ? brandFilters : null,
    category_filters: categoryFilters.length > 0 ? categoryFilters : null,
  };
}

export function buildPreviewRequest(
  state: PortfolioFilterState
): PreviewRequest | null {
  if (!state.workbookId) return null;

  return {
    schema_version: String(SCHEMA_VERSION),
    workbook_id: state.workbookId,
    filters: buildFiltersFromState(state),
    portfolio: {
      portfolio_level: state.groupBy === "sub" ? "subcategory" : "category",
      presentation_mode: state.groupMode === "asin" ? "asin" : "brand",
    },
    construction: {
      budget: state.budget,
      purchase_discount: state.purchaseDiscount,
      moq: state.moq,
      max_concentration_pct: state.maxConcentrationPct,
    },
  };
}

export function defaultIncludeSet(items: string[]): Set<string> {
  return new Set(items);
}

/**
 * Create an empty SerializedParameterFilter for a given field definition.
 */
export function createEmptyFilter(
  fieldId: string,
  type: SerializedParameterFilter["type"]
): SerializedParameterFilter {
  return {
    field_id: fieldId,
    type,
    min: null,
    max: null,
    allowed: null,
    excluded: null,
    value: null,
    match_mode: null,
    allow_missing: false,
  };
}
