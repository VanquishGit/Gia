from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from pcm_engine.main import app


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(app)


def _data_file() -> Path:
    return Path(__file__).resolve().parent.parent / "data" / "run-8.xlsx"


def test_inspect_valid_file_returns_200(client: TestClient) -> None:
    p = _data_file()
    with p.open("rb") as f:
        r = client.post(
            "/api/v1/workbooks/inspect",
            files={
                "file": (
                    p.name,
                    f,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )
    assert r.status_code == 200
    assert "sheets" in r.json()


def test_parse_valid_file_returns_workbook_id(client: TestClient) -> None:
    p = _data_file()
    with p.open("rb") as f:
        r = client.post(
            "/api/v1/workbooks/parse",
            files={
                "file": (
                    p.name,
                    f,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )
    assert r.status_code == 200
    body = r.json()
    assert "workbook_id" in body
    assert "numeric_columns" in body
