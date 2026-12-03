

import sqlite3
from contextlib import contextmanager
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent.parent / "catalogo.db"


@contextmanager
def get_connection():
    """proporciona conexion SQLite y garantiza el cierre evitando interrupciones"""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database():
    """Crea la base de datos y la tabla si no existen"""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                categoria REAL NOT NULL
            )
            """
        )


def insert_item(nombre: str, descripcion: str, categoria: str):
    """Inserta producto y devuelve el registro"""

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO items (nombre, descripcion, categoria)
            VALUES (?, ?, ?)
            """,
            (nombre, descripcion, categoria)
        )
        return connection.execute(
            "SELECT * FROM items WHERE id = ?",
            (cursor.lastrowid,)
        ).fetchone()


def update_item(item_id: int, nombre: str, descripcion: str, categoria: str):
    """Actualiza producto y devuelve el registro"""

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE items
            SET nombre = ?, descripcion = ?, categoria = ?
            WHERE id = ?
            """,
            (nombre, descripcion, categoria, item_id)
        )

        if cursor.rowcount == 0:
            return None

        return connection.execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()

def select_all_items():
    """Devuelve todos los videojuegos almacenados."""

    with get_connection() as connection:
        return connection.execute(
            "SELECT * FROM items"
        ).fetchall()


def select_item_by_id(item_id: int):
    """Devuelve un videojuego por su ID."""

    with get_connection() as connection:
        return connection.execute(
            "SELECT * FROM items WHERE id = ?",
            (item_id,)
        ).fetchone()

def delete_item(item_id: int) -> bool:
    """Elimina producto y devuelve True si se eliminó, False si no existía"""

    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM items WHERE id = ?", (item_id,)
        )
        return cursor.rowcount > 0