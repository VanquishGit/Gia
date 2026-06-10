from __future__ import annotations

import math
from typing import Iterable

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
        p50=s["p50"],
        p95=s["p95"],
    )
