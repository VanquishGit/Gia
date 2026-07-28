"""V2 filter predicate tests.

Tests the 5 backend predicates, the master dispatcher, and the 3-tier cascade.
Covers: boundary, null, missing-field (both allow_missing branches),
per-type validation, BooleanTriState 9 combinations, MultiSelect
allowed/excluded/mutual-exclusivity, Enum null/exact/unknown, TextSearch
contains/exact/starts_with, cascade propagation, and dispatcher type-tag routing.
"""

import pytest

from pcm_engine.core.filtering import (
    RejectionReason,
    apply_range_filter,
    apply_boolean_filter,
    apply_multiselect_filter,
    apply_enum_filter,
    apply_text_search_filter,
    apply_v2_filters,
)
from pcm_engine.schemas.enums import FilterType
from pcm_engine.schemas.filters_v2 import SerializedParameterFilter


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _product(asin: str = "B0001", **kwargs) -> dict:
    """Create a minimal product dict."""
    base = {"asin": asin}
    base.update(kwargs)
    return base


def _products_with_scores(scores: list[float]) -> list[dict]:
    """Create products with final_score values."""
    return [_product(asin=f"B{i:04d}", final_score=s) for i, s in enumerate(scores)]


# ===========================================================================
# Range filter tests
# ===========================================================================


class TestRangeFilter:
    def test_at_min_boundary(self):
        products = [_product(final_score=0.5)]
        eligible, rejected = apply_range_filter(products, "final_score", 0.5, 1.0)
        assert len(eligible) == 1
        assert len(rejected) == 0

    def test_at_max_boundary(self):
        products = [_product(final_score=1.0)]
        eligible, rejected = apply_range_filter(products, "final_score", 0.5, 1.0)
        assert len(eligible) == 1
        assert len(rejected) == 0

    def test_below_min(self):
        products = [_product(final_score=0.4)]
        eligible, rejected = apply_range_filter(products, "final_score", 0.5, 1.0)
        assert len(eligible) == 0
        assert len(rejected) == 1
        assert rejected[0].reason == RejectionReason.FAILED_PARAMETER_FILTER

    def test_above_max(self):
        products = [_product(final_score=1.1)]
        eligible, rejected = apply_range_filter(products, "final_score", 0.5, 1.0)
        assert len(eligible) == 0
        assert len(rejected) == 1

    def test_null_min_unbounded_below(self):
        products = [_product(final_score=-999.0)]
        eligible, rejected = apply_range_filter(products, "final_score", None, 1.0)
        assert len(eligible) == 1

    def test_null_max_unbounded_above(self):
        products = [_product(final_score=999.0)]
        eligible, rejected = apply_range_filter(products, "final_score", 0.5, None)
        assert len(eligible) == 1

    def test_both_null_passes_all(self):
        products = [_product(final_score=42.0)]
        eligible, rejected = apply_range_filter(products, "final_score", None, None)
        assert len(eligible) == 1
        assert len(rejected) == 0

    def test_missing_field_rejected_by_default(self):
        products = [_product()]  # no final_score
        eligible, rejected = apply_range_filter(products, "final_score", 0.5, 1.0)
        assert len(eligible) == 0
        assert rejected[0].reason == RejectionReason.MISSING_CRITICAL_DATA

    def test_missing_field_allowed_when_allow_missing(self):
        products = [_product()]
        eligible, rejected = apply_range_filter(
            products, "final_score", 0.5, 1.0, allow_missing=True
        )
        assert len(eligible) == 1
        assert len(rejected) == 0

    def test_looks_in_metrics_dict(self):
        products = [_product(metrics={"custom_metric": 0.8})]
        eligible, rejected = apply_range_filter(
            products, "custom_metric", 0.5, 1.0
        )
        assert len(eligible) == 1

    def test_nan_string_rejected(self):
        products = [_product(final_score="not_a_number")]
        eligible, rejected = apply_range_filter(products, "final_score", 0.5, 1.0)
        assert len(eligible) == 0
        assert rejected[0].reason == RejectionReason.MISSING_CRITICAL_DATA

    def test_string_numeric_coerced(self):
        products = [_product(final_score="0.8")]
        eligible, rejected = apply_range_filter(products, "final_score", 0.5, 1.0)
        assert len(eligible) == 1


