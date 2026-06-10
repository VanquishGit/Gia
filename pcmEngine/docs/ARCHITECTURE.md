# pcmEngine Architecture (FastAPI Backend)

pcmEngine is a deterministic portfolio-construction backend. It ingests a pre-scored GiantsEye workbook (XLSX), builds portfolio selections using core scoring/ranking logic, and returns results via JSON or XLSX export.

This doc explains:
1) high-level dataflow
2) runtime components (FastAPI routers, services, core logic, schemas)
3) what every key file does
4) how to extend/debug it safely

---

## 1) End-to-end Dataflow

**1. Upload & parse workbook**
- `POST /api/v1/workbooks/parse`
- Reads the uploaded XLSX, extracts products/brand rows into the canonical schema, computes workbook metadata, and stores the parsed workbook in an in-memory cache.

**2. Build portfolios**
- `POST /api/v1/portfolios/preview` (JSON only, for fast UI iteration)
- `POST /api/v1/portfolios/build` (full JSON, includes diagnostics)

Both call the central orchestrator:
- `pcm_engine.services.portfolio_engine.build_portfolios(...)`

**3. Export XLSX**
- `POST /api/v1/portfolios/export`
- Calls `build_portfolios(...)`
- Converts the `BuildResponse` into an XLSX workbook in-memory via:
  - `pcm_engine.services.xlsx_exporter.export_portfolios_to_xlsx_bytes(...)`

---

## 2) Major Layers

### A) API Layer (`pcm_engine/api/`)
HTTP routes and request/response wiring.

- Routers only:
  - validate request shape (FastAPI/Pydantic)
  - fetch cached workbook from `workbook_cache`
  - call service/core logic
  - return JSON or binary XLSX

### B) Service Layer (`pcm_engine/services/`)
Orchestration and I/O-ish work.
- `portfolio_engine.py` orchestrates:
  - translate filters
  - group into universes
  - score brands
  - rank and greedily select
  - assemble response/diagnostics
- `xlsx_exporter.py` converts response objects to XLSX bytes
- `workbook_parser.py` parses XLSX bytes (core extraction)
- `metadata_builder.py` computes numeric stats for UI filter defaults
- `workbook_cache.py` stores parsed workbook instances in memory

### C) Core Layer (`pcm_engine/core/`)
Pure computational logic (no FastAPI, no file I/O).
- column mapping + type coercion are deterministic parsing helpers
- filtering, grouping, ranking, scoring are the “math”

### D) Schemas (`pcm_engine/schemas/`)
Pydantic models used as:
- request bodies
- response bodies
- canonical internal representation of parsed workbook data

---

## 3) File-by-file Guide (Key Files)

### App entry / composition
#### `pcm_engine/main.py`
- Creates the FastAPI app (`create_app()`)
- Adds CORS middleware
- Includes routers with prefix `/api/v1`:
  - `routes_health`
  - `routes_workbooks`
  - `routes_portfolios`

#### `pcm_engine/config.py`
- Settings via environment variables (host/port/CORS/cache config)
- Used by `main.py` and `routes_health.py`

---

## 4) API Routers

### Health
#### `pcm_engine/api/routes_health.py`
- `GET /api/v1/health`
- Returns `status`, `version`, `cached_workbooks`, and `cors_origins`
- Keep response stable: UI may depend on it.

### Workbook ingestion
#### `pcm_engine/api/routes_workbooks.py`
- `POST /api/v1/workbooks/inspect`
  - Light inspection: reads sheet names + first-row headers using `openpyxl`
  - Returns `WorkbookInspection` (structure only, no heavy parsing)
- `POST /api/v1/workbooks/parse`
  - Full parse:
    - calls `parse_workbook_from_xlsx_bytes(...)` from `services/workbook_parser.py`
    - stores parsed output in `workbook_cache`
  - Returns `ParseWorkbookResponse` with:
    - `workbook_id`, totals, `numeric_columns` metadata, etc.

### Portfolios
#### `pcm_engine/api/routes_portfolios.py`
- `POST /portfolios/preview` → returns `PreviewResponse` JSON
- `POST /portfolios/build` → returns `BuildResponse` JSON
- `POST /portfolios/export`
  - Builds portfolios
  - Exports XLSX bytes and returns `Response(content=..., media_type=...)`

