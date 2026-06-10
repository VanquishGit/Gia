from __future__ import annotations

from pcm_engine.core.grouping import BrandGroup
from pcm_engine.core.ranking import greedy_select, rank_brands


def test_rank_brands_tie_breaking_order() -> None:
    # Two brands tie on portfolio_fit_score at 4 decimals.
    b1 = BrandGroup(
        brand_name="Zeta",
        products=[],
        eligible_product_count=5,
        total_revenue=100,
        avg_risk=0.2,
        brand_quality=0.9,
        portfolio_fit_score=0.60004,
    )
    b2 = BrandGroup(
        brand_name="Alpha",
        products=[],
        eligible_product_count=5,
        total_revenue=100,
        avg_risk=0.2,
        brand_quality=0.9,
        portfolio_fit_score=0.60003,
    )

    # portfolio_fit_score rounds to 0.6000 for both; brand_quality same; then eligible count same;
    # total_revenue same; avg_risk same; then alphabetical brand_name.
    ranked = rank_brands([b1, b2])
    assert [b.brand_name for b in ranked] == ["Alpha", "Zeta"]


def test_greedy_select_respects_max_brands_and_budget_and_concentration() -> None:
    # ranked brands order: B1 then B2 then B3
    # estimated_cost = sum(bb_price) * discount * moq
    # use moq=10, discount=0.5 => multiplier=5
    # B1: bb_price sum=50 => cost=250
    # B2: bb_price sum=30 => cost=150
    # B3: bb_price sum=100 => cost=500
    b1 = BrandGroup(
        brand_name="B1",
        products=[
            {"bb_price": 10, "final_score": 0.7},
            {"bb_price": 40, "final_score": 0.6},
        ],
        eligible_product_count=2,
        total_revenue=0,
        avg_risk=1.0,
        portfolio_fit_score=0.9,
        brand_quality=0.9,
    )
    b2 = BrandGroup(
        brand_name="B2",
        products=[
            {"bb_price": 10, "final_score": 0.7},
            {"bb_price": 20, "final_score": 0.6},
        ],
        eligible_product_count=2,
        total_revenue=0,
        avg_risk=1.0,
        portfolio_fit_score=0.8,
        brand_quality=0.8,
    )
    b3 = BrandGroup(
        brand_name="B3",
        products=[{"bb_price": 100, "final_score": 0.7}],
        eligible_product_count=1,
        total_revenue=0,
        avg_risk=1.0,
        portfolio_fit_score=0.7,
        brand_quality=0.7,
    )

    selected, rejected = greedy_select(
        [b1, b2, b3],
        budget_per_portfolio=300.0,
        budget_reserve_pct=0.0,
        purchase_discount=0.5,
        moq=10,
        max_brands=2,
        max_brand_concentration=0.8,
    )

    # With discount*moq multiplier=0.5*10=5:
    # B1 cost= (10+40)*5=250
    # B2 cost= (10+20)*5=150
    # B3 cost= (100)*5=500
    # remaining_budget starts at 300.
    # Greedy picks first feasible brand encountered in ranked order.
    # B1 is feasible by budget (250<=300) and concentration (250/300=0.833 > 0.8) => actually rejected by concentration.
    # Therefore B2 is selected, B3 rejected by budget.
    assert [b.brand_name for b in selected] == ["B2"]
    assert any(
        code in {"CONCENTRATION_LIMIT", "BUDGET_EXHAUSTED"} for _, code in rejected
    )


def test_greedy_select_skips_expensive_takes_cheap() -> None:
    # Ensure it doesn't stop after first reject.
    # Budget 400: remaining 400.
    # B1 cost 450 => reject budget exhausted
    # B2 cost 100 => select
    b1 = BrandGroup(
        brand_name="Expensive",
        products=[{"bb_price": 90, "final_score": 0.7}],
        eligible_product_count=1,
        total_revenue=0,
        avg_risk=1.0,
        portfolio_fit_score=0.9,
        brand_quality=0.9,
    )
    b2 = BrandGroup(
        brand_name="Cheap",
        products=[{"bb_price": 20, "final_score": 0.6}],
        eligible_product_count=1,
        total_revenue=0,
        avg_risk=1.0,
        portfolio_fit_score=0.8,
        brand_quality=0.8,
    )

    selected, rejected = greedy_select(
        [b1, b2],
        budget_per_portfolio=400.0,
        budget_reserve_pct=0.0,
        purchase_discount=0.5,
        moq=10,
        max_brands=3,
        max_brand_concentration=1.0,
    )
    assert [b.brand_name for b in selected] == ["Cheap"]
    assert any(
        bg.brand_name == "Expensive" and code == "BUDGET_EXHAUSTED"
        for bg, code in rejected
    )