# ===========================================================================
# Boolean tri-state filter tests (all 9 combinations from §11.1)
# ===========================================================================


class TestBooleanFilter:
    def test_filter_true_x_true(self):
        products = [_product(supply_risk=True)]
        e, r = apply_boolean_filter(products, "supply_risk", True)
        assert len(e) == 1 and len(r) == 0

    def test_filter_true_x_false(self):
        products = [_product(supply_risk=False)]
        e, r = apply_boolean_filter(products, "supply_risk", True)
        assert len(e) == 0 and len(r) == 1

    def test_filter_false_x_true(self):
        products = [_product(supply_risk=True)]
        e, r = apply_boolean_filter(products, "supply_risk", False)
        assert len(e) == 0 and len(r) == 1

    def test_filter_false_x_false(self):
        products = [_product(supply_risk=False)]
        e, r = apply_boolean_filter(products, "supply_risk", False)
        assert len(e) == 1 and len(r) == 0

    def test_filter_null_x_true(self):
        products = [_product(supply_risk=True)]
        e, r = apply_boolean_filter(products, "supply_risk", None)
        assert len(e) == 1 and len(r) == 0

    def test_filter_null_x_false(self):
        products = [_product(supply_risk=False)]
        e, r = apply_boolean_filter(products, "supply_risk", None)
        assert len(e) == 1 and len(r) == 0

    def test_filter_null_x_null(self):
        products = [_product()]  # missing supply_risk
        e, r = apply_boolean_filter(products, "supply_risk", None)
        assert len(e) == 1 and len(r) == 0

    def test_filter_true_x_null_missing(self):
        products = [_product()]  # missing supply_risk
        e, r = apply_boolean_filter(products, "supply_risk", True)
        assert len(e) == 0 and len(r) == 1

    def test_filter_true_x_null_allow_missing(self):
        products = [_product()]
        e, r = apply_boolean_filter(
            products, "supply_risk", True, allow_missing=True
        )
        assert len(e) == 1 and len(r) == 0

    def test_string_true_coerced(self):
        products = [_product(supply_risk="true")]
        e, r = apply_boolean_filter(products, "supply_risk", True)
        assert len(e) == 1

    def test_string_y_coerced(self):
        products = [_product(ip_concern="Y")]
        e, r = apply_boolean_filter(products, "ip_concern", True)
        assert len(e) == 1 and len(r) == 0

    def test_string_no_coerced(self):
        products = [_product(ip_concern="No")]
        e, r = apply_boolean_filter(products, "ip_concern", False)
        assert len(e) == 1 and len(r) == 0


# ===========================================================================
# MultiSelect filter tests
# ===========================================================================


class TestMultiSelectFilter:
    def test_both_empty_all_pass(self):
        products = [_product(brand="Nike")]
        e, r = apply_multiselect_filter(products, "brand", set(), set())
        assert len(e) == 1

    def test_allowed_match(self):
        products = [_product(brand="Nike")]
        e, r = apply_multiselect_filter(products, "brand", {"Nike", "Adidas"}, set())
        assert len(e) == 1

    def test_allowed_no_match(self):
        products = [_product(brand="Puma")]
        e, r = apply_multiselect_filter(products, "brand", {"Nike", "Adidas"}, set())
        assert len(e) == 0 and len(r) == 1

    def test_excluded_match(self):
        products = [_product(brand="Nike")]
        e, r = apply_multiselect_filter(products, "brand", set(), {"Nike"})
        assert len(e) == 0 and len(r) == 1

    def test_excluded_no_match(self):
        products = [_product(brand="Adidas")]
        e, r = apply_multiselect_filter(products, "brand", set(), {"Nike"})
        assert len(e) == 1

    def test_missing_field_rejected(self):
        products = [_product()]  # no brand
        e, r = apply_multiselect_filter(products, "brand", {"Nike"}, set())
        assert len(e) == 0
        assert r[0].reason == RejectionReason.MISSING_CRITICAL_DATA

    def test_missing_field_allowed(self):
        products = [_product()]
        e, r = apply_multiselect_filter(
            products, "brand", {"Nike"}, set(), allow_missing=True
        )
        assert len(e) == 1


