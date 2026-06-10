from __future__ import annotations

import io

from fastapi.testclient import TestClient

from pcm_engine.main import app


client = TestClient(app)


def _upload_and_parse_workbook(workbook_bytes: bytes) -> dict:
    resp = client.post(
        "/api/v1/workbooks/parse",
        files={
            "file": (
                "run-8.xlsx",
                io.BytesIO(workbook_bytes),
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )
    assert resp.status_code == 200, resp.text
    return resp.json()


def _data_file():
    # mirrors other tests: pcmEngine/tests -> pcmEngine/../data/run-8.xlsx
    from pathlib import Path

    return Path(__file__).resolve().parent.parent / "data" / "run-8.xlsx"


def test_export_returns_non_empty_xlsx() -> None:
    p = _data_file()
    with p.open("rb") as f:
        workbook_bytes = f.read()

    parsed = _upload_and_parse_workbook(workbook_bytes)
    workbook_id = parsed["workbook_id"]

    export_payload = {
        "workbook_id": workbook_id,
        "filename": "portfolios.xlsx",
        "filters": {"parameter_ranges": []},
        "portfolio": {"portfolio_level": "category", "presentation_mode": "brand"},
        "construction": {
            "budget": 2000.0,
            "purchase_discount": 0.3,
            "moq": 10,
            "max_concentration_pct": 40.0,
        },
        "schema_version": "1.0",
    }

    resp = client.post("/api/v1/portfolios/export", json=export_payload)
    assert resp.status_code == 200, resp.text
    assert (
        resp.headers["content-type"]
        == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    assert resp.content is not None
    assert len(resp.content) > 1024
