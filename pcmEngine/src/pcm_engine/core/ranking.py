from __future__ import annotations

from dataclasses import replace
from typing import Any, Iterable

from .grouping import BrandGroup


def rank_brands(brands: list[BrandGroup]) -> list[BrandGroup]:
    """Blueprint tie-break rules.

    Tie-break order (when portfolio_fit_score equals to 4 decimals):
      1) Higher brand_quality
      2) Higher eligible_product_count
      3) Higher total_revenue
      4) Lower avg_risk
      5) Alphabetical brand_name
    """

    def sort_key(b: BrandGroup):
        return (
            -round(b.portfolio_fit_score, 4),
            -round(b.brand_quality, 4),
            -b.eligible_product_count,
            -round(b.total_revenue, 4),
            b.avg_risk,
            b.brand_name,
        )

    return sorted(brands, key=sort_key)


def greedy_select(
    ranked_brands: list[BrandGroup],
    *,
    budget_per_portfolio: float,
    budget_reserve_pct: float,
    purchase_discount: float,
    moq: int,
    max_brands: int,
    max_brand_concentration: float,
    max_products_per_brand: int | None = None,
) -> tuple[list[BrandGroup], list[tuple[BrandGroup, str]]]:
    """Blueprint greedy selection over ranked brands.

    Returns (selected, rejections) where rejection reason is a string code.

    Constraint math:
      remaining_budget starts at: budget_per_portfolio * (1 - budget_reserve_pct)
      estimated_cost = Σ(bb_price × discount × moq) for each eligible product
    """

    remaining_budget = budget_per_portfolio * (1.0 - budget_reserve_pct)

    selected: list[BrandGroup] = []
    rejected: list[tuple[BrandGroup, str]] = []

    for bg in ranked_brands:
        if len(selected) >= max_brands:
            rejected.append((bg, "MAX_BRANDS_REACHED"))
            continue

        # possibly truncate products per brand by their final_score
        products = bg.products
        if max_products_per_brand is not None:
            products = sorted(
                products, key=lambda p: float(p.get("final_score") or 0.0), reverse=True
            )[:max_products_per_brand]

        est_cost = 0.0
        for p in products:
            bb_price = p.get("bb_price")
            bb_price_f = (
                float(bb_price) if bb_price is not None and str(bb_price) != "" else 0.0
            )
            est_cost += bb_price_f * purchase_discount * float(moq)

        # Concentration is relative to budget_per_portfolio
        # remaining budget feasibility uses remaining_budget.
        if est_cost > remaining_budget + 1e-9:
            rejected.append((bg, "BUDGET_EXHAUSTED"))
            continue

        if est_cost <= 0:
            # treat as too cheap? blueprint doesn't say; accept if under constraints
            pass

        concentration = (
            est_cost / budget_per_portfolio if budget_per_portfolio > 0 else 0.0
        )
        if concentration > max_brand_concentration + 1e-12:
            rejected.append((bg, "CONCENTRATION_LIMIT"))
            continue

        # Select
        selected.append(bg)
        remaining_budget -= est_cost

    return selected, rejected
