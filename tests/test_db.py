import pytest
from sqlalchemy import create_engine

from app.db import (
    MAX_DESCRIPTION_LENGTH, MAX_TITLE_LENGTH, create_request, initialize_database,
    list_requests, update_status,
)


@pytest.fixture
def engine():
    result = create_engine("sqlite+pysqlite:///:memory:", future=True)
    initialize_database(result)
    yield result
    result.dispose()


def test_create_and_list_request(engine):
    create_request(engine, "Projector not working", "Hardware", "High", "Room 204 projector has no image")
    rows = list_requests(engine)
    assert len(rows) == 1
    assert rows[0]["title"] == "Projector not working"
    assert rows[0]["status"] == "Open"


@pytest.mark.parametrize("status", ["Open", "In Progress", "Closed"])
def test_update_status_accepts_each_supported_value(engine, status):
    create_request(engine, "Install software", "Software", "Medium", "Install approved package")
    row = list_requests(engine)[0]
    assert update_status(engine, row["id"], status) is True
    assert list_requests(engine)[0]["status"] == status


def test_update_status_returns_false_for_missing_request(engine):
    assert update_status(engine, 999, "Closed") is False


@pytest.mark.parametrize("title,category,priority,description,message", [
    ("   ", "Hardware", "Low", "Description", "Title is required"),
    ("x" * (MAX_TITLE_LENGTH + 1), "Hardware", "Low", "Description", "Title must be"),
    ("Title", "Other value", "Low", "Description", "category"),
    ("Title", "Hardware", "Urgent", "Description", "priority"),
    ("Title", "Hardware", "Low", "  ", "Description is required"),
    ("Title", "Hardware", "Low", "x" * (MAX_DESCRIPTION_LENGTH + 1), "Description must be"),
])
def test_create_request_rejects_invalid_values(engine, title, category, priority, description, message):
    with pytest.raises(ValueError, match=message):
        create_request(engine, title, category, priority, description)
    assert list_requests(engine) == []


def test_update_status_rejects_unsupported_value(engine):
    with pytest.raises(ValueError, match="status"):
        update_status(engine, 1, "Escalated")
