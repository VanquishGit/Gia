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


# ===========================================================================
# V2 typed filter predicates
# ===========================================================================


def _get_field_value(product: dict[str, Any], field_id: str) -> Any:
    """Look up a field value in top-level dict first, then nested metrics dict."""
    raw = product.get(field_id)
    if raw is not None and not (isinstance(raw, str) and raw.strip() == ""):
        return raw
    metrics = product.get("metrics")
    if isinstance(metrics, dict):
        return metrics.get(field_id)
    return None


def apply_range_filter(
    products: list[dict[str, Any]],
    field_id: str,
    min_val: float | None,
    max_val: float | None,
    *,
    allow_missing: bool = False,
) -> tuple[list[dict[str, Any]], list[RejectedEntity]]:
    """Numeric range predicate: (min = ∅ ∨ x ≥ min) ∧ (max = ∅ ∨ x ≤ max)."""
    if min_val is None and max_val is None:
        return list(products), []

    eligible: list[dict[str, Any]] = []
    rejected: list[RejectedEntity] = []

    for p in products:
        raw = _get_field_value(p, field_id)
        if raw is None or (isinstance(raw, str) and raw.strip() == ""):
            if allow_missing:
                eligible.append(p)
            else:
                rejected.append(RejectedEntity(
                    entity=p,
                    reason=RejectionReason.MISSING_CRITICAL_DATA,
                    detail=field_id,
                ))
            continue

        try:
            value = float(raw)
        except (TypeError, ValueError):
            if allow_missing:
                eligible.append(p)
            else:
                rejected.append(RejectedEntity(
                    entity=p,
                    reason=RejectionReason.MISSING_CRITICAL_DATA,
                    detail=field_id,
                ))
            continue

        if min_val is not None and value < min_val:
            rejected.append(RejectedEntity(
                entity=p,
                reason=RejectionReason.FAILED_PARAMETER_FILTER,
                detail=f"{field_id} < {min_val} (got {value})",
            ))
        elif max_val is not None and value > max_val:
            rejected.append(RejectedEntity(
                entity=p,
                reason=RejectionReason.FAILED_PARAMETER_FILTER,
                detail=f"{field_id} > {max_val} (got {value})",
            ))
        else:
            eligible.append(p)

    return eligible, rejected


def apply_boolean_filter(
    products: list[dict[str, Any]],
    field_id: str,
    value: bool | None,
    *,
    allow_missing: bool = False,
) -> tuple[list[dict[str, Any]], list[RejectedEntity]]:
    """Tri-state boolean predicate.

    value=None → all pass (Any); value=True → only true passes;
    value=False → only false passes.
    """
    if value is None:
        return list(products), []

    eligible: list[dict[str, Any]] = []
    rejected: list[RejectedEntity] = []

    for p in products:
        raw = _get_field_value(p, field_id)
        if raw is None:
            if allow_missing:
                eligible.append(p)
            else:
                # Missing field + filter=true → fail; filter=false → fail
                # (strict value required)
                rejected.append(RejectedEntity(
                    entity=p,
                    reason=RejectionReason.FAILED_PARAMETER_FILTER,
                    detail=f"{field_id}: missing boolean (filter={value})",
                ))
            continue

        # Coerce to bool
        try:
            if isinstance(raw, str):
                bool_val = raw.strip().lower() in ("true", "1", "yes")
            else:
                bool_val = bool(raw)
        except (TypeError, ValueError):
            if allow_missing:
                eligible.append(p)
            else:
                rejected.append(RejectedEntity(
                    entity=p,
                    reason=RejectionReason.MISSING_CRITICAL_DATA,
                    detail=field_id,
                ))
            continue

        if bool_val == value:
            eligible.append(p)
        else:
            rejected.append(RejectedEntity(
                entity=p,
                reason=RejectionReason.FAILED_PARAMETER_FILTER,
                detail=f"{field_id}={bool_val} (filter={value})",
            ))

    return eligible, rejected


def apply_multiselect_filter(
    products: list[dict[str, Any]],
    field_id: str,
    allowed: set[str] | None,
    excluded: set[str] | None,
    *,
    allow_missing: bool = False,
) -> tuple[list[dict[str, Any]], list[RejectedEntity]]:
    """Allow/block predicate: (allowed=∅ ∨ x ∈ allowed) ∧ x ∉ excluded."""
    allowed_set = allowed or set()
    excluded_set = excluded or set()
    if not allowed_set and not excluded_set:
        return list(products), []

    eligible: list[dict[str, Any]] = []
    rejected: list[RejectedEntity] = []

    for p in products:
        raw = _get_field_value(p, field_id)
        if raw is None or (isinstance(raw, str) and raw.strip() == ""):
            if allow_missing:
                eligible.append(p)
            else:
                rejected.append(RejectedEntity(
                    entity=p,
                    reason=RejectionReason.MISSING_CRITICAL_DATA,
                    detail=field_id,
                ))
            continue

        val = str(raw).strip()

        # Check excluded first (exclude takes priority)
        if val in excluded_set or val.lower() in {v.lower() for v in excluded_set}:
            rejected.append(RejectedEntity(
                entity=p,
                reason=RejectionReason.FAILED_PARAMETER_FILTER,
                detail=f"{field_id}={val} is excluded",
            ))
        # Check allowed (empty = all allowed)
        elif allowed_set and val not in allowed_set and val.lower() not in {v.lower() for v in allowed_set}:
            rejected.append(RejectedEntity(
                entity=p,
                reason=RejectionReason.FAILED_PARAMETER_FILTER,
                detail=f"{field_id}={val} not in allowed set",
            ))
        else:
            eligible.append(p)

    return eligible, rejected