# ===========================================================================
# Enum filter tests
# ===========================================================================


class TestEnumFilter:
    def test_null_passes_all(self):
        products = [_product(demand_class="STABLE")]
        e, r = apply_enum_filter(products, "demand_class", None)
        assert len(e) == 1

    def test_exact_match(self):
        products = [_product(demand_class="STABLE")]
        e, r = apply_enum_filter(products, "demand_class", "STABLE")
        assert len(e) == 1

    def test_no_match(self):
        products = [_product(demand_class="VOLATILE")]
        e, r = apply_enum_filter(products, "demand_class", "STABLE")
        assert len(e) == 0 and len(r) == 1

    def test_case_insensitive(self):
        products = [_product(demand_class="stable")]
        e, r = apply_enum_filter(products, "demand_class", "STABLE")
        assert len(e) == 1

    def test_missing_field_rejected(self):
        products = [_product()]
        e, r = apply_enum_filter(products, "demand_class", "STABLE")
        assert len(e) == 0

    def test_missing_field_allowed(self):
        products = [_product()]
        e, r = apply_enum_filter(
            products, "demand_class", "STABLE", allow_missing=True
        )
        assert len(e) == 1


# ===========================================================================
# Text search filter tests
# ===========================================================================


class TestTextSearchFilter:
    def test_null_query_passes_all(self):
        products = [_product(title="Widget A")]
        e, r = apply_text_search_filter(products, "title", None)
        assert len(e) == 1

    def test_short_query_passes_all(self):
        products = [_product(title="Widget A")]
        e, r = apply_text_search_filter(products, "title", "W")
        assert len(e) == 1  # min 2 chars not met

    def test_contains_match(self):
        products = [_product(title="Widget Alpha")]
        e, r = apply_text_search_filter(products, "title", "alpha", "contains")
        assert len(e) == 1

    def test_contains_no_match(self):
        products = [_product(title="Widget Alpha")]
        e, r = apply_text_search_filter(products, "title", "beta", "contains")
        assert len(e) == 0

    def test_exact_match(self):
        products = [_product(title="Widget Alpha")]
        e, r = apply_text_search_filter(products, "title", "widget alpha", "exact")
        assert len(e) == 1

    def test_exact_no_match(self):
        products = [_product(title="Widget Alpha")]
        e, r = apply_text_search_filter(products, "title", "widget", "exact")
        assert len(e) == 0

    def test_starts_with(self):
        products = [_product(title="Widget Alpha")]
        e, r = apply_text_search_filter(products, "title", "widget", "starts_with")
        assert len(e) == 1

    def test_missing_field_rejected(self):
        products = [_product()]
        e, r = apply_text_search_filter(products, "title", "widget")
        assert len(e) == 0


# ===========================================================================
# V2 dispatcher tests
# ===========================================================================


