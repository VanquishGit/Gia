from __future__ import annotations

import math
from typing import Any, Iterable

import numpy as np

from ..schemas.workbook import ColumnMetadata


def _non_null_floats(values: Iterable[float | int | None]) -> list[float]:

    out: list[float] = []
    for v in values:
        if v is None:
            continue
        try:
            f = float(v)
        except (TypeError, ValueError):
            continue
        if math.isnan(f):
            continue
        out.append(f)
    return out


def _stats(values: list[float]) -> dict[str, float]:
    arr = np.array(values, dtype=float)
    return {
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
        "mean": float(np.mean(arr)),
        "median": float(np.median(arr)),
        "std_dev": float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0,
        "p5": float(np.percentile(arr, 5)),
        "p25": float(np.percentile(arr, 25)),
        "p50": float(np.percentile(arr, 50)),
        "p75": float(np.percentile(arr, 75)),
        "p95": float(np.percentile(arr, 95)),
    }


def build_numeric_column_metadata(
    field_id: str,
    label: str,
    values: Iterable[float | int | None],
    *,
    field_type: str = "number",
) -> ColumnMetadata:
    vals = _non_null_floats(values)
    total = 0
    null_count = 0
    for v in values:
        total += 1
        if v is None or (isinstance(v, float) and math.isnan(v)):
            null_count += 1

    if not vals:
        return ColumnMetadata(
            field_id=field_id,
            label=label,
            field_type=field_type,
            count=0,
            missing_count=total,
        )

    s = _stats(vals)
    return ColumnMetadata(
        field_id=field_id,
        label=label,
        field_type=field_type,
        count=len(vals),
        missing_count=null_count,
        min=s["min"],
        max=s["max"],
        mean=s["mean"],
        p5=s["p5"],
        p25=s["p25"],
        p50=s["p50"],
        p75=s["p75"],
        p95=s["p95"],
    )


# ---------------------------------------------------------------------------
# V2 option-building helpers
# ---------------------------------------------------------------------------


def build_field_options(
    products: list[dict[str, Any]],
    field_id: str,
    *,
    search: str | None = None,
    page: int = 1,
    page_size: int = 50,
) -> tuple[list[str], int]:
    """Extract distinct non-empty string values for a field from product dicts.

    Returns (paginated_options, total_distinct_count).
    Looks in top-level dict first, then nested metrics dict.
    """
    seen: set[str] = set()
    for p in products:
        raw = p.get(field_id)
        if raw is None or (isinstance(raw, str) and raw.strip() == ""):
            metrics = p.get("metrics")
            if isinstance(metrics, dict):
                raw = metrics.get(field_id)
        if raw is None:
            continue
        val = str(raw).strip()
        if val:
            seen.add(val)

    all_values = sorted(seen, key=str.lower)

    # Apply search filter
    if search and search.strip():
        q = search.strip().lower()
        all_values = [v for v in all_values if q in v.lower()]

    total = len(all_values)
    start = (page - 1) * page_size
    end = start + page_size
    return all_values[start:end], total


def build_brand_options(
    products: list[dict[str, Any]],
    *,
    search: str | None = None,
    page: int = 1,
    page_size: int = 50,
) -> tuple[list[str], int]:
    """Extract distinct brand names from product dicts."""
    return build_field_options(products, "brand", search=search, page=page, page_size=page_size)


def build_category_options(
    products: list[dict[str, Any]],
    field_id: str = "category",
    *,
    search: str | None = None,
    page: int = 1,
    page_size: int = 50,
) -> tuple[list[str], int]:
    """Extract distinct category/subcategory values from product dicts."""
    return build_field_options(products, field_id, search=search, page=page, page_size=page_size)
