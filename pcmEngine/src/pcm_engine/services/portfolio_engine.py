from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..schemas.enums import PortfolioLevel, PresentationMode


from ..core.brand_scoring import compute_brand_portfolio_fit
from ..core.filtering import (
    ExclusionFilters,
    ParameterRange as CoreParameterRange,
    apply_hard_exclusions,
    apply_parameter_filters,
    apply_v2_filters,
)

from ..schemas.enums import DiagnosticScope, DiagnosticSeverity

from ..core.grouping import (
    BrandGroup,
    group_brands_in_universe,
    group_products_into_universes,
)
from ..core.ranking import greedy_select, rank_brands
from ..schemas.filters import PortfolioFilterSet
from ..schemas.filters_v2 import SerializedParameterFilter
from ..schemas.portfolio import (
    BuildResponse,
    ConstructionParameters,
    DiagnosticEntry,
    FilterSummary,
    PortfolioConfig,
    PortfolioRequest,
    PortfolioResult,
    PortfolioSummary,
    PreviewResponse,
    SelectedItem,
)
from ..schemas.workbook import BrandAnalysisRow, RankedProduct


def _extract_unique_brands(products: list[dict[str, Any]]) -> set[str]:
    """Extract unique non-empty brand names from products."""
    brands = set()
    for p in products:
        brand = str(p.get("brand") or "").strip()
        if brand:  # Only add non-empty brands
            brands.add(brand)
    return brands


def _get_brand_products(
    products: list[dict[str, Any]], brand_name: str
) -> list[dict[str, Any]]:
    """Get all products for a specific brand from the eligible product list."""
    return [p for p in products if str(p.get("brand") or "").strip() == brand_name]


@dataclass(frozen=True)
class _ForceIncludeViolation:
    reason: str
    detail: str


def _translate_filters(
    filters: PortfolioFilterSet | None, products: list[dict[str, Any]]
):
    """Translate the API filter payload into core filter structures.

    Returns:
        exclusions: ExclusionFilters (v1 hard inclusion/exclusion lists)
        core_ranges: list[CoreParameterRange] (v1 numeric ranges)
        category_v2_filters: list[SerializedParameterFilter] (v2 category tier)
        brand_v2_filters: list[SerializedParameterFilter] (v2 brand tier)
        asin_v2_filters: list[SerializedParameterFilter] (v2 asin tier)
    """
    if filters is None:
        filters = PortfolioFilterSet()

    exclusions = ExclusionFilters(
        include_categories=filters.include_categories,
        include_brands=filters.include_brands,
        include_asins=filters.include_asins,
        exclude_categories=filters.exclude_categories or [],
        exclude_brands=filters.exclude_brands or [],
        exclude_asins=filters.exclude_asins or [],
        exclude_variation_families=filters.exclude_variation_families or [],
        exclude_approval_statuses=filters.exclude_approval_statuses or [],
        exclude_demand_classes=[],
        exclude_flags=[],
    )

    # V1 parameter ranges (backward compat)
    core_ranges: list[CoreParameterRange] = []
    for pr in filters.parameter_ranges or []:
        core_ranges.append(
            CoreParameterRange(
                key=pr.field_id,
                min_value=pr.min,
                max_value=pr.max,
            )
        )

    # V2 typed filter sets (3-tier cascade)
    category_v2 = _translate_category_filters(filters)
    brand_v2 = _translate_brand_filters(filters)
    asin_v2 = _translate_asin_filters(filters)

    return exclusions, core_ranges, category_v2, brand_v2, asin_v2


def _translate_category_filters(
    filters: PortfolioFilterSet,
) -> list[SerializedParameterFilter]:
    """Extract category-tier V2 filters from payload."""
    return list(filters.category_filters or [])


def _translate_brand_filters(
    filters: PortfolioFilterSet,
) -> list[SerializedParameterFilter]:
    """Extract brand-tier V2 filters from payload."""
    return list(filters.brand_filters or [])


def _translate_asin_filters(
    filters: PortfolioFilterSet,
) -> list[SerializedParameterFilter]:
    """Extract ASIN-tier V2 filters from payload.

    Falls back to converting v1 parameter_ranges if v2 asin_filters is empty.
    """
    if filters.asin_filters:
        return list(filters.asin_filters)
    # Fallback: no v2 asin filters supplied — return empty (v1 ranges
    # are still applied separately via core_ranges in _build_result_for_universe)
    return []


def _apply_force_includes(
    products: list[dict[str, Any]],
    force_include_asins: list[str],
    force_include_brands: list[str],
) -> tuple[list[dict[str, Any]], dict[str, list[_ForceIncludeViolation]]]:
    return products, {}


