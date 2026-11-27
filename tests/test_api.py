from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Business Operations Deep Agent"
    assert data["status"] == "ONLINE"


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "UP"
    assert data["database"] == "HEALTHY"
    assert data["agent_graph"] == "COMPILED"


def test_execute_task_api():
    payload = {
        "task": "Customer #4928 reports order #1082 was delivered damaged yesterday, requesting a refund."
    }
    response = client.post("/api/v1/agent/run", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "COMPLETED"
    assert data["decision"] == "APPROVED"
    assert data["requires_human_review"] is False
    assert len(data["actions_taken"]) == 1
    assert "audit_trail" in data


def test_empty_task_bad_request():
    payload = {"task": "   "}
    response = client.post("/api/v1/agent/run", json=payload)
    assert response.status_code == 400


def test_list_sample_orders():
    response = client.get("/api/v1/database/orders")
    assert response.status_code == 200
    orders = response.json()
    assert len(orders) >= 4
