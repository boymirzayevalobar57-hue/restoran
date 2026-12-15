"""Restoran buyurtmalarini boshqarish tizimi (monolit ilova, Flask + SQLite)."""
import os
import sqlite3
from flask import Flask, g, render_template, request, redirect, url_for, flash, jsonify


def create_app(test_config=None):
    app = Flask(__name__)
    # Maxfiy ma'lumotlar environment variables orqali olinadi
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
    app.config["DATABASE"] = os.environ.get("DATABASE_PATH", "restoran.db")
    app.config["USE_STATUS_SERVICE"] = os.environ.get("USE_STATUS_SERVICE", "0") == "1"
    if test_config:
        app.config.update(test_config)

    # ---- Baza bilan ishlash ----
    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys = ON")
        return g.db

    @app.teardown_appcontext
    def close_db(exc):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db():
        db = sqlite3.connect(app.config["DATABASE"])
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE);
            CREATE TABLE IF NOT EXISTS menu_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price INTEGER NOT NULL CHECK (price > 0),
                category_id INTEGER NOT NULL REFERENCES categories(id));
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_no INTEGER NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
                menu_item_id INTEGER NOT NULL REFERENCES menu_items(id),
                qty INTEGER NOT NULL CHECK (qty > 0));
            CREATE TABLE IF NOT EXISTS status_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                status TEXT NOT NULL,
                changed_at TEXT NOT NULL);
            """
        )
        if db.execute("SELECT COUNT(*) FROM categories").fetchone()[0] == 0:
            db.executemany("INSERT INTO categories (name) VALUES (?)",
                           [("Birinchi taomlar",), ("Ikkinchi taomlar",), ("Ichimliklar",)])
            db.executemany("INSERT INTO menu_items (name, price, category_id) VALUES (?,?,?)",
                           [("Lag'mon", 38000, 1), ("Mastava", 32000, 1), ("Osh", 45000, 2),
                            ("Shashlik", 18000, 2), ("Choy", 8000, 3), ("Kompot", 10000, 3)])
        db.commit()
        db.close()

    init_db()

    # ---- Holatni kuzatish modulini tanlash (monolit yoki mikroservis) ----
    if app.config["USE_STATUS_SERVICE"]:
        import status_remote as status
    else:
        import status_local as status

    def order_total(db, order_id):
        row = db.execute(
            "SELECT COALESCE(SUM(m.price * oi.qty), 0) AS total FROM order_items oi "
            "JOIN menu_items m ON m.id = oi.menu_item_id WHERE oi.order_id = ?",
            (order_id,)).fetchone()
        return row["total"]

    # ---- Bosh sahifa: buyurtmalar ro'yxati ----
    @app.route("/")
    def index():
        db = get_db()
        orders = db.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
        statuses = status.get_statuses(db, [o["id"] for o in orders])
        rows = [{"id": o["id"], "table_no": o["table_no"], "created_at": o["created_at"],
                 "total": order_total(db, o["id"]), "status": statuses.get(o["id"], "-")}
                for o in orders]
        return render_template("index.html", orders=rows)

    # ---- Menyu: ko'rish, qidirish, qo'shish, tahrirlash, o'chirish ----
    @app.route("/menu")
    def menu():
        q = request.args.get("q", "").strip()
        db = get_db()
        items = db.execute(
            "SELECT m.*, c.name AS category FROM menu_items m JOIN categories c "
            "ON c.id = m.category_id WHERE m.name LIKE ? ORDER BY c.name, m.name",
            (f"%{q}%",)).fetchall()
        return render_template("menu.html", items=items, q=q)

    @app.route("/menu/add", methods=["GET", "POST"])
    def menu_add():
        db = get_db()
        cats = db.execute("SELECT * FROM categories ORDER BY name").fetchall()
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            price = request.form.get("price", "")
            if not name or not price.isdigit() or int(price) <= 0:
                flash("Nomi va narxi (musbat son) to'g'ri kiritilsin", "error")
            else:
                db.execute("INSERT INTO menu_items (name, price, category_id) VALUES (?,?,?)",
                           (name, int(price), request.form["category_id"]))
                db.commit()
                flash("Taom qo'shildi", "ok")
                return redirect(url_for("menu"))
        return render_template("menu_form.html", cats=cats, item=None)

    @app.route("/menu/<int:item_id>/edit", methods=["GET", "POST"])
    def menu_edit(item_id):
        db = get_db()
        item = db.execute("SELECT * FROM menu_items WHERE id=?", (item_id,)).fetchone()
        if item is None:
            return "Topilmadi", 404
        cats = db.execute("SELECT * FROM categories ORDER BY name").fetchall()
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            price = request.form.get("price", "")
            if not name or not price.isdigit() or int(price) <= 0:
                flash("Nomi va narxi (musbat son) to'g'ri kiritilsin", "error")
            else:
                db.execute("UPDATE menu_items SET name=?, price=?, category_id=? WHERE id=?",
                           (name, int(price), request.form["category_id"], item_id))
                db.commit()
                flash("Taom yangilandi", "ok")
                return redirect(url_for("menu"))
        return render_template("menu_form.html", cats=cats, item=item)

    @app.route("/menu/<int:item_id>/delete", methods=["POST"])
    def menu_delete(item_id):
        db = get_db()
        try:
            db.execute("DELETE FROM menu_items WHERE id=?", (item_id,))
            db.commit()
            flash("Taom o'chirildi", "ok")
        except sqlite3.IntegrityError:
            flash("Bu taom buyurtmalarda ishlatilgan, o'chirib bo'lmaydi", "error")
        return redirect(url_for("menu"))

    # ---- Buyurtmalar ----
    @app.route("/orders/new", methods=["GET", "POST"])
    def order_new():
        db = get_db()
        items = db.execute("SELECT * FROM menu_items ORDER BY name").fetchall()
        if request.method == "POST":
            table_no = request.form.get("table_no", "")
            if not table_no.isdigit() or int(table_no) <= 0:
                flash("Stol raqami musbat son bo'lsin", "error")
                return render_template("order_new.html", items=items)
            lines = []
            for it in items:
                qty = request.form.get(f"qty_{it['id']}", "0")
                if qty.isdigit() and int(qty) > 0:
                    lines.append((it["id"], int(qty)))
            if not lines:
                flash("Kamida bitta taom tanlang", "error")
                return render_template("order_new.html", items=items)
            cur = db.execute("INSERT INTO orders (table_no) VALUES (?)", (int(table_no),))
            oid = cur.lastrowid
            db.executemany("INSERT INTO order_items (order_id, menu_item_id, qty) VALUES (?,?,?)",
                           [(oid, mid, q) for mid, q in lines])
            db.commit()
            status.init_status(db, oid)
            flash(f"Buyurtma #{oid} yaratildi", "ok")
            return redirect(url_for("order_detail", order_id=oid))
        return render_template("order_new.html", items=items)

    @app.route("/orders/<int:order_id>")
    def order_detail(order_id):
        db = get_db()
        order = db.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        if order is None:
            return "Topilmadi", 404
        lines = db.execute(
            "SELECT m.name, m.price, oi.qty, m.price*oi.qty AS sum FROM order_items oi "
            "JOIN menu_items m ON m.id=oi.menu_item_id WHERE oi.order_id=?", (order_id,)).fetchall()
        current = status.get_status(db, order_id)
        return render_template("order_detail.html", order=order, lines=lines,
                               total=order_total(db, order_id), current=current,
                               next_states=status.allowed_next(current),
                               history=status.get_history(db, order_id))

    @app.route("/orders/<int:order_id>/status", methods=["POST"])
    def order_status(order_id):
        db = get_db()
        try:
            status.set_status(db, order_id, request.form.get("status", ""))
            flash("Holat yangilandi", "ok")
        except ValueError as e:
            flash(str(e), "error")
        return redirect(url_for("order_detail", order_id=order_id))

    @app.route("/orders/<int:order_id>/delete", methods=["POST"])
    def order_delete(order_id):
        db = get_db()
        db.execute("DELETE FROM orders WHERE id=?", (order_id,))
        db.commit()
        flash("Buyurtma o'chirildi", "ok")
        return redirect(url_for("index"))

    # ---- Texnik endpointlar ----
    @app.route("/health")
    def health():
        return jsonify(status="ok", mode="microservice" if app.config["USE_STATUS_SERVICE"] else "monolith")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
