from fastapi.testclient import TestClient
import backend.main as main
def auth(): return {"Authorization":"Bearer test-secret"}
def test_health():
    client=TestClient(main.app); response=client.get("/api/v1/health")
    assert response.status_code==200 and response.json()["status"]=="ok"
    assert response.json()["version"]=="0.2.0"
def test_auth_required(monkeypatch):
    monkeypatch.setattr(main,"API_TOKEN","test-secret"); monkeypatch.setattr(main,"ALLOW_OPEN",False)
    client=TestClient(main.app)
    assert client.get("/api/v1/memory").status_code==401
    assert client.get("/api/v1/memory",headers=auth()).status_code==200
def test_memory_api_read_write(monkeypatch,tmp_path):
    import base64
    from backend.memory import VirtualMemory
    monkeypatch.setattr(main,"API_TOKEN","test-secret"); monkeypatch.setattr(main,"ALLOW_OPEN",False)
    old=main.memory; main.memory=VirtualMemory(str(tmp_path/"api-memory.bin"),1)
    try:
        client=TestClient(main.app)
        assert client.post("/api/v1/memory/allocate",headers=auth(),json={"size_bytes":32}).status_code==200
        data=base64.b64encode(b"test").decode()
        assert client.post("/api/v1/memory/write",headers=auth(),json={"offset_bytes":4,"data_base64":data}).status_code==200
        response=client.post("/api/v1/memory/read",headers=auth(),json={"offset_bytes":4,"length_bytes":4})
        assert response.status_code==200 and base64.b64decode(response.json()["data_base64"])==b"test"
    finally: main.memory=old