def _compute_filter_summary(
    products_total: int,
    eligible_products: int,
    rejected_products: int,
    brands_total: int,
    eligible_brands: int,
    categories_total: int,
    eligible_categories: int,
) -> FilterSummary:
    return FilterSummary(
        total_products=products_total,
        eligible_products=eligible_products,
        rejected_products=rejected_products,
        total_brands=brands_total,
        eligible_brands=eligible_brands,
        total_categories=categories_total,
        eligible_categories=eligible_categories,
    )


def _portfolio_summary(
    portfolio_name: str,
    level: str,
    presentation_mode: str,
    portfolio_fit_score: float,
    selected: list[BrandGroup],
    config: PortfolioConfig,
    construction: ConstructionParameters,
    request: PortfolioRequest,
    products_covered: int,
) -> PortfolioSummary:
    total_cost = 0.0
    total_revenue = 0.0

    for bg in selected:
        bg_cost = 0.0
        for p in bg.products:
            try:
                price = float(p.get("bb_price") or 0.0)
            except Exception:
                price = 0.0
            bg_cost += price * construction.purchase_discount * float(construction.moq)
        total_cost += bg_cost
        total_revenue += bg.total_revenue

    budget_util_pct = (
        (total_cost / construction.budget * 100.0) if construction.budget else 0.0
    )
    remaining_budget = construction.budget - total_cost

    # Portfolio score: average of selected brand fit scores
    if selected:
        portfolio_score = sum(bg.portfolio_fit_score for bg in selected) / len(selected)
    else:
        portfolio_score = 0.0

    avg_risk = None
    if selected:
        risks = [bg.avg_risk for bg in selected]
        avg_risk = sum(risks) / len(risks)

    pct_stable = None
    if selected:
        all_products = [p for bg in selected for p in bg.products]
        if all_products:
            stable_count = sum(
                1 for p in all_products
                if str(p.get("demand_class") or "").strip().lower() == "stable"
            )
            pct_stable = (stable_count / len(all_products)) * 100.0

    return PortfolioSummary(
        portfolio_name=portfolio_name,
        level=level,
        presentation_mode=presentation_mode,
        portfolio_score=portfolio_score,
        brands_selected=len(selected),
        products_covered=products_covered,
        total_estimated_cost=total_cost,
        estimated_monthly_revenue=total_revenue,
        budget_utilisation_pct=budget_util_pct,
        remaining_budget=remaining_budget,
        avg_risk_multiplier=avg_risk,
        pct_stable_demand=pct_stable,
    )


