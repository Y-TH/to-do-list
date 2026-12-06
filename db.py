import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "todos.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                completed BOOLEAN NOT NULL DEFAULT 0,
                user_id TEXT NOT NULL DEFAULT ''
            )
        """)

        # migration : l'ancienne base n'a pas cette colonne, on l'ajoute
        # au lieu de devoir supprimer todos.db à la main
        existing_columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(todos)").fetchall()
        }

        if "user_id" not in existing_columns:
            connection.execute(
                "ALTER TABLE todos ADD COLUMN user_id TEXT NOT NULL DEFAULT ''"
            )


def get_all_todos(user_id: str, include_all: bool = False):
    with get_connection() as connection:
        if include_all:
            rows = connection.execute(
                "SELECT * FROM todos ORDER BY id"
            ).fetchall()
        else:
            rows = connection.execute(
                "SELECT * FROM todos WHERE user_id = ? ORDER BY id",
                (user_id,)
            ).fetchall()

        return [dict(row) for row in rows]


def get_todo(todo_id: int, user_id: str, is_admin: bool = False):
    with get_connection() as connection:
        if is_admin:
            row = connection.execute(
                "SELECT * FROM todos WHERE id = ?",
                (todo_id,)
            ).fetchone()
        else:
            row = connection.execute(
                "SELECT * FROM todos WHERE id = ? AND user_id = ?",
                (todo_id, user_id)
            ).fetchone()

        return dict(row) if row else None


def create_todo(title: str, user_id: str):
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO todos (title, user_id) VALUES (?, ?)",
            (title, user_id)
        )

        todo_id = cursor.lastrowid

    return get_todo(todo_id, user_id)


def update_todo(
    todo_id: int,
    user_id: str,
    is_admin: bool = False,
    title=None,
    completed=None
):
    current = get_todo(todo_id, user_id, is_admin=is_admin)

    if current is None:
        return None

    new_title = title if title is not None else current["title"]
    new_completed = (
        completed if completed is not None
        else current["completed"]
    )

    with get_connection() as connection:
        connection.execute(
            """
            UPDATE todos
            SET title = ?, completed = ?
            WHERE id = ?
            """,
            (new_title, int(new_completed), todo_id)
        )

    return get_todo(todo_id, user_id, is_admin=is_admin)


def delete_todo(todo_id: int, user_id: str, is_admin: bool = False):
    with get_connection() as connection:
        if is_admin:
            cursor = connection.execute(
                "DELETE FROM todos WHERE id = ?",
                (todo_id,)
            )
        else:
            cursor = connection.execute(
                "DELETE FROM todos WHERE id = ? AND user_id = ?",
                (todo_id, user_id)
            )

        return cursor.rowcount > 0
