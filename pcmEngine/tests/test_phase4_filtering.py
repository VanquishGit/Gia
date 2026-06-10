from __future__ import annotations

from pcm_engine.core.filtering import (
    ExclusionFilters,
    ParameterRange,
    RejectionReason,
    apply_hard_exclusions,
    apply_parameter_filters,
)


def _p(**kwargs):
    return kwargs


def test_apply_hard_exclusions_excluded_asins_first() -> None:
    products = [
        _p(
            asin="A1",
            brand="Nike",
            category="Beauty",
            variation_family="VF1",
            approval_status="Approved",
            demand_class="STABLE",
        ),
        _p(
            asin="A2",
            brand="Adidas",
            category="Beauty",
            variation_family="VF1",
            approval_status="Approved",
            demand_class="STABLE",
        ),
    ]
    exclusions = ExclusionFilters(
        exclude_brands=["Nike"],
        exclude_asins=["A1"],
    )

    eligible, rejected = apply_hard_exclusions(products, exclusions)
    assert len(eligible) == 1
    assert eligible[0]["asin"] == "A2"

    assert len(rejected) == 1
    assert rejected[0].entity["asin"] == "A1"
    assert rejected[0].reason == RejectionReason.EXCLUDED_ASIN


def test_apply_hard_exclusions_excluded_brand_case_insensitive() -> None:
    products = [
        _p(
            asin="A1",
            brand="niKe",
            category="Beauty",
            variation_family="VF1",
            approval_status="Approved",
            demand_class="STABLE",
        )
    ]
    exclusions = ExclusionFilters(
        exclude_brands=["Nike"],
    )

    eligible, rejected = apply_hard_exclusions(products, exclusions)
    assert not eligible
    assert len(rejected) == 1
    assert rejected[0].reason == RejectionReason.EXCLUDED_BRAND


def test_apply_hard_exclusions_excluded_category() -> None:
    products = [
        _p(
            asin="A1",
            brand="Nike",
            category="Beauty",
            variation_family="VF1",
            approval_status="Approved",
            demand_class="STABLE",
        )
    ]
    exclusions = ExclusionFilters(
        exclude_categories=["beauty"],
    )

    eligible, rejected = apply_hard_exclusions(products, exclusions)
    assert not eligible
    assert rejected[0].reason == RejectionReason.EXCLUDED_CATEGORY


def test_apply_hard_exclusions_excluded_variation_family() -> None:
    products = [
        _p(
            asin="A1",
            brand="Nike",
            category="Beauty",
            variation_family="VF1",
            approval_status="Approved",
            demand_class="STABLE",
        )
    ]
    exclusions = ExclusionFilters(
        exclude_variation_families=["VF1"],
    )

    eligible, rejected = apply_hard_exclusions(products, exclusions)
    assert not eligible
    assert rejected[0].reason == RejectionReason.EXCLUDED_VARIATION_FAMILY


def test_apply_hard_exclusions_excluded_approval_status() -> None:
    products = [
        _p(
            asin="A1",
            brand="Nike",
            category="Beauty",
            variation_family="VF1",
            approval_status="Approved",
            demand_class="STABLE",
        )
    ]
    exclusions = ExclusionFilters(
        exclude_approval_statuses=["approved"],
    )

    eligible, rejected = apply_hard_exclusions(products, exclusions)
    assert not eligible
    assert rejected[0].reason == RejectionReason.EXCLUDED_APPROVAL_STATUS


def test_apply_hard_exclusions_excluded_demand_class() -> None:
    products = [
        _p(
            asin="A1",
            brand="Nike",
            category="Beauty",
            variation_family="VF1",
            approval_status="Approved",
            demand_class="STABLE",
        )
    ]
    exclusions = ExclusionFilters(
        exclude_demand_classes=["stable"],
    )

    eligible, rejected = apply_hard_exclusions(products, exclusions)
    assert not eligible
    assert rejected[0].reason == RejectionReason.EXCLUDED_DEMAND_CLASS


def test_apply_hard_exclusions_excluded_by_flag_first_truthy() -> None:
    products = [
        _p(
            asin="A1",
            brand="Nike",
            category="Beauty",
            variation_family="VF1",
            approval_status="Approved",
            demand_class="STABLE",
            pl_flag=True,
            heat_sensitive=True,
        )
    ]
    exclusions = ExclusionFilters(
        exclude_flags=["pl_flag", "heat_sensitive"],
    )

    eligible, rejected = apply_hard_exclusions(products, exclusions)
    assert not eligible
    assert len(rejected) == 1
    assert rejected[0].reason == RejectionReason.EXCLUDED_FLAG
    assert rejected[0].detail == "pl_flag"


