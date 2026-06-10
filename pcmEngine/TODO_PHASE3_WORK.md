# Phase 3 completion checklist (pcmEngine)

- [ ] Align `parse_workbook_from_xlsx_bytes()` with `schemas/workbook.py` by returning real `ParsedWorkbook.products` as `RankedProduct` objects.
- [ ] Ensure `ParsedWorkbook` includes correct `brands` and `numeric_columns` (no breaking changes to stats).
- [ ] Update `routes_workbooks.py` response fields as needed (likely totals derived from `products` / `brands`).
- [ ] Run `pytest` to confirm Phase 3 smoke/integration tests pass.
- [ ] Update repo `pcmEngine/TODO.md` phase 3 entry status if required.

