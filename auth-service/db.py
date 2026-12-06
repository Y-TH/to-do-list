import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "auth.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                google_sub TEXT UNIQUE,
                email TEXT NOT NULL UNIQUE,
                name TEXT,
                role TEXT NOT NULL DEFAULT 'user'
            )
        """)


def get_user_by_id(user_id: int):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        return dict(row) if row else None


def get_user_by_email(email: str):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        return dict(row) if row else None


def get_user_by_google_sub(google_sub: str):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM users WHERE google_sub = ?", (google_sub,)
        ).fetchone()
        return dict(row) if row else None


def create_user(google_sub: str | None, email: str, name: str, role: str = "user"):
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO users (google_sub, email, name, role) VALUES (?, ?, ?, ?)",
            (google_sub, email, name, role),
        )
        user_id = cursor.lastrowid

    return get_user_by_id(user_id)


def get_or_create_dev_user(username: str):
    """Utilisé par /dev-login, pas de vrai mot de passe."""
    email = f"{username}@dev.local"
    user = get_user_by_email(email)

    if user:
        return user

    return create_user(google_sub=None, email=email, name=username)


def get_or_create_google_user(google_sub: str, email: str, name: str):
    user = get_user_by_google_sub(google_sub)
    if user:
        return user

    # même email mais première connexion via Google : on relie les deux
    existing_by_email = get_user_by_email(email)
    if existing_by_email:
        with get_connection() as connection:
            connection.execute(
                "UPDATE users SET google_sub = ? WHERE id = ?",
                (google_sub, existing_by_email["id"]),
            )
        return get_user_by_id(existing_by_email["id"])

    return create_user(google_sub=google_sub, email=email, name=name)
