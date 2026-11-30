from app.main import app
from fastapi.testclient import TestClient


def test_health_returns_ok():
    response = TestClient(app).get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
