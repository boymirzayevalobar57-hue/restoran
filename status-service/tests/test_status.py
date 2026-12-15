import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from app import create_app


@pytest.fixture
def client():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    app = create_app({"DATABASE": path, "API_KEY": "k"})
    yield app.test_client()
    os.remove(path)

H = {"X-API-Key": "k"}


def test_requires_key(client):
    assert client.get("/api/status/1").status_code == 401
    assert client.get("/health").status_code == 200


def test_create_and_transition(client):
    assert client.post("/api/status", json={"order_id": 1, "status": "yangi"}, headers=H).status_code == 201
    assert client.put("/api/status/1", json={"status": "tayyorlanmoqda"}, headers=H).status_code == 200
    assert client.put("/api/status/1", json={"status": "yetkazildi"}, headers=H).status_code == 400
    assert client.get("/api/status/1", headers=H).get_json()["status"] == "tayyorlanmoqda"
    assert len(client.get("/api/status/1/history", headers=H).get_json()) == 2


def test_bulk_and_404(client):
    client.post("/api/status", json={"order_id": 5}, headers=H)
    assert client.get("/api/status?ids=5,6", headers=H).get_json() == {"5": "yangi", "6": None}
    assert client.get("/api/status/99", headers=H).status_code == 404
