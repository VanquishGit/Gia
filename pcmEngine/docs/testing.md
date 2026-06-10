# pcmEngine Testing

## Prerequisites

- Python 3.11+
- Dependencies installed (see `pcmEngine/pyproject.toml`)

## Run all tests

```bash
pytest -q
```

## Run a specific test file

```bash
python -m pytest pcmEngine/tests/test_api_export.py
```

## What’s covered

- API smoke/integration tests live under `pcmEngine/tests/`
- Phase coverage is tracked in `pcmEngine/TODO.md`

## Notes

- Tests use `pcmEngine/data/run-8.xlsx` as the input workbook.
- `workbook_id` is created by calling `/api/v1/workbooks/parse` and then reused for portfolio operations.

