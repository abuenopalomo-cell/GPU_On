from fastapi.testclient import TestClient
import backend.main as main

def test_health():
    client = TestClient(main.app)
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_auth_required(monkeypatch):
    monkeypatch.setattr(main, "API_TOKEN", "test-secret")
    monkeypatch.setattr(main, "ALLOW_OPEN", False)
    client = TestClient(main.app)
    assert client.get("/api/v1/memory").status_code == 401
    assert client.get("/api/v1/memory", headers={"Authorization":"Bearer test-secret"}).status_code == 200
