"""
app.py - Secure Registration and Login System
==============================================
Backend application using Flask and SQLite.
Implements PBKDF2-HMAC-SHA256 password hashing with salt + pepper.

Authors: Napuli, Cosgafa, Hechanova
"""

import os
import sqlite3
import hashlib
import secrets
from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash, jsonify
)

# ---------------------------------------------------------------------------
# Application Setup
# ---------------------------------------------------------------------------

app = Flask(__name__, template_folder='source_code/templates', static_folder='source_code/static')
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, 'source_code', 'users.db')

# Secret key used by Flask to sign session cookies.
# Prefer environment-provided secrets in production. If not set we fall back
# to a generated value for local development.
app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_hex(32)

# ---------------------------------------------------------------------------
# SECURITY CONSTANTS
# ---------------------------------------------------------------------------

# PEPPER: a server-side secret combined with the password before hashing.
# It is NEVER stored in the database. If an attacker dumps the DB they still
# cannot crack hashes without knowing the pepper.
# PEPPER is a server-side secret combined with the password before hashing.
# Keep this out of source control in real deployments. We read it from an
# environment variable with a harmless fallback for local development.
PEPPER = os.environ.get('PEPPER', 'demo-pepper-for-local')

# PBKDF2 configuration — NIST recommends ≥ 310,000 iterations for SHA-256.
HASH_ALGORITHM = "sha256"
HASH_ITERATIONS = 310_000

# ---------------------------------------------------------------------------
# DATABASE HELPERS
# ---------------------------------------------------------------------------

DATABASE = os.path.join(BASE_DIR, 'source_code', 'users.db')


def get_db_connection():
    """Open a connection to the SQLite database and return it.
    
    The row_factory setting makes rows behave like dictionaries so we can
    access columns by name instead of index.
    """
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # allows dict-style access: row["username"]
    return conn


def init_db():
    """Create the users table if it does not already exist.
    
    Schema:
        id            - auto-incrementing primary key
        username      - unique login identifier
        password_hash - hex-encoded PBKDF2 hash (never plain text)
        salt          - per-user random salt (hex string, 64 chars)
    
    The pepper is intentionally absent from the schema — it lives only here
    in the source code (or an environment variable in production).
    """
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT    NOT NULL UNIQUE,
            password_hash TEXT    NOT NULL,
            salt          TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# PASSWORD HASHING UTILITIES
# ---------------------------------------------------------------------------

def generate_salt() -> str:
    """Generate a cryptographically secure random salt (64 hex characters).
    
    Using secrets.token_hex ensures the salt comes from the OS CSPRNG.
    Each user gets their own unique salt, preventing rainbow-table attacks.
    """
    return secrets.token_hex(32)  # 32 bytes → 64 hex chars


def hash_password(password: str, salt: str) -> str:
    """Compute the PBKDF2-HMAC-SHA256 hash for a given password and salt.
    
    The pepper is prepended to the password so an attacker who obtains the
    database (username + hash + salt) still cannot brute-force the hash
    without also knowing the pepper.

    Args:
        password: The plaintext password entered by the user.
        salt:     The per-user hex salt retrieved from / stored in the DB.

    Returns:
        A hex string representing the derived key.
    """
    # Combine: pepper + password + salt to form the value we actually hash.
    # Order is fixed and must be the same at registration and login.
    peppered_password = (PEPPER + password + salt).encode("utf-8")

    dk = hashlib.pbkdf2_hmac(
        hash_name=HASH_ALGORITHM,
        password=peppered_password,
        salt=salt.encode("utf-8"),   # salt must also be bytes for pbkdf2_hmac
        iterations=HASH_ITERATIONS,
    )

    return dk.hex()  # store as a readable hex string


def verify_password(input_password: str, stored_salt: str, stored_hash: str) -> bool:
    """Recompute the hash for input_password and compare with stored_hash.
    
    Uses a timing-safe comparison (secrets.compare_digest) to prevent
    timing side-channel attacks where an attacker could infer information
    from how long the comparison takes.

    Args:
        input_password: Password the user typed at login.
        stored_salt:    Salt value retrieved from the database.
        stored_hash:    Hash value retrieved from the database.

    Returns:
        True if the passwords match, False otherwise.
    """
    computed_hash = hash_password(input_password, stored_salt)
    # secrets.compare_digest prevents timing attacks
    return secrets.compare_digest(computed_hash, stored_hash)


# ---------------------------------------------------------------------------
# PASSWORD STRENGTH VALIDATION (server-side mirror of the JS meter)
# ---------------------------------------------------------------------------

def check_password_strength(password: str) -> str:
    """Return 'weak', 'medium', or 'strong' based on complexity rules.
    
    Rules (must meet ALL 5 for 'strong', at least 3 for 'medium'):
        1. At least one lowercase letter
        2. At least one uppercase letter
        3. At least one digit
        4. At least one special character
        5. Minimum 12 characters
    """
    rules_met = sum([
        any(c.islower() for c in password),          # rule 1
        any(c.isupper() for c in password),          # rule 2
        any(c.isdigit() for c in password),          # rule 3
        any(c in "!@#$%^&*()_+-=[]{}|;':\",./<>?" for c in password),  # rule 4
        len(password) >= 12,                         # rule 5
    ])

    if rules_met == 5:
        return "strong"
    elif rules_met >= 3:
        return "medium"
    else:
        return "weak"


