from __future__ import annotations

import math
import uuid
from typing import Any

import openpyxl

from ..core.column_mapping import (
    ASIN_INGESTION_MAP,
    BRAND_INGESTION_MAP,
    CATEGORY_INGESTION_MAP,
    ASIN_INGESTION_ALIASES,
    map_headers_to_canonical,
)
from ..core.type_coercion import parse_bool, safe_float, safe_int
from ..schemas.workbook import (
    BrandAnalysisRow,
    ColumnMetadata,
    ParsedWorkbook,
    RankedProduct,
    WorkbookInspection,
)


from .metadata_builder import build_numeric_column_metadata


RANKED_SHEET_NAMES = ["🏆 Ranked Products", "Ranked Products"]
BRAND_SHEET_NAMES = ["📈 Brand Analysis", "Brand Analysis"]

# Top-level product fields (everything else goes into metrics)
_TOP_LEVEL_FIELDS = frozenset({
    "asin", "title", "brand", "category", "subcategory", "root_category",
    "product_family", "variation_family", "approval_status",
    "final_score", "monthly_sales", "max_sellers_90d", "est_revenue",
    "bb_price", "bb_price_90d_avg", "wholesale_cost",
})

_BOOLEAN_METRIC_FIELDS = frozenset({
    "a_plus_content",
    "brand_store",
    "supply_risk",
    "pl_flag",
    "heat_sensitive",
    "unqualified_bb",
    "price_war",
    "bb_monopoly",
    "heavy_item",
    "ip_concern",
    "moq_pass",
})


def detect_sheet(
    wb: openpyxl.Workbook,
) -> tuple[str | None, str | None, list[str], list[str]]:
    names = wb.sheetnames
    ranked = next((n for n in RANKED_SHEET_NAMES if n in names), None)
    brand = next((n for n in BRAND_SHEET_NAMES if n in names), None)

    ranked_fallback = None
    brand_fallback = None

    if ranked is None:
        for n in names:
            if "ranked" in n.lower() and ranked_fallback is None:
                ranked_fallback = n
    if brand is None:
        for n in names:
            if (
                "brand" in n.lower()
                and "analysis" in n.lower()
                and brand_fallback is None
            ):
                brand_fallback = n

    warnings: list[str] = []
    if ranked is None and ranked_fallback is None:
        warnings.append("No recognisable Ranked Products sheet found")
    if brand is None and brand_fallback is None:
        warnings.append("No recognisable Brand Analysis sheet found")

    return (
        ranked or ranked_fallback,
        brand or brand_fallback,
        names,
        warnings,
    )


def _find_header_row(ws: openpyxl.worksheet.worksheet.Worksheet) -> tuple[list[str], int]:
    """Find the header row in a worksheet.

    Returns (header_cells, row_number) where row_number is 1-indexed.
    Searches the first ~20 rows for a row containing expected column names.
    """
    for r in range(1, 21):
        row = next(ws.iter_rows(min_row=r, max_row=r, values_only=True))
        cells = [str(c) if c is not None else "" for c in row]
        lowered = [c.strip().lower() for c in cells if c]
        if any(
            "display asin" == x or x.startswith("display asin") for x in lowered
        ) or any(
            x == "score" or "score percentile" in x or x.startswith("score")
            for x in lowered
        ):
            return cells, r

    # fallback: assume first row
    row = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
    return [str(c) if c is not None else "" for c in row], 1


def _find_brand_header_row(ws: openpyxl.worksheet.worksheet.Worksheet) -> tuple[list[str], int]:
    """Find the header row in the brand analysis sheet."""
    for r in range(1, 21):
        row = next(ws.iter_rows(min_row=r, max_row=r, values_only=True))
        cells = [str(c) if c is not None else "" for c in row]
        lowered = [c.strip().lower() for c in cells if c]
        if any(x == "brand" or x == "brand score" for x in lowered):
            return cells, r

    row = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
    return [str(c) if c is not None else "" for c in row], 1


