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

def test_finds_error_rate_runbook(client):
    created = client.post("/alerts", json={
        "service": "payments-api",
        "severity": "critical",
        "message": "Error rate above 5%",
    }).json()
    response = client.get(f"/alerts/{created['id']}/runbooks")
    assert response.json()[0]["file"] == "high-error-rate.md"

def test_diagnosis_uses_llm(client, monkeypatch):
    monkeypatch.setattr(main, "suggest_causes", lambda alert, matches: "fake answer")
    monkeypatch.setattr(main, "semantic_search", lambda query: [])
    alert = {"service": "api", "severity": "critical", "message": "Disk full"}
    created = client.post("/alerts", json=alert).json()
    response = client.post(f"/alerts/{created['id']}/diagnosis")
    assert response.json()["suggestion"] == "fake answer"
