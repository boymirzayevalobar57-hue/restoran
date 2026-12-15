import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from app import create_app


@pytest.fixture
def client():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    app = create_app({"DATABASE": path, "TESTING": True})
    yield app.test_client()
    os.remove(path)


def test_index_and_health(client):
    assert client.get("/").status_code == 200
    assert client.get("/health").get_json()["mode"] == "monolith"


def test_menu_crud_and_search(client):
    r = client.post("/menu/add", data={"name": "Manti", "price": "30000", "category_id": "2"}, follow_redirects=True)
    assert "Manti" in r.get_data(as_text=True)
    assert "Manti" in client.get("/menu?q=Man").get_data(as_text=True)
    assert "Osh" not in client.get("/menu?q=Man").get_data(as_text=True)
    client.post("/menu/7/edit", data={"name": "Manti katta", "price": "35000", "category_id": "2"})
    assert "Manti katta" in client.get("/menu").get_data(as_text=True)
    client.post("/menu/7/delete")
    assert "Manti katta" not in client.get("/menu").get_data(as_text=True)


def test_menu_validation(client):
    r = client.post("/menu/add", data={"name": "", "price": "-5", "category_id": "1"})
    assert "kiritilsin" in r.get_data(as_text=True)


def test_order_flow_and_status(client):
    r = client.post("/orders/new", data={"table_no": "4", "qty_1": "2", "qty_5": "1"}, follow_redirects=True)
    html = r.get_data(as_text=True)
    assert "84000" in html and "yangi" in html            # 2*38000 + 8000
    client.post("/orders/1/status", data={"status": "tayyorlanmoqda"})
    client.post("/orders/1/status", data={"status": "tayyor"})
    assert "tayyor" in client.get("/orders/1").get_data(as_text=True)
    r = client.post("/orders/1/status", data={"status": "yangi"}, follow_redirects=True)
    assert "mumkin emas" in r.get_data(as_text=True)
    client.post("/orders/1/delete")
    assert client.get("/orders/1").status_code == 404
