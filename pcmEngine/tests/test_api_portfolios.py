from __future__ import annotations

import io

import pytest
from fastapi.testclient import TestClient

from pcm_engine.main import app


client = TestClient(app)


@pytest.fixture(scope="session")
def sample_workbook_bytes() -> bytes:
    # uses existing test fixture data in pcmEngine/data
    from pathlib import Path

    p = Path(__file__).resolve().parent.parent / "data" / "run-8.xlsx"
    return p.read_bytes()


def _upload_and_parse(workbook_bytes: bytes):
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


def test_preview_returns_200(sample_workbook_bytes: bytes):
    parsed = _upload_and_parse(sample_workbook_bytes)
    workbook_id = parsed["workbook_id"]

    preview_payload = {
        "workbook_id": workbook_id,
        "filters": {"parameter_ranges": []},
        "portfolio": {"portfolio_level": "category", "presentation_mode": "brand"},
        "construction": {
            "budget": 2000.0,
            "purchase_discount": 0.3,
            "moq": 10,
            "max_concentration_pct": 40.0,
        },
    }

    resp = client.post("/api/v1/portfolios/preview", json=preview_payload)
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "portfolios" in data


def test_build_returns_200(sample_workbook_bytes: bytes):
    parsed = _upload_and_parse(sample_workbook_bytes)
    workbook_id = parsed["workbook_id"]

    build_payload = {
        "workbook_id": workbook_id,
        "filters": {"parameter_ranges": []},
        "portfolio": {"portfolio_level": "category", "presentation_mode": "brand"},
        "construction": {
            "budget": 2000.0,
            "purchase_discount": 0.3,
            "moq": 10,
            "max_concentration_pct": 40.0,
        },
    }

    resp = client.post("/api/v1/portfolios/build", json=build_payload)
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "portfolios" in data
    assert "filter_summary" in data
