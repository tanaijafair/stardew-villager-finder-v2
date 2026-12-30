import datetime

import pytest

from app.lookup import (
    get_schedule_block,
    get_weekday,
    pick_block,
    schedule_priority,
    to_clock_time,
    to_game_time,
    villager_from_id,
)
from data.seed import SCHEDULES


@pytest.mark.parametrize(
    "clock_time, expected",
    [
        pytest.param("00:00", 2400, id="midnight"),
        pytest.param("02:00", 2600, id="end of game day"),
        pytest.param("02:01", None, id="just after end of game day"),
        pytest.param("05:59", None, id="just before start of game day"),
        pytest.param("06:00", 600, id="start of game day"),
        pytest.param("12:00", 1200, id="normal time in middle of day"),
        pytest.param("12:30", 1230, id="checking times that are off the hour"),
        pytest.param("01:59", 2559, id="right before the end of the game day"),
    ],
)
def test_to_game_time(clock_time, expected):
    assert to_game_time(datetime.time.fromisoformat(clock_time)) == expected


@pytest.mark.parametrize(
    "game_time, expected",
    [
        pytest.param(2400, "00:00", id="midnight"),
        pytest.param(2600, "02:00", id="end of game day"),
        pytest.param(600, "06:00", id="start of game day"),
        pytest.param(900, "09:00", id="usually the earliest block in a schedule"),
        pytest.param(1200, "12:00", id="example schedule block start time"),
        pytest.param(2030, "20:30", id="other example schedule block start time"),
    ],
)
def test_to_clock_time(game_time, expected):
    assert to_clock_time(game_time) == expected


@pytest.mark.parametrize(
    "higher, lower",
    [
        pytest.param(
            {"weather": "green_rain", "day": None, "weekday": None, "season": None},
            {"weather": None, "day": 4, "weekday": None, "season": None},
            id="green rain beats day",
        ),
        pytest.param(
            {"weather": None, "day": 4, "weekday": None, "season": None},
            {"weather": "rain", "day": None, "weekday": None, "season": None},
            id="day beats regular rain",
        ),
        pytest.param(
            {"weather": "rain", "day": None, "weekday": None, "season": None},
            {"weather": None, "day": None, "weekday": "mon", "season": None},
            id="regular rain beats weekday",
        ),
        pytest.param(
            {"weather": None, "day": None, "weekday": "mon", "season": None},
            {"weather": None, "day": None, "weekday": None, "season": "spring"},
            id="weekday beats season",
        ),
        pytest.param(
            {"weather": "rain", "day": 4, "weekday": None, "season": "spring"},
            {"weather": None, "day": 4, "weekday": None, "season": "spring"},
            id="rainy date beats normal date",
        ),
        pytest.param(
            {"weather": None, "day": 15, "weekday": None, "season": "winter"},
            {"weather": None, "day": None, "weekday": None, "season": "winter"},
            id="exact date beats whole season",
        ),
        pytest.param(
            {"weather": None, "day": None, "weekday": "mon", "season": "spring"},
            {"weather": None, "day": None, "weekday": "mon", "season": None},
            id="weekday in a specific season beats general weekday",
        ),
        pytest.param(
            {"weather": "rain", "day": None, "weekday": None, "season": None},
            {"weather": None, "day": None, "weekday": "mon", "season": "winter"},
            id="rain beats weekday in a specific season",
        ),
    ],
)
def test_schedule_priority(higher, lower):
    assert schedule_priority(higher) > schedule_priority(lower)


@pytest.mark.parametrize(
    "schedule_id, game_time, location, start_time",
    [
        pytest.param(
            1, 900, "Pierre's General Store", 900, id="first block in schedule"
        ),
        pytest.param(
            1, 1029, "Pierre's General Store", 900, id="right before next block"
        ),
        pytest.param(1, 1030, "Carpenter's Shop", 1030, id="start of second block"),
        pytest.param(1, 1431, "Beach", 1430, id="right after start of third block"),
        pytest.param(
            1, 2559, "Pierre's General Store", 2400, id="right before end of game day"
        ),
    ],
)
def test_pick_block_returns_correct_block(
    conn, schedule_id, game_time, location, start_time
):
    block = pick_block(conn, schedule_id, game_time)

    assert block is not None
    assert block["location"] == location
    assert block["start_time"] == start_time


@pytest.mark.parametrize(
    "schedule_id, game_time",
    [
        pytest.param(1, 600, id="before the first block"),
        pytest.param(9, 1200, id="valid in-game time on a schedule with no blocks"),
    ],
)
def test_pick_block_returns_none(conn, schedule_id, game_time):
    assert pick_block(conn, schedule_id, game_time) is None


@pytest.mark.parametrize(
    "villager_id, name",
    [
        (1, "Abigail"),
        (3, "Sam"),
    ],
)
def test_villager_from_id_returns_correct_name(conn, villager_id, name):
    villager = villager_from_id(conn, villager_id)

    assert villager is not None
    assert villager["name"] == name


def test_villager_from_id_returns_none(conn):
    assert villager_from_id(conn, villager_id=99) is None


@pytest.mark.parametrize(
    "day, expected",
    [
        (1, "mon"),
        (4, "thu"),
        (6, "sat"),
        (7, "sun"),
        (8, "mon"),
        (28, "sun"),
    ],
)
def test_get_weekday_returns_correct_weekday(day, expected):
    assert get_weekday(day) == expected


@pytest.mark.parametrize(
    "villager_id, season, day, time, weather, location, start_time, schedule_label",
    [
        pytest.param(
            1,
            "spring",
            4,
            1300,
            "rain",
            "Clinic",
            1230,
            "spring_4",
            id="rain on annual checkup does not stop checkup",
        ),
        pytest.param(
            1, "spring", 4, 1300, None, "Clinic", 1230, "spring_4", id="annual checkup"
        ),
        pytest.param(
            1,
            "spring",
            6,
            1300,
            "rain",
            "Pierre's General Store",
            900,
            "rain",
            id="rainy day overrides normal spring schedule",
        ),
        pytest.param(
            1,
            "spring",
            6,
            1300,
            None,
            "Blacksmith",
            1300,
            "spring",
            id="normal spring schedule",
        ),
        pytest.param(
            1,
            "spring",
            7,
            1300,
            None,
            "Forest",
            1300,
            "Sun",
            id="sunday overrides normal spring schedule",
        ),
    ],
)
def test_get_schedule_block_returns_correct_block(
    conn, villager_id, season, day, time, weather, location, start_time, schedule_label
):
    block = get_schedule_block(conn, villager_id, season, day, time, weather)

    assert block is not None
    assert block["location"] == location
    assert block["start_time"] == start_time
    assert block["schedule_label"] == schedule_label


@pytest.mark.parametrize(
    "villager_id, season, day, time, weather",
    [
        pytest.param(1, "fall", 2, 900, None, id="no schedule applies"),
        pytest.param(3, "fall", 7, 900, None, id="schedule with no blocks"),
        pytest.param(1, "fall", 1, 2100, None, id="only a milestone schedule applies"),
    ],
)
def test_get_schedule_block_returns_none(conn, villager_id, season, day, time, weather):
    assert get_schedule_block(conn, villager_id, season, day, time, weather) is None


@pytest.mark.parametrize(
    "schedule", SCHEDULES, ids=[s["game_file_key"] for s in SCHEDULES]
)
def test_schedule_matches_label(schedule):
    key_parts = schedule["game_file_key"].lower().split("_")

    for column in ("season", "day", "weekday", "weather"):
        value = schedule[column]
        if value is not None:
            assert str(value) in key_parts
