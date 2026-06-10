from __future__ import annotations

from pcm_engine.core.grouping import (
    group_brands_in_universe,
    group_products_into_universes,
)


def test_group_by_category() -> None:
    products = [
        {"category": "Beauty", "subcategory": "Moisturisers", "brand": "A"},
        {"category": "Beauty", "subcategory": "Serums", "brand": "B"},
        {"category": "Computers", "subcategory": "RAM", "brand": "A"},
    ]

    universes = group_products_into_universes(
        products, portfolio_level="category", portfolio_filter=None
    )
    assert set(universes.keys()) == {"Beauty", "Computers"}
    assert len(universes["Beauty"]) == 2
    assert len(universes["Computers"]) == 1


def test_group_by_subcategory_with_uncategorised() -> None:
    products = [
        {"category": "Beauty", "subcategory": "Moisturisers", "brand": "A"},
        {"category": "Beauty", "subcategory": "", "brand": "B"},
        {"category": "Beauty", "subcategory": None, "brand": "C"},
    ]

    universes = group_products_into_universes(
        products, portfolio_level="subcategory", portfolio_filter=None
    )
    assert set(universes.keys()) == {"Moisturisers", "Uncategorised"}
    assert len(universes["Moisturisers"]) == 1
    assert len(universes["Uncategorised"]) == 2


def test_portfolio_filter_restricts_universes() -> None:
    products = [
        {"category": "Beauty", "subcategory": "Moisturisers", "brand": "A"},
        {"category": "Computers", "subcategory": "RAM", "brand": "A"},
    ]

    universes = group_products_into_universes(
        products, portfolio_level="category", portfolio_filter=["Beauty"]
    )
    assert set(universes.keys()) == {"Beauty"}


def test_group_brands_in_universe_precomputes_counts_and_revenue() -> None:
    products = [
        {"brand": "Nike", "est_revenue": 100, "risk_multiplier": 1.0},
        {"brand": "Nike", "est_revenue": 50, "risk_multiplier": 0.8},
        {"brand": "Adidas", "est_revenue": 200, "risk_multiplier": 1.0},
    ]

    groups = group_brands_in_universe(products)
    assert {g.brand_name for g in groups} == {"Nike", "Adidas"}
    nike = next(g for g in groups if g.brand_name == "Nike")
    assert nike.eligible_product_count == 2
    assert nike.total_revenue == 150
    # avg risk = (1.0 + 0.8) / 2 = 0.9
    assert abs(nike.avg_risk - 0.9) < 1e-9
