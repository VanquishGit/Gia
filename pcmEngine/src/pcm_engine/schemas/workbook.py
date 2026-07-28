from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


MetricValue = float | int | str | bool | None


class WorkbookSheetInfo(BaseModel):
    name: str
    header_row: int | None = None
    row_count: int
    columns: list[str]


class WorkbookInspection(BaseModel):
    filename: str
    workbook_version: str = "unknown"
    sheets: list[WorkbookSheetInfo]
    ranked_products_sheet: str | None = None
    brand_analysis_sheet: str | None = None
    warnings: list[str] = Field(default_factory=list)


class ColumnMetadata(BaseModel):
    field_id: str
    label: str
    field_type: str
    level: str = "asin"
    count: int = 0
    missing_count: int = 0
    min: float | None = None
    max: float | None = None
    mean: float | None = None
    p5: float | None = None
    p25: float | None = None
    p50: float | None = None
    p75: float | None = None
    p95: float | None = None
    cardinality: int | None = None


class RankedProduct(BaseModel):
    asin: str
    title: str = ""
    brand: str = ""
    category: str = ""
    subcategory: str = ""
    product_family: str = ""
    variation_family: str = ""
    approval_status: str = ""
    final_score: float = 0.0
    monthly_sales: float = 0.0
    max_sellers_90d: int | None = None
    est_revenue: float = 0.0
    bb_price: float | None = None
    bb_price_90d_avg: float | None = None
    wholesale_cost: float | None = None
    metrics: dict[str, MetricValue] = Field(default_factory=dict)
    row_number: int = 0


class BrandAnalysisRow(BaseModel):
    brand: str
    primary_category: str = ""
    metrics: dict[str, MetricValue] = Field(default_factory=dict)


class ParsedWorkbook(BaseModel):
    workbook_id: str
    filename: str
    products: list[RankedProduct]
    brands: list[BrandAnalysisRow] = Field(default_factory=list)
    numeric_columns: list[ColumnMetadata] = Field(default_factory=list)
    numeric_max_values: dict[str, float] = Field(default_factory=dict)
    option_fields: dict[str, list[str]] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)


class ParseWorkbookResponse(BaseModel):
    workbook_id: str
    filename: str
    total_products: int
    total_brands: int
    total_categories: int
    numeric_columns: list[ColumnMetadata]
    numeric_max_values: dict[str, float] = Field(default_factory=dict)
    option_fields: dict[str, list[str]]
    warnings: list[str] = Field(default_factory=list)


class FilterOptionsResponse(BaseModel):
    field_id: str
    options: list[str]
    total: int


class NumericMetadataResponse(BaseModel):
    workbook_id: str
    columns: list[ColumnMetadata]


class ErrorDetail(BaseModel):
    error: dict[str, Any]
