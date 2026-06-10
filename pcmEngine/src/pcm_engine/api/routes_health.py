from __future__ import annotations

from fastapi import APIRouter

from .. import __version__
from ..config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    settings = get_settings()
    # Note: workbook cache is not implemented yet; keep response shape stable.
    return {
        "status": "healthy",
        "version": __version__,
        "cached_workbooks": 0,
        "cors_origins": settings.cors_origins,
    }
