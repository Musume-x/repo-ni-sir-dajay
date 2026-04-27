import os
import sqlite3
from datetime import datetime
from io import BytesIO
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

    @app.get("/experience")
    def experience_page():
        gate = require_login()
        if gate:
            return gate
        return render_template("experience.html", title="Experience • AIDRA", user=current_user())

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

    def render_simple_page(*, title: str, heading: str, description: str = ""):
        gate = require_login()
        if gate:
            return gate
        return render_template(
            "simple_page.html",
            title=title,
            heading=heading,
            description=description,
            user=current_user(),
        )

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

    @app.get("/wallet")
    def wallet_page():
        gate = require_login()
        if gate:
            return gate
        tickets = session.get("tickets", [])
        return render_template("wallet.html", title="Wallet • AIDRA", user=current_user(), tickets=tickets)

    @app.get("/entertainment")
    def entertainment_page():
        gate = require_login()
        if gate:
            return gate
        return render_template("entertainment.html", title="Entertainment Realm • AIDRA", user=current_user())

    @app.get("/sports")
    def sports_page():
        gate = require_login()
        if gate:
            return gate
        return render_template("sports.html", title="Sports Realm • AIDRA", user=current_user())

    @app.get("/attractions")
    def attractions_page():
        gate = require_login()
        if gate:
            return gate
        return render_template("attractions.html", title="Attractions Realm • AIDRA", user=current_user())

    @app.get("/transport")
    def transport_page():
        gate = require_login()
        if gate:
            return gate
        return render_template("transport.html", title="Transport Realm • AIDRA", user=current_user())

    @app.get("/mytickets")
    def mytickets_page():
        gate = require_login()
        if gate:
            return gate
        tickets = session.get("tickets", [])
        return render_template("mytickets.html", title="My Tickets • AIDRA", user=current_user(), tickets=tickets)

    @app.get("/booking-history")
    def booking_history_page():
        return render_simple_page(
            title="Booking History • AIDRA",
            heading="Booking History",
            description="Review your past bookings and receipts.",
        )

    @app.get("/notifications")
    def notifications_page():
        return render_simple_page(
            title="Notifications • AIDRA",
            heading="Notifications & Alerts",
            description="Manage event reminders, updates, and offers.",
        )

    @app.get("/account")
    def account_settings_page():
        return render_simple_page(
            title="Account Settings • AIDRA",
            heading="Account Settings",
            description="Update your details and security preferences.",
        )

    @app.get("/preferences")
    def preferences_page():
        return render_simple_page(
            title="Preferences • AIDRA",
            heading="Preferences",
            description="Customize categories, locations, and display options.",
        )

    @app.get("/support")
    def support_page():
        return render_simple_page(
            title="Support • AIDRA",
            heading="Support & Help",
            description="Get help, report issues, or contact support.",
        )

    @app.get("/watchlist")
    def watchlist_page():
        return render_simple_page(
            title="Watchlist • AIDRA",
            heading="Saved Events / Watchlist",
            description="Keep track of events you want to book later.",
        )

    @app.get("/calendar")
    def calendar_page():
        return render_simple_page(
            title="Calendar Sync • AIDRA",
            heading="Calendar Sync",
            description="Connect your bookings to your calendar.",
        )

    @app.get("/loyalty")
    def loyalty_page():
        return render_simple_page(
            title="Loyalty Points • AIDRA",
            heading="Loyalty Points",
            description="Track and redeem points earned from bookings.",
        )

    @app.post("/api/purchase")
    def api_purchase():
        gate = require_login()
        if gate:
            return jsonify({"ok": False, "error": "not_authenticated"}), 401

        data = request.get_json(silent=True) or {}
        title = (data.get("title") or "").strip()
        realm = (data.get("realm") or "").strip()
        try:
            price = float(data.get("price") or 0)
        except (TypeError, ValueError):
            price = 0.0

        if not title or not realm:
            return jsonify({"ok": False, "error": "missing_fields"}), 400

        purchase = {
            "title": title,
            "realm": realm,
            "price": price,
            "purchased_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
        }

        tickets = session.get("tickets", [])
        tickets.append(purchase)
        session["tickets"] = tickets
        session["last_purchase"] = purchase

        return jsonify({"ok": True, "purchase": purchase})

    @app.get("/receipt")
    def download_receipt():
        """Download a text receipt for the current session user and last purchase."""
        user = current_user()
        if not user:
            return redirect(url_for("login_page"))

        now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
        purchase = session.get("last_purchase")

        lines = [
            "AIDRA Ticketing Receipt",
            "-----------------------",
            f"Issued at: {now}",
            "",
            f"Customer: {user['name']} <{user['email']}>",
            "",
        ]

        if purchase:
            lines.extend(
                [
                    "Purchase details:",
                    f"  Realm : {purchase.get('realm')}",
                    f"  Title : {purchase.get('title')}",
                    f"  Price : ₱{purchase.get('price')}",
                    f"  Time  : {purchase.get('purchased_at')}",
                    "",
                ]
            )
        else:
            lines.extend(
                [
                    "No purchases were recorded in this session.",
                    "",
                ]
            )

        lines.append("Thank you for travelling with AIDRA.")
        content = "\n".join(lines).encode("utf-8")

        buffer = BytesIO(content)
        buffer.seek(0)

        return send_file(
            buffer,
            mimetype="text/plain; charset=utf-8",
            as_attachment=True,
            download_name="aidra-receipt.txt",
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=True)

