from __future__ import annotations

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import __version__
from .api.routes_health import router as health_router

# from .api.routes_portfolios import router as portfolios_router
# from .api.routes_workbooks import router as workbooks_router
from .config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="pcmEngine",
        version=__version__,
        description="Portfolio construction backend for GiantsEye.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health_router, prefix="/api/v1")

    from .api.routes_workbooks import router as workbooks_router

    app.include_router(workbooks_router, prefix="/api/v1")

    from .api.routes_portfolios import router as portfolios_router

    app.include_router(portfolios_router, prefix="/api/v1")

    from .api.routes_filters import router as filters_router

    app.include_router(filters_router, prefix="/api/v1")

    return app


app = create_app()


def run() -> None:
    settings = get_settings()
    uvicorn.run(
        "pcm_engine.main:app",
        host=settings.host,
        port=settings.port,
        reload=False,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    run()
