from __future__ import annotations

from pathlib import Path

import pytest

from pcm_engine.services.workbook_parser import parse_workbook_from_xlsx_bytes


def test_parse_smoke_returns_parsed_structure() -> None:
    p = Path(__file__).resolve().parent.parent / "data" / "run-8.xlsx"
    content = p.read_bytes()
    parsed = parse_workbook_from_xlsx_bytes(p.name, content)
    assert parsed.workbook_id
    assert parsed.numeric_columns
    assert parsed.products
    assert parsed.products[0].metrics["ip_concern"] is False
