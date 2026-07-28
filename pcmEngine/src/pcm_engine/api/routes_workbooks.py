from __future__ import annotations

import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from ..schemas.workbook import (
    ParseWorkbookResponse,
    WorkbookInspection,
)
from ..services.workbook_cache import cache
from ..services.workbook_parser import detect_sheet, parse_workbook_from_xlsx_bytes


router = APIRouter(tags=["workbooks"])


@router.post("/workbooks/inspect")
def inspect_workbook(file: UploadFile = File(...)) -> WorkbookInspection:
    content = file.file.read()
    # Quick inspection using openpyxl read-only
    import io
    import openpyxl

    try:
        wb = openpyxl.load_workbook(io.BytesIO(content), data_only=True, read_only=True)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))

    ranked_name, brand_name, sheet_names, warnings = detect_sheet(wb)

    # simplistic workbook version detection
    workbook_version = "unknown"
    if ranked_name:
        workbook_version = "scoring_engine_v1"

    ranked_info = ranked_name
    brand_info = brand_name

    # report header+rows only minimally for now
    sheets: list = []
    for s in sheet_names:
        ws = wb[s]
        header = [
            str(c) if c is not None else ""
            for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
        ]
        # row_count estimate
        row_count = ws.max_row or 0
        sheets.append(
            {"name": s, "header_row": 1, "row_count": row_count, "columns": header}
        )

    return WorkbookInspection(
        filename=file.filename or "upload.xlsx",
        workbook_version=workbook_version,
        sheets=sheets,  # type: ignore[arg-type]
        ranked_products_sheet=ranked_info,
        brand_analysis_sheet=brand_info,
        warnings=warnings,
    )


@router.post("/workbooks/parse", response_model=ParseWorkbookResponse)
def parse_workbook(file: UploadFile = File(...)) -> ParseWorkbookResponse:
    content = file.file.read()

    try:
        parsed = parse_workbook_from_xlsx_bytes(file.filename or "upload.xlsx", content)
    except ValueError as e:
        msg = str(e)
        if msg.startswith("NO_RANKED_PRODUCTS_SHEET"):
            raise HTTPException(status_code=422, detail=msg)
        if msg.startswith("MISSING_REQUIRED_COLUMNS"):
            raise HTTPException(status_code=422, detail=msg)
        raise HTTPException(status_code=422, detail=msg)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))

    cache.put(parsed)

    # Phase-3 response uses minimal totals
    return ParseWorkbookResponse(
        workbook_id=parsed.workbook_id,
        filename=parsed.filename,
        total_products=len(parsed.products),
        total_brands=len(parsed.option_fields.get("brand", [])) or len(parsed.brands),
        total_categories=len(parsed.option_fields.get("category", [])),
        numeric_columns=parsed.numeric_columns,
        numeric_max_values=parsed.numeric_max_values,
        option_fields=parsed.option_fields,
        warnings=parsed.warnings,
    )
