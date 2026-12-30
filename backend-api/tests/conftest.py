import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.db import get_db
from app.main import app

SCHEMA_PATH = Path(__file__).parent.parent / "data" / "schema.sql"


@pytest.fixture
def conn():
    connection = sqlite3.connect(":memory:", check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA_PATH.read_text())

    connection.execute(
        "INSERT INTO villagers (id, name) VALUES (1, 'Abigail'), (3, 'Sam')"
    )
    connection.execute(
        """
        INSERT INTO locations (id, name, unlock_milestone_id)
        VALUES (3, 'Blacksmith', NULL),
        (2, 'Beach', NULL),
        (4, 'Carpenter''s Shop', NULL),
        (5, 'Clinic', NULL),
        (7, 'Farmhouse', NULL),
        (8, 'Graveyard', NULL),
        (11, 'Pierre''s General Store', NULL),
        (12, 'Saloon', NULL),
        (13, 'Forest', NULL)
        """
    )
    connection.execute("INSERT INTO milestones (id, name) VALUES (1, 'marriage')")
    connection.execute(
        """
        INSERT INTO daily_schedules (id, villager_id, milestone_id, season,
        day, weekday, weather, game_file_key)
        VALUES (1, 1, NULL, 'winter', 15, NULL, NULL, 'winter_15'),
        (2, 1, NULL, NULL, NULL, NULL, 'rain', 'rain'),
        (3, 1, NULL, 'spring', 4, NULL, NULL, 'spring_4'),
        (4, 1, 1, NULL, NULL, 'mon', NULL, 'marriage_Mon'),
        (5, 1, NULL, 'spring', NULL, NULL, NULL, 'spring'),
        (9, 3, NULL, NULL, NULL, 'sun', NULL, 'Sun'),
        (11, 1, NULL, NULL, NULL, 'sun', NULL, 'Sun')
        """
    )
    connection.execute(
        """
        INSERT INTO schedule_blocks (id, schedule_id, location_id, start_time)
        VALUES (1, 1, 11, 900),
        (2, 1, 4, 1030),
        (3, 1, 2, 1430),
        (4, 1, 11, 2400),
        (5, 2, 11, 900),
        (6, 3, 11, 900),
        (7, 3, 5, 1230),
        (8, 3, 11, 1600),
        (9, 4, 11, 830),
        (10, 4, 8, 1300),
        (11, 4, 12, 1700),
        (12, 4, 7, 2030),
        (13, 5, 11, 900),
        (14, 5, 3, 1300),
        (15, 5, 11, 1630),
        (16, 11, 11, 900),
        (17, 11, 13, 1300),
        (18, 11, 11, 2000)
        """
    )

    yield connection
    connection.close()


@pytest.fixture
def client(conn):
    app.dependency_overrides[get_db] = lambda: conn
    yield TestClient(app)
    app.dependency_overrides.clear()
