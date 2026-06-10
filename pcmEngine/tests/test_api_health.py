from __future__ import annotations

from fastapi.testclient import TestClient

from pcm_engine.main import app


def test_health_returns_200_and_shape():
    client = TestClient(app)
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "healthy"
    assert "version" in body
    assert "cached_workbooks" in body
