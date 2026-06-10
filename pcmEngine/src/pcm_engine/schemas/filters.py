from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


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
    structured filter dictionaries are reserved for the full v2 UI schema and
    can be translated into parameter_ranges as the frontend matures.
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

    asin_filters: dict[str, Any] | None = None
    brand_filters: dict[str, Any] | None = None
    category_filters: dict[str, Any] | None = None
