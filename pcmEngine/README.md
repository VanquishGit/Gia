# pcmEngine

FastAPI backend for constructing sourcing portfolios from GiantsEye’s scoring-engine workbooks.

## Project structure

- `pcmEngine/src/pcm_engine/` — FastAPI app, schemas, services, core logic
- `pcmEngine/tests/` — pytest test suite (API smoke/integration + phase unit tests)
- `pcmEngine/docs/` — developer documentation

## Setup

From `pcmEngine/`:

```bash
python -m pip install -e .[dev]
```

## Run the API

```bash
uvicorn pcm_engine.main:app --reload --port 8000
```

## Run tests

```bash
pytest -q
```

### Quick export smoke test (API)

1) Parse workbook:

```bash
curl -sS -X POST "http://localhost:8000/api/v1/workbooks/parse" \
  -F "file=@data/run-8.xlsx"
```

2) Export portfolios:

```bash
curl -sS -X POST "http://localhost:8000/api/v1/portfolios/export" \
  -H "Content-Type: application/json" \
  -d '{
    "schema_version": "1.0",
    "workbook_id": "<workbook_id_from_step_1>",
    "filename": "portfolios.xlsx",
    "filters": {"parameter_ranges": []},
    "portfolio": {"portfolio_level": "category", "presentation_mode": "brand"},
    "construction": {"budget": 2000.0, "purchase_discount": 0.3, "moq": 10, "max_concentration_pct": 40.0}
  }' \
  --output portfolios.xlsx
```

## Docs

- API reference: `docs/api.md`
- Testing guide: `docs/testing.md`

