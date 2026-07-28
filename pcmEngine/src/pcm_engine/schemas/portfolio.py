from __future__ import annotations

from pydantic import BaseModel, Field, model_validator

from .enums import DiagnosticScope, DiagnosticSeverity, PortfolioLevel, PresentationMode
from .filters import PortfolioFilterSet
from .workbook import RankedProduct

SCHEMA_VERSION = "2"


class PortfolioConfig(BaseModel):
    portfolio_level: PortfolioLevel = PortfolioLevel.CATEGORY
    presentation_mode: PresentationMode = PresentationMode.BRAND


class ConstructionParameters(BaseModel):
    budget: float = Field(default=2000.0, gt=0)
    purchase_discount: float = Field(default=0.30, ge=0, le=1)
    moq: int = Field(default=10, ge=1)
    max_concentration_pct: float = Field(default=40.0, ge=0, le=100)
    max_asins_per_brand: int | None = Field(default=None, ge=1)
    min_brands: int | None = Field(default=None, ge=1)
    max_asins_total: int | None = Field(default=None, ge=1)
    min_asins_total: int | None = Field(default=None, ge=1)
    max_categories: int | None = Field(default=None, ge=1)
    min_categories: int | None = Field(default=None, ge=1)


class PortfolioRequest(BaseModel):
    schema_version: str = SCHEMA_VERSION
    portfolio_title: str | None = None
    filters: PortfolioFilterSet | None = None
    portfolio: PortfolioConfig = Field(default_factory=PortfolioConfig)
    construction: ConstructionParameters = Field(default_factory=ConstructionParameters)

    @model_validator(mode="after")
    def validate_schema_version(self) -> "PortfolioRequest":
        if self.schema_version != SCHEMA_VERSION:
            raise ValueError(f"Unsupported schema_version: {self.schema_version}")
        return self


class WorkbookPortfolioRequest(PortfolioRequest):
    workbook_id: str = Field(min_length=1)


class DiagnosticEntry(BaseModel):
    severity: DiagnosticSeverity = DiagnosticSeverity.INFO
    scope: DiagnosticScope
    code: str
    message: str
    asin: str | None = None
    brand: str | None = None
    portfolio_name: str | None = None
    field_id: str | None = None


class SelectedItem(BaseModel):
    rank: int
    asin: str | None = None
    brand: str
    title: str = ""
    score: float
    estimated_cost: float
    estimated_revenue: float
    products: list[RankedProduct] = Field(default_factory=list)
    non_selected_products: list[RankedProduct] = Field(default_factory=list)
    status: str = "SELECTED"
    explanation: str = ""


class PortfolioSummary(BaseModel):
    portfolio_name: str
    level: PortfolioLevel
    presentation_mode: PresentationMode
    portfolio_score: float
    brands_selected: int
    products_covered: int
    total_estimated_cost: float
    estimated_monthly_revenue: float
    budget_utilisation_pct: float
    remaining_budget: float
    avg_risk_multiplier: float | None = None
    pct_stable_demand: float | None = None


class PortfolioResult(BaseModel):
    portfolio_name: str
    summary: PortfolioSummary
    selected: list[SelectedItem]
    rejected: list[DiagnosticEntry] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class FilterSummary(BaseModel):
    total_products: int
    eligible_products: int
    rejected_products: int
    total_brands: int
    eligible_brands: int
    total_categories: int
    eligible_categories: int


class BuildResponse(BaseModel):
    workbook_id: str
    request: PortfolioRequest
    filter_summary: FilterSummary
    portfolios: list[PortfolioResult]
    diagnostics: list[DiagnosticEntry] = Field(default_factory=list)


class PreviewResponse(BuildResponse):
    truncated: bool = True
