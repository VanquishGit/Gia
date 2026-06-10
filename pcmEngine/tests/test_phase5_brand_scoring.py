from __future__ import annotations

from pcm_engine.core.brand_scoring import (
    compute_brand_portfolio_fit,
    percentile_rank_of,
)
from pcm_engine.core.grouping import BrandGroup


DEFAULT_WEIGHTS = {
    "brand_quality": 0.30,
    "consistency": 0.15,
    "revenue_potential": 0.20,
    "accessibility": 0.15,
    "breadth": 0.10,
    "risk_profile": 0.10,
}


def test_percentile_rank_single_value_returns_half() -> None:
    assert percentile_rank_of(10.0, [10.0]) == 0.5


def test_revenue_potential_within_universe() -> None:
    # Universe brand revenues: A=100, B=200, C=300
    # percentile_rank counts strictly less / (n-1)
    assert percentile_rank_of(100, [100, 200, 300]) == 0 / 2
    assert percentile_rank_of(200, [100, 200, 300]) == 1 / 2
    assert percentile_rank_of(300, [100, 200, 300]) == 2 / 2


def test_compute_fit_score_uses_formula_and_risk_profile() -> None:
    # Create products for two brands in a universe.
    a_products = [
        {
            "final_score": 0.8,
            "est_revenue": 100,
            "competition_score": 0.6,
            "risk_multiplier": 1.0,
        },
        {
            "final_score": 0.7,
            "est_revenue": 0,
            "competition_score": 0.8,
            "risk_multiplier": 0.5,
        },
    ]

    b_products = [
        {
            "final_score": 0.2,
            "est_revenue": 250,
            "competition_score": 0.4,
            "risk_multiplier": 1.0,
        }
    ]

    all_brands = [
        BrandGroup(
            brand_name="A",
            products=a_products,
            eligible_product_count=2,
            total_revenue=100,
            avg_risk=0.75,
        ),
        BrandGroup(
            brand_name="B",
            products=b_products,
            eligible_product_count=1,
            total_revenue=250,
            avg_risk=1.0,
        ),
    ]

    # Force brand_analysis_row to provide brand_quality and std_dev
    a_analysis = {"brand_score": 0.9, "std_dev": 0.10}
    b_analysis = {"brand_score": 0.1, "std_dev": 0.0}

    a_group = compute_brand_portfolio_fit(
        brand_products=a_products,
        all_brands_in_universe=all_brands,
        brand_group=all_brands[0],
        brand_analysis_row=a_analysis,
        weights=DEFAULT_WEIGHTS,
    )

    b_group = compute_brand_portfolio_fit(
        brand_products=b_products,
        all_brands_in_universe=all_brands,
        brand_group=all_brands[1],
        brand_analysis_row=b_analysis,
        weights=DEFAULT_WEIGHTS,
    )

    # Check key components roughly.
    # A revenue_potential: values=[100,250]; count_below(A)=0 => 0/(1)=0
    assert a_group.revenue_potential == 0.0
    # B revenue_potential: count_below=1 => 1/1=1
    assert b_group.revenue_potential == 1.0

    # A accessibility = mean(0.6,0.8)=0.7
    assert abs(a_group.accessibility - 0.7) < 1e-9
    # A breadth = min(2/10,1)=0.2
    assert abs(a_group.breadth - 0.2) < 1e-9
    # A risk_profile clean_count = 1/2 (risk_multiplier>=0.99 only first)
    assert abs(a_group.risk_profile - 0.5) < 1e-9

    # B breadth = 0.1, risk_profile=1.0, accessibility=0.4
    assert abs(b_group.breadth - 0.1) < 1e-9
    assert abs(b_group.risk_profile - 1.0) < 1e-9
    assert abs(b_group.accessibility - 0.4) < 1e-9

    # Deterministic overall scores
    assert 0.0 <= a_group.portfolio_fit_score <= 1.0
    assert 0.0 <= b_group.portfolio_fit_score <= 1.0
