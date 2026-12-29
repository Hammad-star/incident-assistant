import pytest
from fastapi.testclient import TestClient
import main

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "test.db"))
    main.init_db()
    return TestClient(main.app)

def test_missing_alert_returns_404(client):
    response = client.get("/alerts/99")
    assert response.status_code == 404

def test_invalid_severity_is_rejected(client):
    response = client.post("/alerts", json={
        "service": "payments-api",
        "severity": "banana",
        "message": "Error rate above 5%",
    })
    assert response.status_code == 422