def _build_result_for_universe(
    *,
    portfolio_name: str,
    products_universe: list[dict[str, Any]],
    portfolio_level: Any,
    config: PortfolioConfig,
    construction: ConstructionParameters,
    filter_param_ranges: list[CoreParameterRange],
    exclusions: ExclusionFilters,
    category_v2_filters: list[SerializedParameterFilter],
    brand_v2_filters: list[SerializedParameterFilter],
    asin_v2_filters: list[SerializedParameterFilter],
    weights: dict[str, float],
    brand_analysis_lookup: dict[str, dict[str, Any]],
    trunc_rejected: bool,
) -> tuple[PortfolioResult, int, set[str]]:
    """Returns (PortfolioResult, eligible_product_count_after_filtering, eligible_brands_set_after_filtering)."""
    # V1: Apply hard exclusions
    eligible, rejected_entities = apply_hard_exclusions(products_universe, exclusions)

    # V2: 3-tier cascade (category → brand → ASIN)
    if category_v2_filters:
        eligible, cat_rejected = apply_v2_filters(eligible, category_v2_filters)
        rejected_entities.extend(cat_rejected)

    if brand_v2_filters:
        eligible, brand_rejected = apply_v2_filters(eligible, brand_v2_filters)
        rejected_entities.extend(brand_rejected)

    if asin_v2_filters:
        eligible, asin_rejected = apply_v2_filters(eligible, asin_v2_filters)
        rejected_entities.extend(asin_rejected)

    # V1: Apply parameter ranges (backward compat)
    eligible_2, rejected_entities_2 = apply_parameter_filters(
        eligible, filter_param_ranges
    )

    # Diagnostics for rejected products
    rejected_diags: list[DiagnosticEntry] = []
    for re in rejected_entities + rejected_entities_2:
        ent = re.entity
        rejected_diags.append(
            DiagnosticEntry(
                severity=DiagnosticSeverity.INFO,
                scope=DiagnosticScope.PRODUCT,
                code=str(re.reason),
                message=str(re.reason),
                asin=ent.get("asin"),
                brand=ent.get("brand"),
                portfolio_name=portfolio_name,
                field_id=None,
            )
        )

    # Group brands
    brands = group_brands_in_universe(eligible_2)

    # Compute brand scores — IMPORTANT: capture the returned scored BrandGroup objects
    scored_brands: list[BrandGroup] = []
    for bg in brands:
        brand_row = brand_analysis_lookup.get(bg.brand_name)
        bg_scored = compute_brand_portfolio_fit(
            brand_products=bg.products,
            all_brands_in_universe=brands,
            brand_group=bg,
            brand_analysis_row=brand_row,
            weights=weights,
        )
        scored_brands.append(bg_scored)

    ranked = rank_brands(scored_brands)

    selected, rej_brands = greedy_select(
        ranked,
        budget_per_portfolio=construction.budget,
        budget_reserve_pct=0.0,
        purchase_discount=construction.purchase_discount,
        moq=construction.moq,
        max_brands=10,
        max_brand_concentration=construction.max_concentration_pct / 100.0,
        max_products_per_brand=construction.max_asins_per_brand,
        presentation_mode=config.presentation_mode.value,
    )

    selected_items: list[SelectedItem] = []
    for i, bg in enumerate(selected, start=1):
        # Compute estimated cost for this brand group
        bg_cost = 0.0
        for p in bg.products:
            try:
                price = float(p.get("bb_price") or 0.0)
            except (TypeError, ValueError):
                price = 0.0
            bg_cost += price * construction.purchase_discount * float(construction.moq)

        # Build product list from the brand's SELECTED products
        selected_products = []
        for p in bg.products:
            selected_products.append(
                RankedProduct(
                    asin=str(p.get("asin") or ""),
                    title=str(p.get("title") or ""),
                    brand=str(p.get("brand") or ""),
                    category=str(p.get("category") or ""),
                    subcategory=str(p.get("subcategory") or ""),
                    product_family=str(p.get("product_family") or ""),
                    variation_family=str(p.get("variation_family") or ""),
                    approval_status=str(p.get("approval_status") or ""),
                    final_score=float(p.get("final_score") or 0.0),
                    monthly_sales=float(p.get("monthly_sales") or 0.0),
                    max_sellers_90d=(
                        int(p.get("max_sellers_90d"))
                        if p.get("max_sellers_90d") is not None
                        else None
                    ),
                    est_revenue=float(p.get("est_revenue") or 0.0),
                    bb_price=float(p.get("bb_price")) if p.get("bb_price") is not None else None,
                    metrics=p.get("metrics") or {},
                    row_number=int(p.get("row_number") or 0),
                )
            )

        # Get all eligible products for this brand (before greedy selection)
        # to identify which products were NOT selected
        all_eligible_products = _get_brand_products(eligible_2, bg.brand_name)
        selected_asins = {p.asin for p in selected_products}
        
        non_selected_products = []
        for p in all_eligible_products:
            asin = str(p.get("asin") or "")
            if asin not in selected_asins:
                non_selected_products.append(
                    RankedProduct(
                        asin=asin,
                        title=str(p.get("title") or ""),
                        brand=str(p.get("brand") or ""),
                        category=str(p.get("category") or ""),
                        subcategory=str(p.get("subcategory") or ""),
                        product_family=str(p.get("product_family") or ""),
                        variation_family=str(p.get("variation_family") or ""),
                        approval_status=str(p.get("approval_status") or ""),
                        final_score=float(p.get("final_score") or 0.0),
                        monthly_sales=float(p.get("monthly_sales") or 0.0),
                        max_sellers_90d=(
                            int(p.get("max_sellers_90d"))
                            if p.get("max_sellers_90d") is not None
                            else None
                        ),
                        est_revenue=float(p.get("est_revenue") or 0.0),
                        bb_price=float(p.get("bb_price")) if p.get("bb_price") is not None else None,
                        metrics=p.get("metrics") or {},
                        row_number=int(p.get("row_number") or 0),
                    )
                )

        # Sort non-selected products by final_score (best first)
        non_selected_products.sort(key=lambda p: p.final_score, reverse=True)

        selected_items.append(
            SelectedItem(
                rank=i,
                asin=None,
                brand=bg.brand_name,
                title=bg.brand_name,
                score=bg.portfolio_fit_score,
                estimated_cost=bg_cost,
                estimated_revenue=bg.total_revenue,
                products=selected_products,
                non_selected_products=non_selected_products,
                status="SELECTED",
                explanation="",
            )
        )

    # Truncate rejected product diagnostics for preview
    if trunc_rejected:
        rejected_diags = rejected_diags[:10]

    portfolio_sum = _portfolio_summary(
        portfolio_name=portfolio_name,
        level=portfolio_level,
        presentation_mode=config.presentation_mode,
        portfolio_fit_score=ranked[0].portfolio_fit_score if ranked else 0.0,
        selected=selected,
        config=config,
        construction=construction,
        request=PortfolioRequest(),
        products_covered=sum(bg.eligible_product_count for bg in selected),
    )

    return PortfolioResult(
        portfolio_name=portfolio_name,
        summary=portfolio_sum,
        selected=selected_items,
        rejected=rejected_diags,
        warnings=[],
    ), len(eligible_2), _extract_unique_brands(eligible_2)