**Critical behavior:**
- All three require a cached workbook:
  - they call `cache.get(req.workbook_id)`
  - missing cache returns HTTP 404 `WORKBOOK_NOT_FOUND`

---

## 5) Services

### Orchestrator
#### `pcm_engine/services/portfolio_engine.py`
- Main “brain” of the system.
- Converts the request filters into core filter structures.
- Core pipeline:
  1. translate filters
  2. universe grouping (category/subcategory)
  3. brand aggregation
  4. brand scoring
  5. brand ranking
  6. greedy selection under budget/concentration/max_brands
  7. compute portfolio summary + diagnostics

If you need to change selection behavior, this is the first file to study.

### Workbook parsing + metadata
#### `pcm_engine/services/workbook_parser.py`
- Parses workbook bytes into canonical `ParsedWorkbook` schema.
- Detects which sheet(s) contain ranked products / brand analysis.
- Produces:
  - `ParsedWorkbook.products`
  - `ParsedWorkbook.brands`
  - `ParsedWorkbook.numeric_columns` / `option_fields` / warnings

#### `pcm_engine/services/metadata_builder.py`
- Computes numeric stats used by UI slider defaults:
  - min/max/mean/p5/p50/p95 etc.

### Cache
#### `pcm_engine/services/workbook_cache.py`
- In-memory cache keyed by `workbook_id`
- Used to avoid re-parsing the uploaded file on every request.

### XLSX Exporter
#### `pcm_engine/services/xlsx_exporter.py`
- `export_portfolios_to_xlsx_bytes(build_response, filename=None) -> bytes`
- Uses `xlsxwriter` in-memory workbook.
- Creates (currently):
  - Sheet `PortfolioSummary`
  - Sheet `SelectedBrands`
- Export is intentionally “simple + deterministic”:
  - stable sheet names
  - predictable column ordering

---

## 6) Core Logic

These are where the actual portfolio math happens. If you change formulas/constraints, update tests under `pcmEngine/tests/`.

### `pcm_engine/core/filtering.py`
- Applies hard exclusions and parameter range filters
- Tracks diagnostics/rejection reasons

### `pcm_engine/core/grouping.py`
- Groups products into portfolio universes:
  - by category or subcategory (based on request)
- Also defines brand-grouping behavior used by scoring.

### `pcm_engine/core/brand_scoring.py`
- Computes the multi-factor brand fit score within each universe.

### `pcm_engine/core/ranking.py`
- Sorts brands deterministically (tie-breakers)
- Greedy selection under constraints

### `pcm_engine/core/type_coercion.py`
- Converts spreadsheet cell values into safe numeric/bool types.

### `pcm_engine/core/column_mapping.py`
- Maps Excel header names to canonical internal field IDs.

---

## 7) How to Work With / Extend the System

### A) To add a new portfolio constraint (math change)
1. Update core logic:
   - typically `core/ranking.py` (greedy selection) or `core/filtering.py`
2. Update/extend unit tests:
   - `pcmEngine/tests/test_phase5_*`
3. Ensure `portfolio_engine.py` passes the updated parameters.

### B) To change the XLSX export format (output change)
1. Update `services/xlsx_exporter.py`
2. Update or add smoke tests for export:
   - `pcmEngine/tests/test_api_export.py`

### C) To change workbook parsing (input contract change)
1. Update `services/workbook_parser.py` and/or:
   - `core/column_mapping.py`, `core/type_coercion.py`
2. Update inspection/parse tests:
   - `pcmEngine/tests/test_api_workbooks.py`
3. Ensure schemas remain stable so GiantsEye frontend doesn’t break.

### D) Debugging tips
- Start with API smoke tests:
  - `test_api_workbooks.py` (parse)
  - `test_api_portfolios.py` (preview/build)
  - `test_api_export.py` (export)
- If selection results differ from expectation:
  - set breakpoints in `services/portfolio_engine.py`
  - validate:
    - eligible product sets
    - brand grouping
    - scored/ranked order

---

## 8) Docs & Sources of Truth
- Canonical API contracts:
  - `pcm_engine/schemas/*.py`
- Orchestration:
  - `pcm_engine/services/portfolio_engine.py`
- Core math:
  - `pcm_engine/core/*`
- Export:
  - `pcm_engine/services/xlsx_exporter.py`

---
