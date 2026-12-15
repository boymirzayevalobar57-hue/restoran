"""Buyurtma holatini kuzatish moduli - MONOLIT ichidagi (lokal) variant."""
from datetime import datetime

# Ruxsat etilgan holat o'tishlari
TRANSITIONS = {
    "yangi": ["tayyorlanmoqda", "bekor"],
    "tayyorlanmoqda": ["tayyor", "bekor"],
    "tayyor": ["yetkazildi"],
    "yetkazildi": [],
    "bekor": [],
}


def init_status(db, order_id):
    db.execute(
        "INSERT INTO status_history (order_id, status, changed_at) VALUES (?,?,?)",
        (order_id, "yangi", datetime.now().isoformat(timespec="seconds")),
    )
    db.commit()


def get_status(db, order_id):
    row = db.execute(
        "SELECT status FROM status_history WHERE order_id=? ORDER BY id DESC LIMIT 1",
        (order_id,),
    ).fetchone()
    return row["status"] if row else None


def get_statuses(db, order_ids):
    return {oid: get_status(db, oid) for oid in order_ids}


def set_status(db, order_id, new_status):
    current = get_status(db, order_id)
    if current is None:
        raise ValueError("Buyurtma topilmadi")
    if new_status not in TRANSITIONS.get(current, []):
        raise ValueError(f"'{current}' holatidan '{new_status}' holatiga o'tib bo'lmaydi (mumkin emas)")
    db.execute(
        "INSERT INTO status_history (order_id, status, changed_at) VALUES (?,?,?)",
        (order_id, new_status, datetime.now().isoformat(timespec="seconds")),
    )
    db.commit()
    return new_status


def get_history(db, order_id):
    rows = db.execute(
        "SELECT status, changed_at FROM status_history WHERE order_id=? ORDER BY id",
        (order_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def allowed_next(status):
    return TRANSITIONS.get(status, [])