def build_workbook_inspection(filename: str, data: bytes) -> WorkbookInspection:
    import io

    wb = openpyxl.load_workbook(io.BytesIO(data), data_only=True, read_only=True)
    ranked_sheet_name, brand_sheet_name, sheet_names, warnings = detect_sheet(wb)

    sheets: list[Any] = []
    for s in sheet_names:
        ws = wb[s]
        header = [
            str(c) if c is not None else ""
            for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
        ]
        row_count = ws.max_row or 0
        sheets.append(
            {
                "name": s,
                "header_row": 1,
                "row_count": row_count,
                "columns": header,
            }
        )

    workbook_version = "unknown"
    if ranked_sheet_name:
        workbook_version = "scoring_engine_v1"

    return WorkbookInspection(
        filename=filename,
        workbook_version=workbook_version,
        sheets=sheets,  # type: ignore[arg-type]
        ranked_products_sheet=ranked_sheet_name,
        brand_analysis_sheet=brand_sheet_name,
        warnings=warnings,
    )


def parse_workbook_from_xlsx_bytes(filename: str, content: bytes) -> ParsedWorkbook:
    import io

    wb = openpyxl.load_workbook(io.BytesIO(content), data_only=True, read_only=True)

    ranked_sheet_name, brand_sheet_name, sheet_names, warnings = detect_sheet(wb)

    ranked_sheet = wb[ranked_sheet_name] if ranked_sheet_name else None
    brand_sheet = wb[brand_sheet_name] if brand_sheet_name else None

    if ranked_sheet is None:
        raise ValueError("NO_RANKED_PRODUCTS_SHEET")

    header, header_row_num = _find_header_row(ranked_sheet)
    mapped_asin = map_headers_to_canonical(
        header, ASIN_INGESTION_MAP, aliases=ASIN_INGESTION_ALIASES
    )

    required = ["asin", "final_score"]
    missing = [k for k in required if k not in mapped_asin.mapped]
    if missing:
        raise ValueError(f"MISSING_REQUIRED_COLUMNS:{','.join(missing)}")

    products: list[dict[str, Any]] = []
    column_values: dict[str, list[float | int | None]] = {
        k: [] for k in mapped_asin.mapped.keys()
    }

    # Data starts at header_row_num + 1
    data_start_row = header_row_num + 1

    for row_idx, row in enumerate(
        ranked_sheet.iter_rows(min_row=data_start_row, values_only=True),
        start=data_start_row,
    ):
        if not any(v is not None and str(v).strip() != "" for v in row):
            continue

        asin_idx = mapped_asin.mapped["asin"]
        asin_val = row[asin_idx] if asin_idx < len(row) else None
        asin = str(asin_val).strip() if asin_val is not None else ""
        if not asin:
            continue

        # Build raw map from all mapped canonical fields
        raw_map: dict[str, Any] = {}
        for canon, idx in mapped_asin.mapped.items():
            v = row[idx] if idx < len(row) else None
            raw_map[canon] = v

        # Build metrics dict from non-top-level fields
        metrics: dict[str, Any] = {}
        for canon, raw_val in raw_map.items():
            if canon in _TOP_LEVEL_FIELDS:
                continue
            if canon in _BOOLEAN_METRIC_FIELDS:
                metrics[canon] = parse_bool(raw_val, default=False)
                continue
            if raw_val is None:
                continue
            f = safe_float(raw_val)
            if f is not None:
                metrics[canon] = f
            else:
                s = str(raw_val).strip()
                if s:
                    metrics[canon] = s

        # Build top-level product dict
        out: dict[str, Any] = {
            "asin": asin,
            "row_number": row_idx,
            "title": str(raw_map.get("title") or "").strip(),
            "brand": str(raw_map.get("brand") or "").strip(),
            "category": str(raw_map.get("root_category") or raw_map.get("category") or "").strip(),
            "subcategory": str(raw_map.get("subcategory") or "").strip(),
            "product_family": str(raw_map.get("product_family") or "").strip(),
            "variation_family": str(raw_map.get("variation_family") or "").strip(),
            "approval_status": str(raw_map.get("approval_status") or "").strip(),
            "final_score": safe_float(raw_map.get("final_score"), clamp_0_1=True) or 0.0,
            "monthly_sales": safe_float(raw_map.get("monthly_sales")) or 0.0,
            "max_sellers_90d": safe_int(raw_map.get("winner_count")),
            "est_revenue": safe_float(raw_map.get("est_revenue")) or 0.0,
            "bb_price": safe_float(raw_map.get("bb_price")),
            "bb_price_90d_avg": safe_float(raw_map.get("bb_price_90d_avg")),
            "wholesale_cost": safe_float(raw_map.get("wholesale_cost")),
            "metrics": metrics,
        }

        products.append(out)

        for canon in column_values.keys():
            column_values[canon].append(raw_map.get(canon))

    # Parse Brand Analysis sheet (optional)
    brands: list[BrandAnalysisRow] = []
    if brand_sheet is not None:
        b_header, b_header_row = _find_brand_header_row(brand_sheet)
        mapped_brand = map_headers_to_canonical(b_header, BRAND_INGESTION_MAP)
        brand_idx = mapped_brand.mapped.get("brand")

        # Fallback: look for "Brand" column by name
        if brand_idx is None:
            for i, h in enumerate(b_header):
                if h.strip().lower() == "brand":
                    brand_idx = i
                    break

        b_data_start = b_header_row + 1

        for row in brand_sheet.iter_rows(min_row=b_data_start, values_only=True):
            if not any(v is not None and str(v).strip() != "" for v in row):
                continue
            brand_name = (
                row[brand_idx]
                if brand_idx is not None and brand_idx < len(row)
                else None
            )
            brand_name_str = str(brand_name).strip() if brand_name is not None else ""
            if not brand_name_str:
                continue

            metrics_raw: dict[str, Any] = {}
            for canon, idx in mapped_brand.mapped.items():
                if canon == "brand":
                    continue
                v = row[idx] if idx < len(row) else None
                metrics_raw[canon] = v

            metrics_coerced: dict[str, Any] = {}
            for k, v in metrics_raw.items():
                if v is None:
                    continue
                f = safe_float(v)
                if f is not None:
                    metrics_coerced[k] = f
                else:
                    metrics_coerced[k] = v

            brands.append(
                BrandAnalysisRow(
                    brand=brand_name_str,
                    primary_category=str(metrics_coerced.pop("primary_category", "")).strip(),
                    metrics=metrics_coerced,
                )
            )

    # Build numeric metadata
    numeric_columns: list[ColumnMetadata] = []
    for canon in column_values.keys():
        label = (
            ASIN_INGESTION_MAP.get(canon)
            or BRAND_INGESTION_MAP.get(canon)
            or CATEGORY_INGESTION_MAP.get(canon)
            or canon
        )

        values_raw = column_values[canon]
        coerced: list[float | None] = [safe_float(v) for v in values_raw]

        meta = build_numeric_column_metadata(
            field_id=canon,
            label=label,
            values=coerced,
        )
        if meta.count <= 0:
            continue
        numeric_columns.append(meta)

    numeric_max_values = {
        meta.field_id: float(meta.max)
        for meta in numeric_columns
        if meta.max is not None
    }
    winner_max = numeric_max_values.get("winner_count")
    if winner_max is not None:
        numeric_max_values["max_sellers_90d"] = winner_max

    workbook_id = str(uuid.uuid4())

    parsed_products = [RankedProduct(**p) for p in products]

    # Build option_fields: unique sorted values for categorical filter columns
    option_fields = _build_option_fields(parsed_products)

    return ParsedWorkbook(
        workbook_id=workbook_id,
        filename=filename,
        products=parsed_products,
        brands=brands,
        numeric_columns=numeric_columns,
        numeric_max_values=numeric_max_values,
        option_fields=option_fields,
        warnings=warnings,
    )


def _build_option_fields(products: list[RankedProduct]) -> dict[str, list[str]]:
    """Extract unique sorted values for each categorical field used by filters."""
    categories: set[str] = set()
    brands: set[str] = set()
    asins: set[str] = set()
    variation_families: set[str] = set()
    approval_statuses: set[str] = set()

    for p in products:
        if p.category:
            categories.add(p.category)
        if p.brand:
            brands.add(p.brand)
        if p.asin:
            asins.add(p.asin)
        if p.variation_family:
            variation_families.add(p.variation_family)
        if p.approval_status:
            approval_statuses.add(p.approval_status)

    return {
        "category": sorted(categories),
        "brand": sorted(brands),
        "asin": sorted(asins),
        "variation_family": sorted(variation_families),
        "approval_status": sorted(approval_statuses),
    }
