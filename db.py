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
                completed BOOLEAN NOT NULL DEFAULT 0
            )
        """)


def get_all_todos():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM todos ORDER BY id"
        ).fetchall()

        return [dict(row) for row in rows]


def get_todo(todo_id: int):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM todos WHERE id = ?",
            (todo_id,)
        ).fetchone()

        return dict(row) if row else None


def create_todo(title: str):
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO todos (title) VALUES (?)",
            (title,)
        )

        todo_id = cursor.lastrowid

    return get_todo(todo_id)


def update_todo(todo_id: int, title=None, completed=None):
    current = get_todo(todo_id)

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

    return get_todo(todo_id)


def delete_todo(todo_id: int):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM todos WHERE id = ?",
            (todo_id,)
        )

        return cursor.rowcount > 0