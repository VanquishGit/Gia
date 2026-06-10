# pcmEngine API (GiantsEye Backend)

Base URL: `http://<host>:<port>/api/v1`

## Common Notes

- All requests that need a workbook use `workbook_id` referencing a previously cached upload.
- Excel file endpoints use `multipart/form-data` with a single field: `file`.
- Portfolio endpoints expect JSON request bodies with `schema_version: "1.0"`.

---

## Health

### `GET /health`

**Response 200**
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "cached_workbooks": 0,
  "cors_origins": ["http://localhost:3000"]
}
```

---

## Workbooks

### `POST /workbooks/inspect`
Lightweight inspection (sheet names + header row overview). Does not cache parsed data.

**Request**
- `multipart/form-data`
- field: `file`

**Response 200** (`WorkbookInspection`)
```json
{
  "filename": "upload.xlsx",
  "workbook_version": "scoring_engine_v1",
  "sheets": [
    {
      "name": "🏆 Ranked Products",
      "header_row": 1,
      "row_count": 2431,
      "columns": ["Rank", "Final Score", "ASIN"]
    }
  ],
  "ranked_products_sheet": "🏆 Ranked Products",
  "brand_analysis_sheet": "📈 Brand Analysis",
  "warnings": []
}
```

### `POST /workbooks/parse`
Full parse and cache.

**Request**
- `multipart/form-data`
- field: `file`

**Response 200** (`ParseWorkbookResponse`)
```json
{
  "workbook_id": "<uuid>",
  "filename": "upload.xlsx",
  "total_products": 2431,
  "total_brands": 1324,
  "total_categories": 0,
  "numeric_columns": [],
  "option_fields": {},
  "warnings": []
}
```

---

## Portfolios

### Request bodies
All portfolio requests embed:
- `workbook_id`
- `filters` (optional)
- `portfolio` (category grouping + presentation mode)
- `construction` (budget/discount/MOQ/constraints)

Example payload fragment:
```json
{
  "schema_version": "1.0",
  "workbook_id": "<uuid>",
  "filters": { "parameter_ranges": [] },
  "portfolio": { "portfolio_level": "category", "presentation_mode": "brand" },
  "construction": {
    "budget": 2000.0,
    "purchase_discount": 0.3,
    "moq": 10,
    "max_concentration_pct": 40.0
  }
}
```

### `POST /portfolios/preview`
Returns `PreviewResponse` JSON. Intended for UI preview/iteration.

**Response 200**
```json
{
  "workbook_id": "<uuid>",
  "filter_summary": { "total_products": 0, "eligible_products": 0, "rejected_products": 0, "total_brands": 0, "eligible_brands": 0, "total_categories": 0, "eligible_categories": 0 },
  "portfolios": []
}
```

### `POST /portfolios/build`
Returns `BuildResponse` JSON.

**Response 200**
```json
{
  "workbook_id": "<uuid>",
  "filter_summary": { "total_products": 0, "eligible_products": 0, "rejected_products": 0, "total_brands": 0, "eligible_brands": 0, "total_categories": 0, "eligible_categories": 0 },
  "portfolios": [],
  "diagnostics": []
}
```

### `POST /portfolios/export`
Builds portfolios and returns an XLSX workbook.

**Request**
- JSON body: `ExportRequest`
- `filename` is optional (used for download naming)

**Response 200**
- `Content-Type`: `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`
- `Content-Disposition`: `attachment; filename="..."`

---

## Quick curl examples

### Parse workbook
```bash
curl -sS -X POST \
  "http://localhost:8000/api/v1/workbooks/parse" \
  -F "file=@run-8.xlsx" \
  -H "Accept: application/json"
```

### Export portfolios
```bash
curl -sS -X POST "http://localhost:8000/api/v1/portfolios/export" \
  -H "Content-Type: application/json" \
  -d '{
    "schema_version": "1.0",
    "workbook_id": "<uuid>",
    "filename": "portfolios.xlsx",
    "filters": {"parameter_ranges": []},
    "portfolio": {"portfolio_level": "category", "presentation_mode": "brand"},
    "construction": {"budget": 2000.0, "purchase_discount": 0.3, "moq": 10, "max_concentration_pct": 40.0}
  }' \
  --output portfolios.xlsx
```

