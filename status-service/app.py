"""Buyurtma holatini kuzatish mikroservisi (alohida Flask xizmati, o'z bazasi bilan)."""
import os
import sqlite3
from datetime import datetime
from flask import Flask, g, jsonify, request

TRANSITIONS = {
    "yangi": ["tayyorlanmoqda", "bekor"],
    "tayyorlanmoqda": ["tayyor", "bekor"],
    "tayyor": ["yetkazildi"],
    "yetkazildi": [],
    "bekor": [],
}


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["DATABASE"] = os.environ.get("STATUS_DB_PATH", "status.db")
    app.config["API_KEY"] = os.environ.get("STATUS_API_KEY", "")
    if test_config:
        app.config.update(test_config)

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(exc):
        db = g.pop("db", None)
        if db:
            db.close()

    db0 = sqlite3.connect(app.config["DATABASE"])
    db0.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "order_id INTEGER NOT NULL, status TEXT NOT NULL, changed_at TEXT NOT NULL)")
    db0.commit()
    db0.close()

    @app.before_request
    def check_key():
        # /health ochiq, qolgan endpointlar API kalit bilan himoyalangan
        if request.path == "/health":
            return None
        key = app.config["API_KEY"]
        if key and request.headers.get("X-API-Key") != key:
            return jsonify(error="Ruxsat yo'q"), 401

    def current(db, oid):
        r = db.execute("SELECT status FROM history WHERE order_id=? ORDER BY id DESC LIMIT 1",
                       (oid,)).fetchone()
        return r["status"] if r else None

    def add(db, oid, st):
        db.execute("INSERT INTO history (order_id,status,changed_at) VALUES (?,?,?)",
                   (oid, st, datetime.now().isoformat(timespec="seconds")))
        db.commit()

    @app.get("/health")
    def health():
        return jsonify(status="ok", service="status-service")

    @app.post("/api/status")
    def create():
        data = request.get_json(silent=True) or {}
        oid, st = data.get("order_id"), data.get("status", "yangi")
        if not isinstance(oid, int) or st != "yangi":
            return jsonify(error="order_id (son) va boshlang'ich holat 'yangi' bo'lishi kerak"), 400
        db = get_db()
        if current(db, oid) is not None:
            return jsonify(error="Bu buyurtma allaqachon ro'yxatda"), 409
        add(db, oid, st)
        return jsonify(order_id=oid, status=st), 201

    @app.get("/api/status")
    def bulk():
        ids = [int(x) for x in request.args.get("ids", "").split(",") if x.strip().isdigit()]
        db = get_db()
        return jsonify({str(i): current(db, i) for i in ids})

    @app.get("/api/status/<int:oid>")
    def one(oid):
        st = current(get_db(), oid)
        if st is None:
            return jsonify(error="Topilmadi"), 404
        return jsonify(order_id=oid, status=st)

    @app.put("/api/status/<int:oid>")
    def update(oid):
        new = (request.get_json(silent=True) or {}).get("status")
        db = get_db()
        cur = current(db, oid)
        if cur is None:
            return jsonify(error="Topilmadi"), 404
        if new not in TRANSITIONS[cur]:
            return jsonify(error=f"'{cur}' holatidan '{new}' holatiga o'tib bo'lmaydi (mumkin emas)"), 400
        add(db, oid, new)
        return jsonify(order_id=oid, status=new)

    @app.get("/api/status/<int:oid>/history")
    def history(oid):
        rows = get_db().execute("SELECT status, changed_at FROM history WHERE order_id=? ORDER BY id",
                                (oid,)).fetchall()
        return jsonify([dict(r) for r in rows])

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5001)))
