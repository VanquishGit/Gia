import type {
  PortfolioFilterSet,
  PortfolioFilterState,
  PreviewRequest,
} from "./types";

/** Resolve include allowlist for API: null = no constraint, [] = none, array = subset. */
export function resolveIncludeList(
  selected: Set<string>,
  allItems: string[]
): string[] | null {
  if (allItems.length === 0) return null;
  if (selected.size === 0) return [];
  const allSelected = allItems.every((item) => selected.has(item));
  if (allSelected) return null;
  return Array.from(selected);
}

export function buildFiltersFromState(
  state: PortfolioFilterState
): PortfolioFilterSet {
  const opts = state.fileMetadata?.option_fields ?? {};
  const allCategories = opts["category"] ?? [];
  const allBrands = opts["brand"] ?? [];

  return {
    include_categories: resolveIncludeList(
      state.includeCategories,
      allCategories
    ),
    include_brands: resolveIncludeList(state.includeBrands, allBrands),
    exclude_categories: Array.from(state.excludeCategories),
    exclude_brands: Array.from(state.excludeBrands),
    exclude_asins: Array.from(state.excludeAsins),
    exclude_variation_families: Array.from(state.excludeVariationFamilies),
    exclude_approval_statuses: Array.from(state.excludeApprovalStatuses),
    parameter_ranges: state.asinParameters
      .filter((p) => p.min !== p.defaultMin || p.max !== p.defaultMax)
      .map((p) => ({
        field_id: p.key,
        min: p.min,
        max: p.max,
        level: "asin" as const,
        allow_missing: false,
      })),
  };
}

export function buildPreviewRequest(
  state: PortfolioFilterState
): PreviewRequest | null {
  if (!state.workbookId) return null;

  return {
    schema_version: "1.0",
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