class TestApplyV2Filters:
    def test_empty_filters_passes_all(self):
        products = [_products_with_scores([0.8, 0.6, 0.3])]
        e, r = apply_v2_filters(products[0], [])
        assert len(e) == 3

    def test_range_filter_dispatched(self):
        products = _products_with_scores([0.8, 0.6, 0.3])
        filters = [
            SerializedParameterFilter(
                field_id="final_score",
                type=FilterType.RANGE_SCORE,
                min=0.5,
            )
        ]
        e, r = apply_v2_filters(products, filters)
        assert len(e) == 2  # 0.8 and 0.6

    def test_boolean_dispatched(self):
        products = [_product(supply_risk=True), _product(supply_risk=False)]
        filters = [
            SerializedParameterFilter(
                field_id="supply_risk",
                type=FilterType.BOOLEAN_TRISTATE,
                value=False,
            )
        ]
        e, r = apply_v2_filters(products, filters)
        assert len(e) == 1
        assert e[0]["supply_risk"] is False

    def test_multiselect_dispatched(self):
        products = [
            _product(brand="Nike"),
            _product(brand="Adidas"),
            _product(brand="Puma"),
        ]
        filters = [
            SerializedParameterFilter(
                field_id="brand",
                type=FilterType.MULTISELECT,
                excluded=["Puma"],
            )
        ]
        e, r = apply_v2_filters(products, filters)
        assert len(e) == 2

    def test_enum_dispatched(self):
        products = [
            _product(demand_class="STABLE"),
            _product(demand_class="VOLATILE"),
        ]
        filters = [
            SerializedParameterFilter(
                field_id="demand_class",
                type=FilterType.ENUM_SELECT,
                value="STABLE",
            )
        ]
        e, r = apply_v2_filters(products, filters)
        assert len(e) == 1

    def test_text_search_dispatched(self):
        products = [
            _product(title="Widget Alpha"),
            _product(title="Gadget Beta"),
        ]
        filters = [
            SerializedParameterFilter(
                field_id="title",
                type=FilterType.TEXT_SEARCH,
                value="widget",
                match_mode="contains",
            )
        ]
        e, r = apply_v2_filters(products, filters)
        assert len(e) == 1

    def test_multiple_filters_compose(self):
        products = [
            _product(asin="B001", final_score=0.9, brand="Nike", supply_risk=False),
            _product(asin="B002", final_score=0.4, brand="Nike", supply_risk=False),
            _product(asin="B003", final_score=0.8, brand="Puma", supply_risk=True),
        ]
        filters = [
            SerializedParameterFilter(
                field_id="final_score",
                type=FilterType.RANGE_SCORE,
                min=0.5,
            ),
            SerializedParameterFilter(
                field_id="brand",
                type=FilterType.MULTISELECT,
                excluded=["Puma"],
            ),
        ]
        e, r = apply_v2_filters(products, filters)
        assert len(e) == 1
        assert e[0]["asin"] == "B001"

    def test_unknown_type_rejected_by_schema(self):
        """Unknown type tag should be rejected at schema validation level."""
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            SerializedParameterFilter(
                field_id="final_score",
                type="unknown_type",
                min=0.5,
            )


# ===========================================================================
# Cascade integration tests
# ===========================================================================


class TestCascade:
    def test_category_exclusion_propagates(self):
        """Excluding a category removes all products in it."""
        products = [
            _product(asin="B001", category="Electronics"),
            _product(asin="B002", category="Clothing"),
            _product(asin="B003", category="Electronics"),
        ]
        cat_filters = [
            SerializedParameterFilter(
                field_id="category",
                type=FilterType.MULTISELECT,
                excluded=["Electronics"],
            )
        ]
        e, r = apply_v2_filters(products, cat_filters)
        assert len(e) == 1
        assert e[0]["category"] == "Clothing"

    def test_three_tier_cascade(self):
        """Category → brand → ASIN cascade narrows eligible set."""
        products = [
            _product(asin="B001", category="Electronics", brand="Apple", final_score=0.9),
            _product(asin="B002", category="Electronics", brand="Samsung", final_score=0.8),
            _product(asin="B003", category="Clothing", brand="Nike", final_score=0.7),
            _product(asin="B004", category="Electronics", brand="Apple", final_score=0.3),
        ]

        cat_filters = [
            SerializedParameterFilter(
                field_id="category",
                type=FilterType.MULTISELECT,
                excluded=["Clothing"],
            )
        ]
        brand_filters = [
            SerializedParameterFilter(
                field_id="brand",
                type=FilterType.MULTISELECT,
                excluded=["Samsung"],
            )
        ]
        asin_filters = [
            SerializedParameterFilter(
                field_id="final_score",
                type=FilterType.RANGE_SCORE,
                min=0.5,
            )
        ]

        # Step 1: category
        e1, r1 = apply_v2_filters(products, cat_filters)
        assert len(e1) == 3  # B003 removed

        # Step 2: brand
        e2, r2 = apply_v2_filters(e1, brand_filters)
        assert len(e2) == 2  # B002 removed

        # Step 3: asin
        e3, r3 = apply_v2_filters(e2, asin_filters)
        assert len(e3) == 1  # B004 removed (score 0.3 < 0.5)
        assert e3[0]["asin"] == "B001"


