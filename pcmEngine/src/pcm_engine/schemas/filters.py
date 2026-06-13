from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

from .filters_v2 import SerializedParameterFilter


class RangeFilter(BaseModel):
    min: float | None = None
    max: float | None = None

    @model_validator(mode="after")
    def validate_bounds(self) -> "RangeFilter":
        if self.min is not None and self.max is not None and self.min > self.max:
            raise ValueError("min cannot exceed max")
        return self


class ParameterRange(BaseModel):
    field_id: str = Field(min_length=1)
    min: float | None = None
    max: float | None = None
    level: Literal["asin", "brand", "category"] = "asin"
    allow_missing: bool = False

    @model_validator(mode="after")
    def validate_bounds(self) -> "ParameterRange":
        if self.min is not None and self.max is not None and self.min > self.max:
            raise ValueError("min cannot exceed max")
        return self


class TextSearchFilter(BaseModel):
    query: str = Field(min_length=1)
    mode: Literal["contains", "exact", "starts_with"] = "contains"


class PortfolioFilterSet(BaseModel):
    """Canonical filter payload consumed by pcmEngine.

    The explicit lists cover the common GiantsEye controls. The three
    structured filter dictionaries are the V2 typed filter sets for the
    3-tier cascade (category → brand → ASIN).

    V1 ``parameter_ranges`` is retained for backward compatibility.
    """

    include_categories: list[str] | None = None
    exclude_categories: list[str] | None = None
    include_brands: list[str] | None = None
    exclude_brands: list[str] | None = None
    include_asins: list[str] | None = None
    exclude_asins: list[str] | None = None
    exclude_variation_families: list[str] | None = None
    exclude_approval_statuses: list[str] | None = None
    parameter_ranges: list[ParameterRange] = Field(default_factory=list)

    # V2 typed filter sets (3-tier cascade)
    asin_filters: list[SerializedParameterFilter] | None = None
    brand_filters: list[SerializedParameterFilter] | None = None
    category_filters: list[SerializedParameterFilter] | None = None
