"""sqlite database connector"""

import sqlite3
from typing import Literal
from contextlib import contextmanager
from dataclasses import dataclass

SCHEMA = """
CREATE TABLE IF NOT EXISTS Category (
    name TEXT PRIMARY KEY,
    locked INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS Operation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL NOT NULL,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    category TEXT NOT NULL,
    comment TEXT,
    FOREIGN KEY (category) REFERENCES Category (name)
    ON DELETE CASCADE,
    CHECK (month >= 1 AND month <= 12),
    CHECK (year >= 0)
);
"""

def init_db(conn: sqlite3.Connection) -> None:
    """Inits the database of a connection."""
    conn.executescript(SCHEMA)


@dataclass
class Category:
    """Represents a category"""

    name: str
    locked: Literal[0, 1] = 0


@dataclass
class Operation:
    """Represents an operation"""

    amount: float
    category: str
    month: int
    year: int
    comment: str = ""
    id_ope: int = None # no id if not in the database


@contextmanager
def get_connection(db_path: str):
    """
    Initializes the database and yields a connection to it.
    Calls commit after the connection is used or uses rollback on error raised.
    Ensures correct disconnection.
    """
    conn = sqlite3.connect(db_path, uri=True) # uri is for unit tests
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        init_db(conn)
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
