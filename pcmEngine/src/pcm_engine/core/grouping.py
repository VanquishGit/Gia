from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable


@dataclass(frozen=True)
class BrandGroup:
    brand_name: str
    products: list[dict[str, Any]]

    # Aggregated fields used by scoring/ranking
    eligible_product_count: int
    total_revenue: float
    avg_risk: float

    # Brand-level scoring output
    brand_quality: float = 0.0
    consistency: float = 0.0
    revenue_potential: float = 0.0
    accessibility: float = 0.0
    breadth: float = 0.0
    risk_profile: float = 0.0
    portfolio_fit_score: float = 0.0


def group_products_into_universes(
    products: Iterable[dict[str, Any]],
    *,
    portfolio_level: str,
    portfolio_filter: list[str] | None,
) -> dict[str, list[dict[str, Any]]]:
    """Split products into portfolio universes.

    portfolio_level:
      - "category" -> group by product['category']
      - "subcategory" -> group by product['subcategory']

    If the chosen field is missing/blank, it is grouped under "Uncategorised".

    portfolio_filter:
      - None -> include all universes
      - list[str] -> keep only universes whose name is in the list (case-sensitive for determinism)
    """

    universes: dict[str, list[dict[str, Any]]] = {}

    key = "category" if portfolio_level == "category" else "subcategory"
    for p in products:
        raw = p.get(key) if isinstance(p, dict) else None
        name = str(raw).strip() if raw is not None else ""
        if not name:
            name = "Uncategorised"
        universes.setdefault(name, []).append(p)

    if portfolio_filter is not None:
        keep = set(portfolio_filter)
        universes = {u: ps for u, ps in universes.items() if u in keep}

    return universes


def group_brands_in_universe(
    products_in_universe: Iterable[dict[str, Any]],
    *,
    brand_field: str = "brand",
) -> list[BrandGroup]:
    """Group a universe's products by brand and pre-compute summary fields."""

    by_brand: dict[str, list[dict[str, Any]]] = {}
    for p in products_in_universe:
        brand = str(p.get(brand_field) or "").strip()
        if not brand:
            brand = "(Unknown Brand)"
        by_brand.setdefault(brand, []).append(p)

    groups: list[BrandGroup] = []
    for brand_name, ps in by_brand.items():
        eligible_product_count = len(ps)
        total_revenue = sum(float(p.get("est_revenue") or 0.0) for p in ps)
        # avg_risk for tie-breaks; treat missing as 1.0 ("clean")
        risk_vals = []
        for p in ps:
            rv = p.get("risk_multiplier")
            if rv is None or rv == "":
                rv = 1.0
            try:
                rv_f = float(rv)
            except Exception:
                rv_f = 1.0
            risk_vals.append(rv_f)
        avg_risk = sum(risk_vals) / len(risk_vals) if risk_vals else 1.0

        groups.append(
            BrandGroup(
                brand_name=brand_name,
                products=list(ps),
                eligible_product_count=eligible_product_count,
                total_revenue=total_revenue,
                avg_risk=avg_risk,
            )
        )

    return groups
