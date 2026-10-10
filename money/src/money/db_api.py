"""API to communicate with the database"""

import sqlite3
from money.db_connector import Category, Operation


def get_category(conn: sqlite3.Connection, name: str) -> Category | None:
    """Checks if a category exists then returns it or None otherwise."""
    cursor = conn.cursor()
    st = "SELECT locked FROM Category WHERE name = ?;"
    cursor.execute(st, [name,])
    row = cursor.fetchone()

    if not row:
        return None
    return Category(name, row["locked"])


def add_category(conn: sqlite3.Connection, name: str):
    """Adds a category in the database."""
    if not get_category(conn, name):
        cursor = conn.cursor()
        st = "INSERT INTO Category (name) VALUES (?);"
        cursor.execute(st, [name,])


def edit_category(
    conn: sqlite3.Connection, name: str, change_lock: bool = False) -> bool:
    """Changes a category. Returns True if changes where made, False otherwise."""

    category = get_category(conn, name)

    if not category:
        raise ValueError(f"Cette catégorie n'existe pas : {name}")

    cursor = conn.cursor()
    changes_made = False

    if change_lock:
        if category.locked == 0:
            new_lock = 1
        else:
            new_lock = 0

        st = "UPDATE Category SET locked = ? WHERE name = ?;"
        cursor.execute(st, [new_lock, name,])
        changes_made = True

    return changes_made


def delete_category(conn: sqlite3.Connection, name: str):
    """Removes a category."""

    if not get_category(conn, name):
        raise ValueError("la catégorie n'existe pas")

    cursor = conn.cursor()
    st = "DELETE FROM Category WHERE name = ?;"
    cursor.execute(st, [name,])


def add_operation(conn: sqlite3.Connection, op: Operation):
    """Adds an operation"""

    category = get_category(conn, op.category)

    if not category:
        raise ValueError("la catégorie n'existe pas")

    if category.locked == 1:
        raise ValueError("la catégorie est verrouillée")

    cursor = conn.cursor()
    st = "INSERT INTO Operation (amount, year, month, category, comment) VALUES (?, ?, ?, ?, ?);"

    cursor.execute(st, [op.amount, op.year, op.month, op.category, op.comment])


# ajouter une fonction pour récupérer toutes les opérations d'une période
# voir pour les méthodes pour les tableaux
# penser aux tests unitaires
