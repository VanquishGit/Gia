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
