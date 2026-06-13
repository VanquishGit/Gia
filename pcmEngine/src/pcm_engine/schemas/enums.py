from __future__ import annotations

from enum import StrEnum


class PortfolioLevel(StrEnum):
    CATEGORY = "category"
    SUBCATEGORY = "subcategory"


class PresentationMode(StrEnum):
    BRAND = "brand"
    ASIN = "asin"


class DiagnosticSeverity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class DiagnosticScope(StrEnum):
    PRODUCT = "product"
    BRAND = "brand"
    PORTFOLIO = "portfolio"
    WORKBOOK = "workbook"


class FilterType(StrEnum):
    """V2 filter type discriminator (8 UI types)."""

    RANGE_NUMERIC = "range_numeric"
    RANGE_CURRENCY = "range_currency"
    RANGE_PERCENTAGE = "range_percentage"
    RANGE_SCORE = "range_score"
    BOOLEAN_TRISTATE = "boolean_tristate"
    MULTISELECT = "multiselect"
    ENUM_SELECT = "enum_select"
    TEXT_SEARCH = "text_search"
