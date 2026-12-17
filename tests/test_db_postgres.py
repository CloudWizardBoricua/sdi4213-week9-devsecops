"""PostgreSQL smoke integration test; enabled by DATABASE_URL in CI."""
import os
import uuid

import pytest
from sqlalchemy import create_engine, text

from app.db import create_request, initialize_database, list_requests, update_status


@pytest.mark.skipif(not os.getenv("DATABASE_URL"), reason="DATABASE_URL is not configured")
def test_postgres_request_lifecycle():
    engine = create_engine(os.environ["DATABASE_URL"], future=True)
    initialize_database(engine)
    marker = f"ci-{uuid.uuid4()}"
    try:
        create_request(engine, marker, "Hardware", "High", "PostgreSQL integration check")
        row = next(item for item in list_requests(engine) if item["title"] == marker)
        assert row["status"] == "Open"
        assert update_status(engine, row["id"], "In Progress") is True
        row = next(item for item in list_requests(engine) if item["title"] == marker)
        assert row["status"] == "In Progress"
    finally:
        with engine.begin() as connection:
            connection.execute(text("DELETE FROM requests WHERE title = :title"), {"title": marker})
        engine.dispose()
