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
    presentation_mode: str = "brand",
) -> tuple[list[BrandGroup], list[tuple[BrandGroup, str]]]:
    """Blueprint greedy selection over ranked brands.

    Returns (selected, rejections) where rejection reason is a string code.

    Constraint math:
      remaining_budget starts at: budget_per_portfolio * (1 - budget_reserve_pct)
      estimated_cost = Σ(bb_price × discount × moq) for each eligible product
      
    Selection logic by presentation mode:
      - "brand": Select best products from each brand that fit budget/concentration.
                 Only reject brand if NO products fit.
      - "asin": Each ASIN is evaluated individually (no aggregation).
    """

    remaining_budget = budget_per_portfolio * (1.0 - budget_reserve_pct)

    selected: list[BrandGroup] = []
    rejected: list[tuple[BrandGroup, str]] = []

    for bg in ranked_brands:
        if len(selected) >= max_brands:
            rejected.append((bg, "MAX_BRANDS_REACHED"))
            continue

        # Sort products by final_score (best first)
        products = bg.products
        if max_products_per_brand is not None:
            products = sorted(
                products, key=lambda p: float(p.get("final_score") or 0.0), reverse=True
            )[:max_products_per_brand]
        else:
            products = sorted(
                products, key=lambda p: float(p.get("final_score") or 0.0), reverse=True
            )

        if presentation_mode == "asin":
            # ASIN mode: treat entire brand as one unit (shouldn't happen in practice)
            # Check concentration for entire brand
            est_cost = 0.0
            for p in products:
                bb_price = p.get("bb_price")
                bb_price_f = (
                    float(bb_price) if bb_price is not None and str(bb_price) != "" else 0.0
                )
                est_cost += bb_price_f * purchase_discount * float(moq)

            # Concentration check for entire brand
            concentration = (
                est_cost / budget_per_portfolio if budget_per_portfolio > 0 else 0.0
            )
            if concentration > max_brand_concentration + 1e-12:
                rejected.append((bg, "CONCENTRATION_LIMIT"))
                continue

            # Budget check
            if est_cost > remaining_budget + 1e-9:
                rejected.append((bg, "BUDGET_EXHAUSTED"))
                continue

            # Select entire brand
            selected.append(bg)
            remaining_budget -= est_cost

        else:
            # BRAND mode: Select best products that fit within constraints
            # Try to fit products one by one (best first)
            selected_products = []
            brand_concentration_used = 0.0
            
            for p in products:
                bb_price = p.get("bb_price")
                bb_price_f = (
                    float(bb_price) if bb_price is not None and str(bb_price) != "" else 0.0
                )
                product_cost = bb_price_f * purchase_discount * float(moq)
                
                # Skip products with no cost
                if product_cost <= 0:
                    continue
                
                # Check individual product concentration
                product_concentration = (
                    product_cost / budget_per_portfolio if budget_per_portfolio > 0 else 0.0
                )
                if product_concentration > max_brand_concentration + 1e-12:
                    # This product exceeds concentration limit, skip it
                    continue
                
                # Check if adding this product exceeds remaining budget
                if product_cost > remaining_budget + 1e-9:
                    # Can't afford this product, skip it
                    continue
                
                # Product fits! Add it
                selected_products.append(p)
                remaining_budget -= product_cost
                brand_concentration_used += product_concentration
            
            # Only reject brand if NO products fit
            if len(selected_products) == 0:
                rejected.append((bg, "NO_PRODUCTS_FIT"))
                continue
            
            # Create a new BrandGroup with only selected products
            selected_bg = replace(bg, products=selected_products)
            selected.append(selected_bg)

    return selected, rejected