def build_portfolios(
    *,
    workbook_products: list[dict[str, Any]],
    workbook_id: str,
    request: PortfolioRequest,
    preview: bool = False,
    brand_analysis_rows: list[BrandAnalysisRow] | None = None,
    option_fields_brands: list[str] | None = None,
) -> BuildResponse | PreviewResponse:
    """Build portfolio selections from parsed workbook data.

    Parameters
    ----------
    workbook_products : list[dict]
        Product dicts (from ParsedWorkbook.products, model_dump()'d).
    workbook_id : str
        Cache identifier for the source workbook.
    request : PortfolioRequest
        Filter, portfolio config, and construction parameters.
    preview : bool
        If True, return a truncated PreviewResponse.
    brand_analysis_rows : list[BrandAnalysisRow] | None
        Pre-computed brand analysis data from the workbook. If provided,
        the brand scorer will use these metrics instead of re-computing
        from individual product scores.
    option_fields_brands : list[str] | None
        Authoritative brand list from ParsedWorkbook.option_fields["brand"].
        If provided, this is used for total_brands to ensure consistency
        with the workbook upload response.
    """
    # Translate filters
    filters = request.filters
    exclusions, core_ranges, cat_v2, brand_v2, asin_v2 = _translate_filters(
        filters, workbook_products
    )

    # Build brand analysis lookup
    brand_analysis_lookup: dict[str, dict[str, Any]] = {}
    if brand_analysis_rows:
        for bar in brand_analysis_rows:
            brand_analysis_lookup[bar.brand] = bar.metrics

    # Universe grouping
    portfolio_level = request.portfolio.portfolio_level
    portfolio_filter = None

    # Apply only include_categories for universe restriction
    if filters and filters.include_categories:
        portfolio_filter = filters.include_categories

    universes = group_products_into_universes(
        workbook_products,
        portfolio_level=portfolio_level,
        portfolio_filter=portfolio_filter,
    )

    # Baseline totals
    total_products = len(workbook_products)
    # Use authoritative brand count from option_fields if provided (matches workbook upload response)
    if option_fields_brands is not None:
        total_brands = len(option_fields_brands)
    else:
        total_brands = len(_extract_unique_brands(workbook_products))
    total_categories = len(
        {str(p.get("category") or "").strip() for p in workbook_products}
    )

    # Weights (not yet exposed in ConstructionParameters schema)
    weights = {
        "brand_quality": 0.30,
        "consistency": 0.15,
        "revenue_potential": 0.20,
        "accessibility": 0.15,
        "breadth": 0.10,
        "risk_profile": 0.10,
    }

    portfolios: list[PortfolioResult] = []
    eligible_products_acc = 0
    eligible_brands_set: set[str] = set()
    all_diagnostics: list[DiagnosticEntry] = []

    for name, ps in universes.items():
        res, eligible_count, eligible_brands = _build_result_for_universe(
            portfolio_name=name,
            products_universe=ps,
            portfolio_level=portfolio_level,
            config=request.portfolio,
            construction=request.construction,
            filter_param_ranges=core_ranges,
            exclusions=exclusions,
            category_v2_filters=cat_v2,
            brand_v2_filters=brand_v2,
            asin_v2_filters=asin_v2,
            weights=weights,
            brand_analysis_lookup=brand_analysis_lookup,
            trunc_rejected=preview,
        )
        portfolios.append(res)
        eligible_products_acc += eligible_count
        # Union brands to deduplicate across universes
        eligible_brands_set.update(eligible_brands)
        # Propagate diagnostics from each universe
        all_diagnostics.extend(res.rejected)

    filter_summary = _compute_filter_summary(
        products_total=total_products,
        eligible_products=eligible_products_acc,
        rejected_products=max(0, total_products - eligible_products_acc),
        brands_total=total_brands,
        eligible_brands=len(eligible_brands_set),
        categories_total=total_categories,
        eligible_categories=len(universes),
    )

    resp = BuildResponse(
        workbook_id=workbook_id,
        request=request,
        filter_summary=filter_summary,
        portfolios=portfolios,
        diagnostics=all_diagnostics,
    )
    if preview:
        return PreviewResponse(**resp.model_dump(), truncated=True)
    return resp
