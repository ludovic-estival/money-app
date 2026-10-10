"""Configuration for unit tests"""

import uuid
import pytest
from money.db_connector import get_connection

@pytest.fixture
def conn():
    """Ready-to-use connection for an in-memory unique database."""
    uri = f"file:test_{uuid.uuid4().hex}?mode=memory&cache=shared"

    with get_connection(uri) as c:
        yield c
