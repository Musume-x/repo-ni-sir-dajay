import os
import sqlite3
from pathlib import Path

from flask import (
    Flask,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    send_from_directory,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "app.db"
LANDING_PATH = BASE_DIR / "Pages" / "LandingPage" / "landing.html"


def create_app() -> Flask:
    app = Flask(__name__, static_folder="static", template_folder="templates")
    # Dev-friendly secret key; override with env var for production.
    app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    def get_db() -> sqlite3.Connection:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_db() -> None:
        conn = get_db()
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  email TEXT NOT NULL UNIQUE,
                  password_hash TEXT NOT NULL,
                  created_at TEXT NOT NULL DEFAULT (datetime('now'))
                );
                """
            )
            conn.commit()
        finally:
            conn.close()

    init_db()

    def current_user():
        user_id = session.get("user_id")
        if not user_id:
            return None
        return {"id": user_id, "name": session.get("user_name"), "email": session.get("user_email")}

    def require_login():
        if not session.get("user_id"):
            return redirect(url_for("login_page"))
        return None

    @app.get("/assets/<path:filename>")
    def assets(filename: str):
        # Serves files referenced by landing.html like /assets/icons/... and /assets/images/...
        return send_from_directory(BASE_DIR / "assets", filename)

    @app.get("/")
    def login_page():
        if session.get("user_id"):
            return redirect(url_for("home_page"))
        return render_template("login.html")

    @app.get("/register")
    def register_page():
        if session.get("user_id"):
            return redirect(url_for("home_page"))
        return render_template("register.html")

    @app.get("/home")
    def home_page():
        gate = require_login()
        if gate:
            return gate
        return render_template("home.html", user=current_user())

    @app.get("/landing")
    def landing_page():
        gate = require_login()
        if gate:
            return gate
        if not LANDING_PATH.exists():
            return "Landing page not found.", 404
        return send_file(LANDING_PATH)

    @app.get("/about")
    def about_page():
        gate = require_login()
        if gate:
            return gate
        return render_template("about.html", title="About • AIDRA", user=current_user())

    @app.get("/services")
    def services_page():
        gate = require_login()
        if gate:
            return gate
        return render_template("services.html", title="Services • AIDRA", user=current_user())

    @app.get("/contact")
    def contact_page():
        gate = require_login()
        if gate:
            return gate
        return render_template("contact.html", title="Contact • AIDRA", user=current_user())

    @app.get("/api/me")
    def api_me():
        user = current_user()
        if not user:
            return jsonify({"ok": False, "error": "not_authenticated"}), 401
        return jsonify({"ok": True, "user": user})

    @app.post("/api/register")
    def api_register():
        data = request.get_json(silent=True) or {}
        name = (data.get("name") or "").strip()
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        if not name or not email or not password:
            return jsonify({"ok": False, "error": "missing_fields"}), 400
        if len(password) < 6:
            return jsonify({"ok": False, "error": "password_too_short"}), 400

        password_hash = generate_password_hash(password)
        conn = get_db()
        try:
            try:
                cur = conn.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    (name, email, password_hash),
                )
                conn.commit()
            except sqlite3.IntegrityError:
                return jsonify({"ok": False, "error": "email_already_registered"}), 409

            user_id = cur.lastrowid
            session["user_id"] = user_id
            session["user_name"] = name
            session["user_email"] = email

            return jsonify({"ok": True, "user": {"id": user_id, "name": name, "email": email}})
        finally:
            conn.close()

    @app.post("/api/login")
    def api_login():
        data = request.get_json(silent=True) or {}
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        if not email or not password:
            return jsonify({"ok": False, "error": "missing_fields"}), 400

        conn = get_db()
        try:
            row = conn.execute("SELECT id, name, email, password_hash FROM users WHERE email = ?", (email,)).fetchone()
            if not row or not check_password_hash(row["password_hash"], password):
                return jsonify({"ok": False, "error": "invalid_credentials"}), 401

            session["user_id"] = row["id"]
            session["user_name"] = row["name"]
            session["user_email"] = row["email"]
            return jsonify({"ok": True, "user": {"id": row["id"], "name": row["name"], "email": row["email"]}})
        finally:
            conn.close()

    @app.post("/api/logout")
    def api_logout():
        session.clear()
        return jsonify({"ok": True})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=True)

