import sqlite3
from pathlib import Path

DATA_DIR = Path(__file__).parent
DB_PATH = DATA_DIR / "villager.db"
TMP_PATH = DATA_DIR / "villager.tmp.db"
SCHEMA_PATH = DATA_DIR / "schema.sql"

VILLAGERS = ["Abigail", "Emily", "Sam", "Sebastian"]

MILESTONES = ["marriage", "jojamart_replacement", "bus_repair"]

LOCATIONS = [
    ("2 Willow Lane", None),
    ("Beach", None),
    ("Blacksmith", None),
    ("Carpenter's Shop", None),
    ("Clinic", None),
    ("Desert", "bus_repair"),
    ("Farmhouse", None),
    ("Graveyard", None),
    ("Mountain", None),
    ("Museum", None),
    ("Pierre's General Store", None),
    ("Saloon", None),
]

SCHEDULES = [
    {
        "villager": "Abigail",
        "game_file_key": "winter_15",
        "season": "winter",
        "day": 15,
        "weekday": None,
        "weather": None,
        "milestone": None,
        "blocks": [
            (900, "Pierre's General Store"),
            (1030, "Carpenter's Shop"),
            (1430, "Beach"),
            (2400, "Pierre's General Store"),
        ],
    },
    {
        "villager": "Abigail",
        "game_file_key": "rain",
        "season": None,
        "day": None,
        "weekday": None,
        "weather": "rain",
        "milestone": None,
        "blocks": [
            (900, "Pierre's General Store"),
        ],
    },
    {
        "villager": "Abigail",
        "game_file_key": "spring_4",
        "season": "spring",
        "day": 4,
        "weekday": None,
        "weather": None,
        "milestone": None,
        "blocks": [
            (900, "Pierre's General Store"),
            (1230, "Clinic"),
            (1600, "Pierre's General Store"),
        ],
    },
    {
        "villager": "Abigail",
        "game_file_key": "marriage_Mon",
        "season": None,
        "day": None,
        "weekday": "mon",
        "weather": None,
        "milestone": "marriage",
        "blocks": [
            (830, "Pierre's General Store"),
            (1300, "Graveyard"),
            (1700, "Saloon"),
            (2030, "Farmhouse"),
        ],
    },
    {
        "villager": "Abigail",
        "game_file_key": "spring",
        "season": "spring",
        "day": None,
        "weekday": None,
        "weather": None,
        "milestone": None,
        "blocks": [
            (900, "Pierre's General Store"),
            (1300, "Blacksmith"),
            (1630, "Pierre's General Store"),
        ],
    },
    {
        "villager": "Emily",
        "game_file_key": "fall_15",
        "season": "fall",
        "day": 15,
        "weekday": None,
        "weather": None,
        "milestone": "bus_repair",
        "blocks": [
            (900, "2 Willow Lane"),
            (1200, "Desert"),
            (2400, "2 Willow Lane"),
        ],
    },
    {
        "villager": "Emily",
        "game_file_key": "fall_15",
        "season": "fall",
        "day": 15,
        "weekday": None,
        "weather": None,
        "milestone": None,
        "blocks": [
            (900, "2 Willow Lane"),
            (1530, "Saloon"),
            (2430, "2 Willow Lane"),
        ],
    },
    {
        "villager": "Sam",
        "game_file_key": "JojaMart_Replacement",
        "season": None,
        "day": None,
        "weekday": None,
        "weather": None,
        "milestone": "jojamart_replacement",
        "blocks": [
            (900, "Museum"),
        ],
    },
    {
        "villager": "Sam",
        "game_file_key": "Sun",
        "season": None,
        "day": None,
        "weekday": "sun",
        "weather": None,
        "milestone": None,
        "blocks": [],  # sample missing data
    },
    {
        "villager": "Sebastian",
        "game_file_key": "fall",
        "season": "fall",
        "day": None,
        "weekday": None,
        "weather": None,
        "milestone": None,
        "blocks": [
            (1030, "Carpenter's Shop"),
            (1200, "Mountain"),
            (1600, "Carpenter's Shop"),
        ],
    },
]


def get_villager_id(conn, name):
    row = conn.execute("SELECT id FROM villagers WHERE name = ?", (name,)).fetchone()
    if row is None:
        raise ValueError(
            f"No villager found named {name!r}. Check the spelling in VILLAGERS."
        )
    return row[0]


def get_milestone_id(conn, name):
    if name is None:
        return None
    row = conn.execute("SELECT id FROM milestones WHERE name = ?", (name,)).fetchone()
    if row is None:
        raise ValueError(
            f"No milestone found named {name!r}. Check the spelling in MILESTONES."
        )
    return row[0]


def get_location_id(conn, name):
    row = conn.execute("SELECT id FROM locations WHERE name = ?", (name,)).fetchone()
    if row is None:
        raise ValueError(
            f"No location found named {name!r}. Check the spelling in LOCATIONS."
        )
    return row[0]


def seed():
    TMP_PATH.unlink(missing_ok=True)
    conn = sqlite3.connect(TMP_PATH)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA_PATH.read_text())

        for villager in VILLAGERS:
            conn.execute("INSERT INTO villagers (name) VALUES (?)", (villager,))

        for milestone in MILESTONES:
            conn.execute("INSERT INTO milestones (name) VALUES (?)", (milestone,))

        for location, milestone in LOCATIONS:
            conn.execute(
                "INSERT INTO locations (name, unlock_milestone_id) VALUES (?, ?)",
                (
                    location,
                    get_milestone_id(conn, milestone),
                ),
            )

        for schedule in SCHEDULES:
            cursor = conn.execute(
                """
                INSERT INTO daily_schedules (villager_id, game_file_key, season,
                day, weekday, weather, milestone_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    get_villager_id(conn, schedule["villager"]),
                    schedule["game_file_key"],
                    schedule["season"],
                    schedule["day"],
                    schedule["weekday"],
                    schedule["weather"],
                    get_milestone_id(conn, schedule["milestone"]),
                ),
            )
            schedule_id = cursor.lastrowid
            for start_time, location in schedule["blocks"]:
                conn.execute(
                    """
                    INSERT INTO schedule_blocks (schedule_id, location_id, start_time)
                    VALUES (?, ?, ?)
                    """,
                    (schedule_id, get_location_id(conn, location), start_time),
                )
        conn.commit()
    except Exception:
        conn.close()
        TMP_PATH.unlink(missing_ok=True)
        raise
    conn.close()
    TMP_PATH.replace(DB_PATH)

    print(
        f"Created {DB_PATH.name}: {len(VILLAGERS)} villagers, {len(SCHEDULES)} schedules"
    )


if __name__ == "__main__":
    seed()
