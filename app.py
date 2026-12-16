
from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("profiles.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS profiles (
            telegram_id INTEGER PRIMARY KEY,
            first_name TEXT,
            last_name TEXT
        )
    """)

    conn.commit()
    conn.close()


init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/profile", methods=["POST"])
def create_profile():
    data = request.json

    telegram_id = data["telegram_id"]
    first_name = data["first_name"]
    last_name = data["last_name"]

    conn = sqlite3.connect("profiles.db")

    conn.execute("""
        INSERT INTO profiles
        (telegram_id, first_name, last_name)
        VALUES (?, ?, ?)

        ON CONFLICT(telegram_id)
        DO UPDATE SET
        first_name=excluded.first_name,
        last_name=excluded.last_name
    """, (telegram_id, first_name, last_name))

    conn.commit()
    conn.close()

    return jsonify({"status": "saved"})


@app.route("/profile/<int:telegram_id>")
def get_profile(telegram_id):
    conn = sqlite3.connect("profiles.db")

    cursor = conn.execute(
        "SELECT first_name, last_name FROM profiles WHERE telegram_id=?",
        (telegram_id,)
    )

    profile = cursor.fetchone()
    conn.close()

    if profile:
        return jsonify({
            "first_name": profile[0],
            "last_name": profile[1]
        })

    return jsonify({"profile": None})


if __name__ == "__main__":
    app.run(debug=True)
