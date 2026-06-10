from __future__ import annotations

from dataclasses import replace
from statistics import mean, pstdev
from typing import Any

from .grouping import BrandGroup


def percentile_rank_of(value: float, all_values: list[float]) -> float:
    """Blueprint percentile rank: fraction strictly less than value.

    Returns 0.5 if n<=1 or all values identical.
    """

    n = len(all_values)
    if n <= 1:
        return 0.5

    # If all values are equal, spec says return 0.5.
    if all(v == all_values[0] for v in all_values):
        return 0.5

    count_below = sum(1 for v in all_values if v < value)
    return count_below / (n - 1)


def compute_brand_portfolio_fit(
    *,
    brand_products: list[dict[str, Any]],
    all_brands_in_universe: list[BrandGroup],
    brand_group: BrandGroup,
    brand_analysis_row: dict[str, Any] | None,
    weights: dict[str, float],
) -> BrandGroup:
    """Compute blueprint 6-factor brand portfolio fit score and return updated BrandGroup."""

    # Factor 1: Brand Quality
    if (
        brand_analysis_row is not None
        and brand_analysis_row.get("brand_score") is not None
    ):
        brand_quality = float(brand_analysis_row["brand_score"])
    else:
        # compute Bayesian shrinkage from product final_score
        product_scores = [float(p.get("final_score") or 0.0) for p in brand_products]
        n = len(product_scores)
        brand_mean = mean(product_scores) if product_scores else 0.0

        # population variance (consistent/deterministic)
        if n > 1:
            brand_var = pstdev(product_scores) ** 2
        else:
            brand_var = 0.0

        # global var approximated from universe product scores
        universe_scores: list[float] = []
        for bg in all_brands_in_universe:
            universe_scores.extend(
                [float(p.get("final_score") or 0.0) for p in bg.products]
            )

        global_mean = mean(universe_scores) if universe_scores else brand_mean
        global_var = (pstdev(universe_scores) ** 2) if len(universe_scores) > 1 else 0.0
        global_var = max(global_var, 0.0001)

        prior_strength = 5.0
        shrinkage = (
            (n / (n + (brand_var / global_var) * prior_strength)) if n >= 0 else 1.0
        )
        brand_quality = shrinkage * brand_mean + (1.0 - shrinkage) * global_mean

    # Factor 2: Consistency
    std_dev = None
    if brand_analysis_row is not None and brand_analysis_row.get("std_dev") is not None:
        std_dev = brand_analysis_row["std_dev"]
    else:
        scores = [float(p.get("final_score") or 0.0) for p in brand_products]
        std_dev = pstdev(scores) if len(scores) > 1 else 0.0

    std_dev_f = float(std_dev) if std_dev is not None else 0.0
    consistency = 1.0 - min(std_dev_f / 0.20, 1.0)

    # Factor 3: Revenue Potential (within-universe)
    brand_revenue = sum(float(p.get("est_revenue") or 0.0) for p in brand_products)
    all_brand_revenues = [bg.total_revenue for bg in all_brands_in_universe]
    revenue_potential = percentile_rank_of(brand_revenue, all_brand_revenues)

    # Factor 4: Accessibility
    comp_scores = [p.get("competition_score") for p in brand_products]
    comp_scores_f = [float(x) for x in comp_scores if x is not None and str(x) != ""]
    accessibility = mean(comp_scores_f) if comp_scores_f else 0.5

    # Factor 5: Breadth
    breadth = min(len(brand_products) / 10.0, 1.0)

    # Factor 6: Risk profile
    clean_count = 0
    for p in brand_products:
        rm = p.get("risk_multiplier")
        rm_f = float(rm) if rm is not None and str(rm) != "" else 1.0
        if rm_f >= 0.99:
            clean_count += 1
    risk_profile = (clean_count / len(brand_products)) if brand_products else 0.0

    portfolio_fit = (
        weights.get("brand_quality", 0.30) * brand_quality
        + weights.get("consistency", 0.15) * consistency
        + weights.get("revenue_potential", 0.20) * revenue_potential
        + weights.get("accessibility", 0.15) * accessibility
        + weights.get("breadth", 0.10) * breadth
        + weights.get("risk_profile", 0.10) * risk_profile
    )

    return replace(
        brand_group,
        brand_quality=brand_quality,
        consistency=consistency,
        revenue_potential=revenue_potential,
        accessibility=accessibility,
        breadth=breadth,
        risk_profile=risk_profile,
        portfolio_fit_score=portfolio_fit,
    )
