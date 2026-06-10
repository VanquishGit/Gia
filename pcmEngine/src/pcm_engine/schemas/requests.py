from __future__ import annotations

from .portfolio import WorkbookPortfolioRequest


class BuildRequest(WorkbookPortfolioRequest):
    pass


class PreviewRequest(WorkbookPortfolioRequest):
    pass


class ExportRequest(WorkbookPortfolioRequest):
    filename: str | None = None