def apply_enum_filter(
    products: list[dict[str, Any]],
    field_id: str,
    value: str | None,
    *,
    allow_missing: bool = False,
) -> tuple[list[dict[str, Any]], list[RejectedEntity]]:
    """Single-select enum predicate. null → all pass; value → exact match."""
    if value is None:
        return list(products), []

    eligible: list[dict[str, Any]] = []
    rejected: list[RejectedEntity] = []

    for p in products:
        raw = _get_field_value(p, field_id)
        if raw is None or (isinstance(raw, str) and raw.strip() == ""):
            if allow_missing:
                eligible.append(p)
            else:
                rejected.append(RejectedEntity(
                    entity=p,
                    reason=RejectionReason.MISSING_CRITICAL_DATA,
                    detail=field_id,
                ))
            continue

        val = str(raw).strip()
        # Case-insensitive comparison for enum values
        if val.lower() == value.lower():
            eligible.append(p)
        else:
            rejected.append(RejectedEntity(
                entity=p,
                reason=RejectionReason.FAILED_PARAMETER_FILTER,
                detail=f"{field_id}={val} != {value}",
            ))

    return eligible, rejected


def apply_text_search_filter(
    products: list[dict[str, Any]],
    field_id: str,
    query: str | None,
    match_mode: str = "contains",
    *,
    allow_missing: bool = False,
) -> tuple[list[dict[str, Any]], list[RejectedEntity]]:
    """Text search predicate. query=None → all pass. Min 2 chars enforced."""
    if query is None or len(query.strip()) < 2:
        return list(products), []

    q = query.strip().lower()
    eligible: list[dict[str, Any]] = []
    rejected: list[RejectedEntity] = []

    for p in products:
        raw = _get_field_value(p, field_id)
        if raw is None or (isinstance(raw, str) and raw.strip() == ""):
            if allow_missing:
                eligible.append(p)
            else:
                rejected.append(RejectedEntity(
                    entity=p,
                    reason=RejectionReason.MISSING_CRITICAL_DATA,
                    detail=field_id,
                ))
            continue

        val = str(raw).strip().lower()

        match = False
        if match_mode == "exact":
            match = val == q
        elif match_mode == "starts_with":
            match = val.startswith(q)
        else:  # contains
            match = q in val

        if match:
            eligible.append(p)
        else:
            rejected.append(RejectedEntity(
                entity=p,
                reason=RejectionReason.FAILED_PARAMETER_FILTER,
                detail=f"{field_id}: '{val}' did not match '{query}' ({match_mode})",
            ))

    return eligible, rejected


# ---------------------------------------------------------------------------
# V2 master dispatcher
# ---------------------------------------------------------------------------


def apply_v2_filters(
    products: list[dict[str, Any]],
    filters: list["SerializedParameterFilter"],  # noqa: F821
) -> tuple[list[dict[str, Any]], list[RejectedEntity]]:
    """Apply all V2 typed filters sequentially.

    Thin dispatcher: switches on filter.type tag, calls the appropriate
    predicate. Operates on plain dicts for performance.
    """
    # Import here to avoid circular import at module level
    from ..schemas.filters_v2 import SerializedParameterFilter

    if not filters:
        return list(products), []

    current = list(products)
    all_rejected: list[RejectedEntity] = []

    for f in filters:
        ftype = f.type
        am = f.allow_missing

        if ftype in (
            "range_numeric",
            "range_currency",
            "range_percentage",
            "range_score",
        ):
            current, rej = apply_range_filter(
                current, f.field_id, f.min, f.max, allow_missing=am
            )
        elif ftype == "boolean_tristate":
            bool_val = f.value if isinstance(f.value, bool) else None
            current, rej = apply_boolean_filter(
                current, f.field_id, bool_val, allow_missing=am
            )
        elif ftype == "multiselect":
            allowed = set(f.allowed) if f.allowed else None
            excluded = set(f.excluded) if f.excluded else None
            current, rej = apply_multiselect_filter(
                current, f.field_id, allowed, excluded, allow_missing=am
            )
        elif ftype == "enum_select":
            str_val = f.value if isinstance(f.value, str) else None
            current, rej = apply_enum_filter(
                current, f.field_id, str_val, allow_missing=am
            )
        elif ftype == "text_search":
            str_query = f.value if isinstance(f.value, str) else None
            mode = f.match_mode or "contains"
            current, rej = apply_text_search_filter(
                current, f.field_id, str_query, mode, allow_missing=am
            )
        else:
            # Unknown type — skip with no rejection
            continue

        all_rejected.extend(rej)

    return current, all_rejected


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
