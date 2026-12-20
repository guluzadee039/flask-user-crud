import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)
DATABASE = "users.db"


def get_db():
    """Open a new SQLite connection that returns rows as dict-like objects."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the users table if it does not exist yet."""
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id    INTEGER PRIMARY KEY AUTOINCREMENT,
                name  TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                age   INTEGER,
                role  TEXT DEFAULT 'user'
            )
            """
        )


def row_to_dict(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "age": row["age"],
        "role": row["role"],
    }


def is_valid_age(value):
    # bool is a subclass of int, so it is rejected explicitly
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


# ---------- JSON error handlers (every error response is JSON) ----------

@app.errorhandler(404)
def not_found(_error):
    return jsonify({"error": "Resource not found"}), 404


@app.errorhandler(405)
def method_not_allowed(_error):
    return jsonify({"error": "Method not allowed"}), 405


@app.errorhandler(500)
def internal_error(_error):
    return jsonify({"error": "Internal server error"}), 500


# ---------- CREATE ----------

@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    name = data.get("name")
    email = data.get("email")
    age = data.get("age")
    role = data.get("role", "user")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Field 'name' is required"}), 400
    if not isinstance(email, str) or not email.strip():
        return jsonify({"error": "Field 'email' is required"}), 400
    if age is not None and not is_valid_age(age):
        return jsonify({"error": "Field 'age' must be a positive integer"}), 400
    if not isinstance(role, str) or not role.strip():
        return jsonify({"error": "Field 'role' must be a non-empty string"}), 400

    try:
        with get_db() as conn:
            cursor = conn.execute(
                "INSERT INTO users (name, email, age, role) VALUES (?, ?, ?, ?)",
                (name.strip(), email.strip().lower(), age, role.strip()),
            )
            new_id = cursor.lastrowid
            row = conn.execute("SELECT * FROM users WHERE id = ?", (new_id,)).fetchone()
    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already exists"}), 400

    return jsonify(row_to_dict(row)), 201


# ---------- READ ----------

@app.route("/users", methods=["GET"])
def get_users():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM users ORDER BY id").fetchall()
    return jsonify([row_to_dict(r) for r in rows]), 200


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify(row_to_dict(row)), 200


# ---------- UPDATE ----------

@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    with get_db() as conn:
        existing = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if existing is None:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Request body must be a non-empty JSON object"}), 400

    allowed = {"name", "email", "age", "role"}
    unknown = set(data) - allowed
    if unknown:
        return jsonify({"error": f"Unknown field(s): {', '.join(sorted(unknown))}"}), 400

    updated = row_to_dict(existing)

    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            return jsonify({"error": "Field 'name' cannot be empty"}), 400
        updated["name"] = name.strip()

    if "email" in data:
        email = data["email"]
        if not isinstance(email, str) or not email.strip():
            return jsonify({"error": "Field 'email' cannot be empty"}), 400
        updated["email"] = email.strip().lower()

    if "age" in data:
        age = data["age"]
        if age is not None and not is_valid_age(age):
            return jsonify({"error": "Field 'age' must be a positive integer"}), 400
        updated["age"] = age

    if "role" in data:
        role = data["role"]
        if not isinstance(role, str) or not role.strip():
            return jsonify({"error": "Field 'role' cannot be empty"}), 400
        updated["role"] = role.strip()

    try:
        with get_db() as conn:
            conn.execute(
                "UPDATE users SET name = ?, email = ?, age = ?, role = ? WHERE id = ?",
                (updated["name"], updated["email"], updated["age"], updated["role"], user_id),
            )
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already exists"}), 400

    return jsonify(row_to_dict(row)), 200


# ---------- DELETE ----------

@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    with get_db() as conn:
        cursor = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    if cursor.rowcount == 0:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"message": f"User {user_id} deleted successfully"}), 200


init_db()

if __name__ == "__main__":
    app.run(debug=True)
