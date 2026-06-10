from __future__ import annotations

from fastapi import APIRouter

from .. import __version__
from ..config import get_settings
from ..services.workbook_cache import cache

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    settings = get_settings()
    return {
        "status": "healthy",
        "version": __version__,
        "cached_workbooks": cache.cached_workbooks_count(),
        "cors_origins": settings.cors_origins,
    }
