# pcmEngine TODO

## Phase 1 (approved)
- [x] Create API health router (`/api/v1/health`).
- [x] Add health smoke test (`tests/test_api_health.py`).
- [x] Run `pytest` to confirm health test passes.


## Phase 2
- [x] Implement column mapping + type coercion per spec.
- [x] Add unit tests.

## Phase 3
- [x] Implement workbook parsing + metadata + caching.
- [x] Add integration + smoke tests.
- [x] Align `parse_workbook_from_xlsx_bytes()` with `schemas/workbook.py` by returning real `ParsedWorkbook.products` as `RankedProduct` objects.



## Phase 4
- [x] Implement filtering engine + unit tests.


## Phase 5
- [x] Implement grouping + brand scoring + ranking + unit tests.


## Phase 6
- [x] Implement portfolio engine orchestrator + integration + golden tests.


## Phase 7
- [x] Implement XLSX exporter + integration/smoke tests.


## Phase 8
- [ ] Add docs + developer instructions.

