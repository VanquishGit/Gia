"""V2 typed filter schemas for the 3-tier cascade (category → brand → ASIN).

Defines:
  - 8 typed Pydantic filter models (one per UI type)
  - SerializedParameterFilter wire format (with type discriminator)
  - AsinFilterSet (67 fields), BrandFilterSet (19 fields), CategoryFilterSet (25 fields)
"""

from __future__ import annotations

import math
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

from .enums import FilterType


# ---------------------------------------------------------------------------
# Typed filter models (5 backend predicate models for 8 UI types)
# ---------------------------------------------------------------------------


class RangeNumericFilter(BaseModel):
    """Unbounded numeric range. NaN rejected, min <= max enforced."""

    min: float | None = None
    max: float | None = None

    @model_validator(mode="after")
    def _validate(self) -> "RangeNumericFilter":
        for v in (self.min, self.max):
            if v is not None and math.isnan(v):
                raise ValueError("NaN is not allowed")
        if (
            self.min is not None
            and self.max is not None
            and self.min > self.max
        ):
            raise ValueError("min cannot exceed max")
        return self


class RangeCurrencyFilter(BaseModel):
    """Non-negative currency range, max 2 decimal places."""

    min: float | None = None
    max: float | None = None

    @model_validator(mode="after")
    def _validate(self) -> "RangeCurrencyFilter":
        for name, v in (("min", self.min), ("max", self.max)):
            if v is not None:
                if math.isnan(v):
                    raise ValueError(f"{name}: NaN is not allowed")
                if v < 0:
                    raise ValueError(f"{name}: currency must be >= 0")
                # Check max 2 decimal places
                rounded = round(v, 2)
                if abs(v - rounded) > 1e-9:
                    raise ValueError(f"{name}: max 2 decimal places")
        if (
            self.min is not None
            and self.max is not None
            and self.min > self.max
        ):
            raise ValueError("min cannot exceed max")
        return self


class RangePercentageFilter(BaseModel):
    """Percentage range clamped to [0, 100]."""

    min: float | None = None
    max: float | None = None

    @model_validator(mode="after")
    def _validate(self) -> "RangePercentageFilter":
        for v in (self.min, self.max):
            if v is not None and math.isnan(v):
                raise ValueError("NaN is not allowed")
        if self.min is not None:
            self.min = max(0.0, self.min)
        if self.max is not None:
            self.max = min(100.0, self.max)
        if (
            self.min is not None
            and self.max is not None
            and self.min > self.max
        ):
            raise ValueError("min cannot exceed max")
        return self


class RangeScoreFilter(BaseModel):
    """Score range clamped to [0, 1]."""

    min: float | None = None
    max: float | None = None

    @model_validator(mode="after")
    def _validate(self) -> "RangeScoreFilter":
        for v in (self.min, self.max):
            if v is not None and math.isnan(v):
                raise ValueError("NaN is not allowed")
        if self.min is not None:
            self.min = max(0.0, self.min)
        if self.max is not None:
            self.max = min(1.0, self.max)
        if (
            self.min is not None
            and self.max is not None
            and self.min > self.max
        ):
            raise ValueError("min cannot exceed max")
        return self


class BooleanTriStateFilter(BaseModel):
    """Tri-state boolean: include (true), any (null), exclude (false)."""

    value: bool | None = None


class MultiSelectFilter(BaseModel):
    """Allow/block multi-select with mutual exclusivity."""

    allowed: set[str] = Field(default_factory=set)
    excluded: set[str] = Field(default_factory=set)

    @model_validator(mode="after")
    def _validate(self) -> "MultiSelectFilter":
        overlap = self.allowed & self.excluded
        if overlap:
            raise ValueError(
                f"Values cannot be both allowed and excluded: {overlap}"
            )
        return self


class EnumFilter(BaseModel):
    """Single-select from a finite enum set."""

    value: str | None = None


class TextSearchFilter(BaseModel):
    """Free-text search with configurable match mode."""

    query: str | None = None
    match_mode: Literal["contains", "exact", "starts_with"] = "contains"


# ---------------------------------------------------------------------------
# Wire format — SerializedParameterFilter
# ---------------------------------------------------------------------------


class SerializedParameterFilter(BaseModel):
    """Unified wire format for all filter types.

    The ``type`` field is the discriminator that tells the backend which
    predicate to apply.  Fields that don't apply to the given type are
    ignored (e.g. ``allowed``/``excluded`` for range types).
    """

    field_id: str = Field(min_length=1)
    type: FilterType

    # Range types use min/max
    min: float | None = None
    max: float | None = None

    # MultiSelect uses allowed/excluded
    allowed: list[str] | None = None
    excluded: list[str] | None = None

    # Boolean/Enum/TextSearch use value (bool for tristate, str for enum/text)
    value: str | bool | None = None

    # TextSearch match mode
    match_mode: str | None = None

    # Per-filter missing-data policy (§3 edge cases, §11.1 test matrix)
    allow_missing: bool = False


# ---------------------------------------------------------------------------
# Helper: check if a SerializedParameterFilter is "active" (non-default)
# ---------------------------------------------------------------------------


def filter_is_active(f: SerializedParameterFilter) -> bool:
    """Return True if the filter has any non-default constraint."""
    if f.min is not None or f.max is not None:
        return True
    if f.allowed or f.excluded:
        return True
    if f.value is not None:
        return True
    return False
