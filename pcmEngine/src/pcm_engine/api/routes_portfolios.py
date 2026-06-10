from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from ..services.workbook_cache import cache
from ..schemas.portfolio import BuildResponse, PreviewResponse
from ..schemas.requests import BuildRequest, ExportRequest, PreviewRequest
from ..services.portfolio_engine import build_portfolios
from ..services.xlsx_exporter import export_portfolios_to_xlsx_bytes


router = APIRouter(tags=["portfolios"])


def _get_workbook_data(workbook_id: str):
    """Retrieve cached workbook and return (products_dicts, brand_analysis_rows, option_fields_brands)."""
    workbook = cache.get(workbook_id)
    if workbook is None:
        raise HTTPException(status_code=404, detail="WORKBOOK_NOT_FOUND")

    workbook_products = [p.model_dump() for p in workbook.products]
    brand_analysis_rows = workbook.brands if workbook.brands else None
    option_fields_brands = workbook.option_fields.get("brand", [])
    return workbook_products, brand_analysis_rows, option_fields_brands


@router.post("/portfolios/preview", response_model=PreviewResponse)
def preview_portfolios(req: PreviewRequest) -> PreviewResponse:
    workbook_products, brand_rows, option_brands = _get_workbook_data(req.workbook_id)

    resp = build_portfolios(
        workbook_products=workbook_products,
        workbook_id=req.workbook_id,
        request=req,
        preview=True,
        brand_analysis_rows=brand_rows,
        option_fields_brands=option_brands,
    )

    if not isinstance(resp, PreviewResponse):
        return PreviewResponse(**resp.model_dump(), truncated=True)
    return resp


@router.post("/portfolios/build", response_model=BuildResponse)
def build_portfolios_endpoint(req: BuildRequest) -> BuildResponse:
    workbook_products, brand_rows, option_brands = _get_workbook_data(req.workbook_id)

    resp = build_portfolios(
        workbook_products=workbook_products,
        workbook_id=req.workbook_id,
        request=req,
        preview=False,
        brand_analysis_rows=brand_rows,
        option_fields_brands=option_brands,
    )

    if isinstance(resp, PreviewResponse):
        return BuildResponse(**resp.model_dump())
    return resp


@router.post("/portfolios/export", response_class=Response)
def export_portfolios_endpoint(req: ExportRequest) -> Response:
    workbook_products, brand_rows, option_brands = _get_workbook_data(req.workbook_id)

    build_resp = build_portfolios(
        workbook_products=workbook_products,
        workbook_id=req.workbook_id,
        request=req,
        preview=False,
        brand_analysis_rows=brand_rows,
        option_fields_brands=option_brands,
    )

    if not isinstance(build_resp, BuildResponse):
        raise HTTPException(status_code=500, detail="EXPORT_BUILD_FAILED")

    xlsx_bytes = export_portfolios_to_xlsx_bytes(
        build_response=build_resp,
        filename=req.filename,
    )

    safe_name = req.filename or f"{req.workbook_id}_portfolios.xlsx"
    return Response(
        content=xlsx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}"'},
    )
