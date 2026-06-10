from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, Iterable, Mapping


class RejectionReason(StrEnum):
    EXCLUDED_CATEGORY = "excluded_category"
    EXCLUDED_BRAND = "excluded_brand"
    EXCLUDED_ASIN = "excluded_asin"
    EXCLUDED_VARIATION_FAMILY = "excluded_variation_family"
    EXCLUDED_APPROVAL_STATUS = "excluded_approval_status"
    EXCLUDED_DEMAND_CLASS = "excluded_demand_class"
    EXCLUDED_FLAG = "excluded_by_flag"
    FAILED_PARAMETER_FILTER = "failed_parameter_filter"
    MISSING_CRITICAL_DATA = "missing_critical_data"


@dataclass(frozen=True)
class ParameterRange:
    key: str
    min_value: float | None = None
    max_value: float | None = None


@dataclass(frozen=True)
class ExclusionFilters:
    """Hard exclusion and inclusion filters.

    Include lists are allowlists: if non-empty, only products matching the list
    are kept (everything else is rejected).

    Exclude lists are blocklists: matching products are rejected.

    Exclude takes priority — if a value appears in both include and exclude,
    the product is rejected.
    """

    # Include (allowlist) — None means "allow all", [] means "allow none"
    include_categories: list[str] | None = None
    include_brands: list[str] | None = None
    include_asins: list[str] | None = None

    # Exclude (blocklist)
    exclude_categories: list[str] = field(default_factory=list)
    exclude_brands: list[str] = field(default_factory=list)
    exclude_asins: list[str] = field(default_factory=list)
    exclude_variation_families: list[str] = field(default_factory=list)
    exclude_approval_statuses: list[str] = field(default_factory=list)
    exclude_demand_classes: list[str] = field(default_factory=list)
    exclude_flags: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class RejectedEntity:
    entity: dict[str, Any]
    reason: RejectionReason
    detail: str


def _lower_set(values: Iterable[str]) -> set[str]:
    return {v.strip().lower() for v in values if v is not None and str(v).strip() != ""}


def _plain_set(values: Iterable[str]) -> set[str]:
    return {v.strip() for v in values if v is not None and str(v).strip() != ""}