# ===========================================================================
# Property tests
# ===========================================================================


class TestProperties:
    def test_monotonicity(self):
        """Adding a filter constraint can only reduce the eligible set."""
        products = _products_with_scores([0.9, 0.7, 0.5, 0.3, 0.1])

        f1 = [
            SerializedParameterFilter(
                field_id="final_score",
                type=FilterType.RANGE_SCORE,
                min=0.3,
            )
        ]
        e1, _ = apply_v2_filters(products, f1)

        f2 = f1 + [
            SerializedParameterFilter(
                field_id="final_score",
                type=FilterType.RANGE_SCORE,
                max=0.8,
            )
        ]
        e2, _ = apply_v2_filters(products, f2)

        assert len(e2) <= len(e1)

    def test_idempotence(self):
        """Applying the same filter twice yields the same result."""
        products = _products_with_scores([0.9, 0.7, 0.5, 0.3])
        filters = [
            SerializedParameterFilter(
                field_id="final_score",
                type=FilterType.RANGE_SCORE,
                min=0.5,
            )
        ]
        e1, _ = apply_v2_filters(products, filters)
        e2, _ = apply_v2_filters(e1, filters)
        assert len(e2) == len(e1)
        assert {p["asin"] for p in e2} == {p["asin"] for p in e1}

    def test_subset(self):
        """Filtered set is always a subset of the original."""
        products = _products_with_scores([0.9, 0.7, 0.5, 0.3])
        original_asins = {p["asin"] for p in products}
        filters = [
            SerializedParameterFilter(
                field_id="final_score",
                type=FilterType.RANGE_SCORE,
                min=0.6,
            )
        ]
        e, _ = apply_v2_filters(products, filters)
        filtered_asins = {p["asin"] for p in e}
        assert filtered_asins.issubset(original_asins)

    def test_identity_filter(self):
        """Filter with all-null bounds passes everything."""
        products = _products_with_scores([0.9, 0.7, 0.5, 0.3])
        filters = [
            SerializedParameterFilter(
                field_id="final_score",
                type=FilterType.RANGE_SCORE,
            )
        ]
        e, _ = apply_v2_filters(products, filters)
        assert len(e) == len(products)

    def test_empty_dataset(self):
        """Filtering an empty dataset returns empty."""
        e, r = apply_v2_filters(
            [],
            [
                SerializedParameterFilter(
                    field_id="final_score",
                    type=FilterType.RANGE_SCORE,
                    min=0.5,
                )
            ],
        )
        assert len(e) == 0 and len(r) == 0

    def test_immutability(self):
        """Metrics are unchanged after filtering."""
        products = _products_with_scores([0.9, 0.7, 0.5])
        original_scores = {p["asin"]: p["final_score"] for p in products}
        filters = [
            SerializedParameterFilter(
                field_id="final_score",
                type=FilterType.RANGE_SCORE,
                min=0.6,
            )
        ]
        e, _ = apply_v2_filters(products, filters)
        for p in e:
            assert p["final_score"] == original_scores[p["asin"]]
