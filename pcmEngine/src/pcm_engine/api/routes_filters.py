"""V2 filter metadata endpoints.

- GET /workbooks/{workbook_id}/parameter-ranges
    Numeric stats (min, max, p5, p25, p50, p75, p95, mean, stddev) for all
    numeric fields, plus small enum option lists.

- GET /workbooks/{workbook_id}/filter-options/{field_id}
    Paginated distinct values for large MultiSelect fields (lazy-loading).
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from ..services.workbook_cache import cache
from ..services.metadata_builder import (
    build_field_options,
    build_numeric_column_metadata,
)

router = APIRouter(tags=["filters"])


# ---------------------------------------------------------------------------
# Response models
# ---------------------------------------------------------------------------


class NumericFieldStats(BaseModel):
    field_id: str
    min: float | None = None
    max: float | None = None
    mean: float | None = None
    p5: float | None = None
    p25: float | None = None
    p50: float | None = None
    p75: float | None = None
    p95: float | None = None
    std_dev: float | None = None
    count: int = 0
    missing_count: int = 0


class EnumFieldOptions(BaseModel):
    field_id: str
    options: list[str]
    total: int


class ParameterRangesResponse(BaseModel):
    workbook_id: str
    numeric_fields: list[NumericFieldStats] = Field(default_factory=list)
    enum_fields: list[EnumFieldOptions] = Field(default_factory=list)


class FilterOptionsResponse(BaseModel):
    field_id: str
    options: list[str]
    total: int
    page: int
    page_size: int


# ---------------------------------------------------------------------------
# Known enum fields (small cardinality — returned inline in parameter-ranges)
# ---------------------------------------------------------------------------

_ENUM_FIELDS = {"demand_class", "bb_fulfillment_type", "aggregation_type"}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _get_workbook_products(workbook_id: str) -> list[dict[str, Any]]:
    workbook = cache.get(workbook_id)
    if workbook is None:
        raise HTTPException(status_code=404, detail="WORKBOOK_NOT_FOUND")
    return [p.model_dump() for p in workbook.products]


def _extract_numeric_values(
    products: list[dict[str, Any]], field_id: str
) -> list[float | None]:
    """Extract numeric values for a field from all products."""
    values: list[float | None] = []
    for p in products:
        raw = p.get(field_id)
        if raw is None or (isinstance(raw, str) and raw.strip() == ""):
            metrics = p.get("metrics")
            if isinstance(metrics, dict):
                raw = metrics.get(field_id)
        if raw is None or (isinstance(raw, str) and raw.strip() == ""):
            values.append(None)
            continue
        try:
            values.append(float(raw))
        except (TypeError, ValueError):
            values.append(None)
    return values


def _extract_string_values(
    products: list[dict[str, Any]], field_id: str
) -> list[str]:
    """Extract distinct non-empty string values for a field."""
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
    return sorted(seen, key=str.lower)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.get(
    "/workbooks/{workbook_id}/parameter-ranges",
    response_model=ParameterRangesResponse,
)
def get_parameter_ranges(workbook_id: str) -> ParameterRangesResponse:
    """Return per-field numeric stats and small enum option lists."""
    products = _get_workbook_products(workbook_id)
    workbook = cache.get(workbook_id)

    numeric_fields: list[NumericFieldStats] = []
    enum_fields: list[EnumFieldOptions] = []

    # Build stats from workbook's known numeric columns
    if workbook and workbook.numeric_columns:
        for col_meta in workbook.numeric_columns:
            field_id = col_meta.field_id
            values = _extract_numeric_values(products, field_id)
            meta = build_numeric_column_metadata(field_id, col_meta.label, values)
            if meta.count > 0:
                numeric_fields.append(
                    NumericFieldStats(
                        field_id=field_id,
                        min=meta.min,
                        max=meta.max,
                        mean=meta.mean,
                        p5=meta.p5,
                        p25=meta.p25,
                        p50=meta.p50,
                        p75=meta.p75,
                        p95=meta.p95,
                        count=meta.count,
                        missing_count=meta.missing_count,
                    )
                )
    else:
        # Fallback: discover numeric fields from product dicts
        if products:
            sample = products[0]
            all_keys = set(sample.keys())
            metrics = sample.get("metrics")
            if isinstance(metrics, dict):
                all_keys.update(metrics.keys())
            for field_id in sorted(all_keys):
                values = _extract_numeric_values(products, field_id)
                non_null = [v for v in values if v is not None]
                if len(non_null) > len(values) * 0.3:
                    meta = build_numeric_column_metadata(field_id, field_id, values)
                    if meta.count > 0:
                        numeric_fields.append(
                            NumericFieldStats(
                                field_id=field_id,
                                min=meta.min,
                                max=meta.max,
                                mean=meta.mean,
                                p5=meta.p5,
                                p25=meta.p25,
                                p50=meta.p50,
                                p75=meta.p75,
                                p95=meta.p95,
                                count=meta.count,
                                missing_count=meta.missing_count,
                            )
                        )

    # Build enum option lists for known small-cardinality fields
    for field_id in sorted(_ENUM_FIELDS):
        options = _extract_string_values(products, field_id)
        if options:
            enum_fields.append(
                EnumFieldOptions(
                    field_id=field_id,
                    options=options,
                    total=len(options),
                )
            )

    # Also include option fields from workbook metadata
    if workbook and workbook.option_fields:
        for field_id, options in sorted(workbook.option_fields.items()):
            if field_id in _ENUM_FIELDS:
                continue  # already handled
            enum_fields.append(
                EnumFieldOptions(
                    field_id=field_id,
                    options=list(options),
                    total=len(options),
                )
            )

    return ParameterRangesResponse(
        workbook_id=workbook_id,
        numeric_fields=numeric_fields,
        enum_fields=enum_fields,
    )


@router.get(
    "/workbooks/{workbook_id}/filter-options/{field_id}",
    response_model=FilterOptionsResponse,
)
def get_filter_options(
    workbook_id: str,
    field_id: str,
    search: str | None = Query(default=None, description="Search filter"),
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=50, ge=1, le=200, description="Items per page"),
) -> FilterOptionsResponse:
    """Return paginated distinct values for a specific field (lazy-loading)."""
    products = _get_workbook_products(workbook_id)

    options, total = build_field_options(
        products, field_id, search=search, page=page, page_size=page_size
    )

    return FilterOptionsResponse(
        field_id=field_id,
        options=options,
        total=total,
        page=page,
        page_size=page_size,
    )