def test_apply_hard_exclusions_empty_include_categories_rejects_all() -> None:
    products = [
        _p(asin="A1", brand="Nike", category="Beauty"),
        _p(asin="A2", brand="Adidas", category="Toys"),
    ]
    exclusions = ExclusionFilters(include_categories=[])

    eligible, rejected = apply_hard_exclusions(products, exclusions)
    assert not eligible
    assert len(rejected) == 2


def test_apply_hard_exclusions_include_categories() -> None:
    """Include list: only products in the allowlist survive."""
    products = [
        _p(asin="A1", brand="Nike", category="Beauty"),
        _p(asin="A2", brand="Adidas", category="Toys"),
        _p(asin="A3", brand="Puma", category="Electronics"),
    ]
    exclusions = ExclusionFilters(
        include_categories=["Beauty", "Toys"],
    )
    eligible, rejected = apply_hard_exclusions(products, exclusions)
    assert len(eligible) == 2
    assert {p["asin"] for p in eligible} == {"A1", "A2"}
    assert len(rejected) == 1
    assert rejected[0].reason == RejectionReason.EXCLUDED_CATEGORY


def test_apply_hard_exclusions_include_brands() -> None:
    """Include list: only matching brands survive."""
    products = [
        _p(asin="A1", brand="Nike", category="Beauty"),
        _p(asin="A2", brand="Adidas", category="Beauty"),
    ]
    exclusions = ExclusionFilters(
        include_brands=["Nike"],
    )
    eligible, rejected = apply_hard_exclusions(products, exclusions)
    assert len(eligible) == 1
    assert eligible[0]["brand"] == "Nike"


def test_apply_parameter_filters_min_only() -> None:
    products = [_p(asin="A1", bb_price=10.0), _p(asin="A2", bb_price=9.0)]
    ranges = [ParameterRange(key="bb_price", min_value=10.0, max_value=None)]

    eligible, rejected = apply_parameter_filters(products, ranges)
    assert len(eligible) == 1
    assert eligible[0]["asin"] == "A1"
    assert rejected[0].reason == RejectionReason.FAILED_PARAMETER_FILTER


def test_apply_parameter_filters_max_only() -> None:
    products = [_p(asin="A1", bb_price=10.0), _p(asin="A2", bb_price=11.0)]
    ranges = [ParameterRange(key="bb_price", min_value=None, max_value=10.0)]

    eligible, rejected = apply_parameter_filters(products, ranges)
    assert len(eligible) == 1
    assert eligible[0]["asin"] == "A1"
    assert rejected[0].reason == RejectionReason.FAILED_PARAMETER_FILTER


def test_apply_parameter_filters_min_and_max_first_fail() -> None:
    products = [_p(asin="A1", bb_price=5.0)]
    ranges = [
        ParameterRange(key="bb_price", min_value=10.0, max_value=None),
        ParameterRange(key="bb_price", min_value=None, max_value=20.0),
    ]

    eligible, rejected = apply_parameter_filters(products, ranges)
    assert not eligible
    assert len(rejected) == 1
    assert rejected[0].reason == RejectionReason.FAILED_PARAMETER_FILTER
    assert "bb_price" in rejected[0].detail
    assert "<" in rejected[0].detail


def test_apply_parameter_filters_missing_data_excluded_by_default() -> None:
    products = [_p(asin="A1", bb_price=None), _p(asin="A2")]  # missing key
    ranges = [ParameterRange(key="bb_price", min_value=1.0, max_value=10.0)]

    eligible, rejected = apply_parameter_filters(products, ranges)
    assert not eligible
    assert len(rejected) == 2
    assert all(r.reason == RejectionReason.MISSING_CRITICAL_DATA for r in rejected)


def test_apply_parameter_filters_missing_data_allowed_when_allow_missing_true() -> None:
    products = [_p(asin="A1", bb_price=None), _p(asin="A2")]  # missing key
    ranges = [ParameterRange(key="bb_price", min_value=1.0, max_value=10.0)]

    eligible, rejected = apply_parameter_filters(products, ranges, allow_missing=True)
    assert len(eligible) == 2
    assert not rejected


def test_apply_parameter_filters_looks_in_metrics_dict() -> None:
    """Parameter filters should also check the nested metrics dict."""
    products = [
        _p(asin="A1", metrics={"competition_score": 0.8}),
        _p(asin="A2", metrics={"competition_score": 0.3}),
    ]
    ranges = [ParameterRange(key="competition_score", min_value=0.5)]

    eligible, rejected = apply_parameter_filters(products, ranges)
    assert len(eligible) == 1
    assert eligible[0]["asin"] == "A1"