# ---------------------------------------------------------------------------
# ROUTES
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Landing page — simple home / welcome screen."""
    return render_template("index.html")


# ── REGISTRATION ──────────────────────────────────────────────────────────

@app.route("/register", methods=["GET", "POST"])
def register():
    """Handle user registration.
    
    GET:  Render the registration form.
    POST: Validate input, hash the password, and store the new user in DB.
    """
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm  = request.form.get("confirm_password", "")

        # --- Input validation ---

        if not username or not password or not confirm:
            flash("All fields are required.", "error")
            return render_template("register.html")

        if password != confirm:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        strength = check_password_strength(password)
        if strength == "weak":
            flash("Password is too weak. It must meet at least 3 of the 5 rules.", "error")
            return render_template("register.html")

        # --- Check for duplicate username ---
        conn = get_db_connection()
        existing = conn.execute(
            "SELECT id FROM users WHERE username = ?", (username,)
        ).fetchone()

        if existing:
            conn.close()
            flash("Username already taken. Please choose another.", "error")
            return render_template("register.html")

        # --- Generate salt, hash password, store in DB ---
        salt          = generate_salt()            # unique per user
        password_hash = hash_password(password, salt)  # pepper applied inside

        conn.execute(
            "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
            (username, password_hash, salt)
        )
        conn.commit()
        conn.close()

        flash("Registration successful! You can now log in.", "success")
        return redirect(url_for("login"))

    # GET request — just render the empty form
    return render_template("register.html")


@app.route("/check_username")
def check_username():
    """API route to check if a username is available in real-time."""
    username = request.args.get("username", "").strip()
    if not username:
        return jsonify({"available": False})
    
    conn = get_db_connection()
    existing = conn.execute(
        "SELECT id FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    
    return jsonify({"available": existing is None})


# ── LOGIN ─────────────────────────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    """Handle user login.
    
    GET:  Render the login form.
    POST: Retrieve user's salt from DB, recompute hash, compare.
    """
    if request.method == "POST":
        username       = request.form.get("username", "").strip()
        input_password = request.form.get("password", "")

        if not username or not input_password:
            flash("Please enter both username and password.", "error")
            return render_template("login.html")

        # Retrieve user record (username + stored hash + stored salt)
        conn = get_db_connection()
        user = conn.execute(
            "SELECT username, password_hash, salt FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        conn.close()

        if user is None:
            # Do NOT reveal whether the username exists (prevents user enumeration)
            flash("Invalid username or password.", "error")
            return render_template("login.html")

        # Recompute hash with stored salt and verify
        if verify_password(input_password, user["salt"], user["password_hash"]):
            # Store the username in the session to mark the user as logged in
            session["username"] = user["username"]
            flash("Login successful! Welcome back.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password.", "error")
            return render_template("login.html")

    return render_template("login.html")


# ── DASHBOARD ─────────────────────────────────────────────────────────────

@app.route("/dashboard")
def dashboard():
    """Protected dashboard — only accessible when logged in.
    
    Checks for an active session; redirects to login if none found.
    """
    if "username" not in session:
        flash("Please log in to access the dashboard.", "error")
        return redirect(url_for("login"))

    return render_template("dashboard.html", username=session["username"])


# ── LOGOUT ────────────────────────────────────────────────────────────────

@app.route("/logout")
def logout():
    """Clear the user session and redirect to the login page."""
    session.clear()  # removes all session data
    flash("You have been logged out successfully.", "success")
    return redirect(url_for("login"))


# ── DATABASE VIEWER ───────────────────────────────────────────────────────

@app.route("/db-viewer")
def db_viewer():
    """Database Viewer — for educational/demo purposes.

    Shows all rows stored in the users table so you can verify:
      - Only username, password_hash, and salt are stored
      - Passwords are NEVER stored in plain text
      - Every user has a unique salt

    NOTE: In a real production system this route would be removed or
    protected behind admin authentication. It is included here purely
    for the cybersecurity project demonstration.
    """
    conn = get_db_connection()
    users = conn.execute(
        "SELECT id, username, password_hash, salt FROM users ORDER BY id"
    ).fetchall()
    conn.close()

    # Convert sqlite3.Row objects to plain dicts for easy template access
    users_list = [
        {
            "id":            row["id"],
            "username":      row["username"],
            "password_hash": row["password_hash"],
            "salt":          row["salt"],
        }
        for row in users
    ]

    return render_template("db_viewer.html", users=users_list)


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Initialize the database (creates table if it doesn't exist)
    init_db()
    print("=" * 60)
    print("  Secure Auth System — Napuli, Cosgafa, Hechanova")
    print("  Running on http://localhost:5000")
    print("=" * 60)
    # debug=True provides helpful error pages during development.
    # Set debug=False for any production deployment.
    app.run(debug=True, host="0.0.0.0", port=5000)