def apply_hard_exclusions(
    products: list[dict[str, Any]],
    exclusions: ExclusionFilters,
) -> tuple[list[dict[str, Any]], list[RejectedEntity]]:
    """Apply deterministic inclusion/exclusion cascade.

    Order:
      1. ASIN include/exclude
      2. Brand include/exclude
      3. Category include/exclude
      4. Variation family exclude
      5. Approval status exclude
      6. Demand class exclude
      7. Flag exclude
    """

    # Include sets (allowlists) — None means "all allowed"
    inc_asins = (
        _plain_set(exclusions.include_asins)
        if exclusions.include_asins is not None
        else None
    )
    inc_brands = (
        _lower_set(exclusions.include_brands)
        if exclusions.include_brands is not None
        else None
    )
    inc_cats = (
        _lower_set(exclusions.include_categories)
        if exclusions.include_categories is not None
        else None
    )

    # Exclude sets (blocklists)
    excl_asins = _plain_set(exclusions.exclude_asins)
    excl_brands = _lower_set(exclusions.exclude_brands)
    excl_cats = _lower_set(exclusions.exclude_categories)
    excl_vf = _plain_set(exclusions.exclude_variation_families)
    excl_approval = _lower_set(exclusions.exclude_approval_statuses)
    excl_demand = _lower_set(exclusions.exclude_demand_classes)
    excl_flags = [f for f in exclusions.exclude_flags if f]

    eligible: list[dict[str, Any]] = []
    rejected: list[RejectedEntity] = []

    for p in products:
        asin = str(p.get("asin") or "").strip()
        brand = str(p.get("brand") or "").strip().lower()
        root_category = (
            str(p.get("category") or p.get("root_category") or "").strip().lower()
        )
        vf = str(p.get("variation_family") or "").strip()
        approval = str(p.get("approval_status") or "").strip().lower()
        demand_class = str(p.get("demand_class") or "").strip().lower()

        rejection_reason: RejectionReason | None = None
        detail = ""

        # 1. ASIN checks
        if asin and asin in excl_asins:
            rejection_reason = RejectionReason.EXCLUDED_ASIN
            detail = asin
        elif inc_asins is not None and (not asin or asin not in inc_asins):
            rejection_reason = RejectionReason.EXCLUDED_ASIN
            detail = f"{asin} not in include list"

        # 2. Brand checks
        elif brand and brand in excl_brands:
            rejection_reason = RejectionReason.EXCLUDED_BRAND
            detail = p.get("brand") or ""
        elif inc_brands is not None and (not brand or brand not in inc_brands):
            rejection_reason = RejectionReason.EXCLUDED_BRAND
            detail = f"{p.get('brand', '')} not in include list"

        # 3. Category checks
        elif root_category and root_category in excl_cats:
            rejection_reason = RejectionReason.EXCLUDED_CATEGORY
            detail = p.get("category") or p.get("root_category") or ""
        elif inc_cats is not None and (not root_category or root_category not in inc_cats):
            rejection_reason = RejectionReason.EXCLUDED_CATEGORY
            detail = f"{p.get('category', '')} not in include list"

        # 4. Variation family exclude
        elif vf and vf in excl_vf:
            rejection_reason = RejectionReason.EXCLUDED_VARIATION_FAMILY
            detail = vf

        # 5. Approval status exclude
        elif approval and approval in excl_approval:
            rejection_reason = RejectionReason.EXCLUDED_APPROVAL_STATUS
            detail = p.get("approval_status") or ""

        # 6. Demand class exclude
        elif demand_class and demand_class in excl_demand:
            rejection_reason = RejectionReason.EXCLUDED_DEMAND_CLASS
            detail = p.get("demand_class") or ""

        # 7. Flag exclude
        else:
            flag_hit: str | None = None
            for flag_name in excl_flags:
                if bool(p.get(flag_name, False)):
                    flag_hit = flag_name
                    break
            if flag_hit is not None:
                rejection_reason = RejectionReason.EXCLUDED_FLAG
                detail = flag_hit

        if rejection_reason is None:
            eligible.append(p)
        else:
            rejected.append(
                RejectedEntity(entity=p, reason=rejection_reason, detail=detail)
            )

    return eligible, rejected


def apply_parameter_filters(
    products: list[dict[str, Any]],
    ranges: list[ParameterRange],
    *,
    allow_missing: bool = False,
) -> tuple[list[dict[str, Any]], list[RejectedEntity]]:
    """Apply numeric min/max constraints.

    Looks up values in both top-level product dict and nested ``metrics`` dict.

    If allow_missing=False and a product is missing a filtered key (None or blank),
    the product is rejected with MISSING_CRITICAL_DATA.

    Deterministic diagnostic: the first failing ParameterRange is used.
    """

    eligible: list[dict[str, Any]] = []
    rejected: list[RejectedEntity] = []

    for p in products:
        rejected_reason: RejectionReason | None = None
        detail = ""

        for r in ranges:
            # Look up in top-level first, then in metrics sub-dict
            raw = p.get(r.key)
            if raw is None or (isinstance(raw, str) and raw.strip() == ""):
                metrics = p.get("metrics")
                if isinstance(metrics, dict):
                    raw = metrics.get(r.key)

            if raw is None or (isinstance(raw, str) and raw.strip() == ""):
                if allow_missing:
                    continue
                rejected_reason = RejectionReason.MISSING_CRITICAL_DATA
                detail = r.key
                break

            try:
                value = float(raw)
            except (TypeError, ValueError):
                if allow_missing:
                    continue
                rejected_reason = RejectionReason.MISSING_CRITICAL_DATA
                detail = r.key
                break

            if r.min_value is not None and value < r.min_value:
                rejected_reason = RejectionReason.FAILED_PARAMETER_FILTER
                detail = f"{r.key} < {r.min_value} (got {value})"
                break
            if r.max_value is not None and value > r.max_value:
                rejected_reason = RejectionReason.FAILED_PARAMETER_FILTER
                detail = f"{r.key} > {r.max_value} (got {value})"
                break

        if rejected_reason is None:
            eligible.append(p)
        else:
            rejected.append(
                RejectedEntity(entity=p, reason=rejected_reason, detail=detail)
            )

    return eligible, rejected
