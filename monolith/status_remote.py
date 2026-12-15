"""Buyurtma holatini kuzatish - MIKROSERVIS orqali (HTTP REST API mijozi)."""
import os
import requests

TRANSITIONS = {
    "yangi": ["tayyorlanmoqda", "bekor"],
    "tayyorlanmoqda": ["tayyor", "bekor"],
    "tayyor": ["yetkazildi"],
    "yetkazildi": [],
    "bekor": [],
}


def _url():
    return os.environ.get("STATUS_SERVICE_URL", "http://localhost:5001").rstrip("/")


def _headers():
    return {"X-API-Key": os.environ.get("STATUS_API_KEY", "")}


def _timeout():
    return float(os.environ.get("STATUS_TIMEOUT", "3"))


def init_status(db, order_id):
    r = requests.post(f"{_url()}/api/status", json={"order_id": order_id, "status": "yangi"},
                      headers=_headers(), timeout=_timeout())
    r.raise_for_status()


def get_status(db, order_id):
    r = requests.get(f"{_url()}/api/status/{order_id}", headers=_headers(), timeout=_timeout())
    return r.json()["status"] if r.status_code == 200 else None


def get_statuses(db, order_ids):
    if not order_ids:
        return {}
    ids = ",".join(str(i) for i in order_ids)
    r = requests.get(f"{_url()}/api/status", params={"ids": ids},
                     headers=_headers(), timeout=_timeout())
    r.raise_for_status()
    data = r.json()
    return {int(k): v for k, v in data.items()}


def set_status(db, order_id, new_status):
    r = requests.put(f"{_url()}/api/status/{order_id}", json={"status": new_status},
                     headers=_headers(), timeout=_timeout())
    if r.status_code != 200:
        raise ValueError(r.json().get("error", "Xizmat xatosi"))
    return new_status


def get_history(db, order_id):
    r = requests.get(f"{_url()}/api/status/{order_id}/history",
                     headers=_headers(), timeout=_timeout())
    return r.json() if r.status_code == 200 else []


def allowed_next(status):
    return TRANSITIONS.get(status, [])
