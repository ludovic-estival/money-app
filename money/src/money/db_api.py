"""API to communicate with the database"""

import sqlite3
from collections import defaultdict
from money.db_connector import Category, Operation


def get_category(conn: sqlite3.Connection, name: str) -> Category | None:
    """Checks if a category exists then returns it or None otherwise."""
    cursor = conn.cursor()
    st = "SELECT locked FROM Category WHERE name = ?;"
    cursor.execute(
        st,
        [
            name,
        ],
    )
    row = cursor.fetchone()

    if not row:
        return None
    return Category(name, row["locked"])


def add_category(conn: sqlite3.Connection, name: str):
    """Adds a category in the database."""
    if not get_category(conn, name):
        cursor = conn.cursor()
        st = "INSERT INTO Category (name) VALUES (?);"
        cursor.execute(
            st,
            [
                name,
            ],
        )


def edit_category(
    conn: sqlite3.Connection, name: str, change_lock: bool = False
) -> bool:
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
        cursor.execute(
            st,
            [
                new_lock,
                name,
            ],
        )
        changes_made = True

    return changes_made


def delete_category(conn: sqlite3.Connection, name: str):
    """Removes a category."""

    if not get_category(conn, name):
        raise ValueError("la catégorie n'existe pas")

    cursor = conn.cursor()
    st = "DELETE FROM Category WHERE name = ?;"
    cursor.execute(
        st,
        [
            name,
        ],
    )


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


def get_total_by_category_by_month(
    conn: sqlite3, year: int, condition: str
) -> dict[str, dict[int, float]]:
    """Returns total from each categories for each month of a given year."""

    cursor = conn.cursor()
    st = """
    SELECT SUM(amount) AS total, month, category 
    FROM Operation
    WHERE year = ?
    AND amount {condition}
    GROUP BY month, category 
    ORDER BY month;
    """
    cursor.execute(
        st.format(condition=condition),
        [
            year,
        ],
    )
    rows = cursor.fetchall()

    data = defaultdict(dict)

    for total, month, category in rows:
        data[category][int(month)] = total

    return data


def get_categories(conn: sqlite3.Connection) -> list[tuple[Category, int]]:
    """Returns all categories and their number of operations."""

    cursor = conn.cursor()
    st = """
    SELECT C.name, COUNT(O.id), C.locked FROM category C
    LEFT JOIN Operation O
    ON C.name = O.category
    GROUP BY C.name, C.locked
    ORDER BY C.name ASC;
    """

    cursor.execute(st)
    rows = cursor.fetchall()
    operations = []

    for name, total, locked in rows:
        c = Category(name, locked)
        operations.append((c, total))

    return operations


def get_operations_from_category(conn: sqlite3.Connection, cat: str) -> list[Operation]:
    """Returns all operations from a given category"""

    if not get_category(conn, cat):
        raise ValueError("la catégorie n'existe pas")

    cursor = conn.cursor()
    st = "SELECT amount, comment, year, month FROM Operation WHERE category = ?;"
    cursor.execute(
        st,
        [
            cat,
        ],
    )
    rows = cursor.fetchall()
    operations = []

    for amount, comment, year, month in rows:
        op = Operation(amount, cat, month, year, comment)
        operations.append(op)

    return operations


def get_operations_from_date(
    conn: sqlite3.Connection, month: int, year: int
) -> list[Operation]:
    """Returns all operations from a given date."""

    cursor = conn.cursor()
    st = """
    SELECT amount, category, comment, id 
    FROM Operation 
    WHERE month = ? AND year = ?
    ORDER BY amount DESC;
    """
    cursor.execute(
        st,
        [
            month,
            year,
        ],
    )
    rows = cursor.fetchall()
    operations = []

    for amount, category, comment, op_id in rows:
        o = Operation(amount, category, month, year, comment, op_id)
        operations.append(o)

    return operations


def get_operation_from_id(conn: sqlite3.Connection, op_id: int) -> Operation | None:
    """Gets an operation from its id"""

    cursor = conn.cursor()
    st = """
    SELECT amount, category, month, year
    FROM Operation 
    WHERE id = ?;
    """
    cursor.execute(
        st,
        [
            op_id,
        ],
    )
    row = cursor.fetchone()

    if not row:
        return None

    return Operation(row["amount"], row["category"], row["month"], row["year"])


def delete_operation(conn: sqlite3.Connection, op_id: int):
    """Removes an operation."""

    if not get_operation_from_id(conn, op_id):
        raise ValueError("l'opération n'existe pas")

    cursor = conn.cursor()
    st = "DELETE FROM Operation WHERE id = ?;"
    cursor.execute(
        st,
        [
            op_id,
        ],
    )


def get_yearly_average_expenses(
    conn: sqlite3.Connection, year: int
) -> list[tuple[str, float]]:
    """Returns average expenses by categories for a given year."""
    cursor = conn.cursor()
    st = """
    SELECT category, SUM(amount) / 12.0 AS total
    FROM Operation 
    WHERE year = ?
    AND amount < 0
    GROUP BY category
    ORDER BY total ASC;
    """
    cursor.execute(
        st,
        [
            year,
        ],
    )
    rows = cursor.fetchall()

    if not rows:
        return None

    return [(c, a) for c, a in rows]
