"""Tests of DB API"""

import pytest
from conftest import conn
import money.db_api as db

def test_category_creation(conn):
    """Tests category creation and retrieval"""
    db.add_category(conn, "1")
    db.add_category(conn, "1") # Should not crash
    assert db.get_category(conn, "1") is not None
    assert db.get_category(conn, "2") is None

def test_category_modification(conn):
    """Tests category modification"""

    # Category doesn't exist
    with pytest.raises(ValueError):
        db.edit_category(conn, "1")

    # No modifications
    db.add_category(conn, "1")
    assert db.edit_category(conn, "1") is False

    assert db.edit_category(conn, "1", True) is True
    c = db.get_category(conn, "1")

    assert c is not None
    assert c.locked == 1

def test_category_deletion(conn):
    """Test removal of a category"""
    with pytest.raises(ValueError):
        db.delete_category(conn, "1")

    db.add_category(conn, "1")
    db.delete_category(conn, "1")
    assert db.get_category(conn, "1") is None
