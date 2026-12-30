import datetime
import sqlite3
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Path, Query
from pydantic import AfterValidator

from app.db import get_db
from app.lookup import (
    get_schedule_block,
    to_clock_time,
    to_game_time,
    villager_from_id,
)
from app.models import check_game_time

DESCRIPTION = """
This is a demo version that uses sample schedules, not real game data.
The scope of this project only includes marriage candidates.
"""

TAGS_METADATA = [
    {"name": "System", "description": "Service status checks."},
    {"name": "Villagers", "description": "Villager details."},
]

DB = Annotated[sqlite3.Connection, Depends(get_db)]

app = FastAPI(
    title="Stardew Valley Villager Finder API",
    version="0.2.0",
    summary="Find where an NPC should be based on your in-game conditions.",
    description=DESCRIPTION,
    openapi_tags=TAGS_METADATA,
)


@app.get("/health", tags=["System"], summary="Check app health")
def health_check():
    """Check if the app is running."""
    return {"status": "ok"}


@app.get("/villagers/{villager_id}", tags=["Villagers"], summary="Get a villager by ID")
def get_villager(conn: DB, villager_id: Annotated[int, Path(ge=1, le=2**63 - 1)]):
    """
    Get a villager from the database using their ID.

    Returns:
        The villager's ID and name, 404 if no villager with that ID is found,
        or 422 if any input is invalid.
    """
    row = villager_from_id(conn, villager_id)

    if row is None:
        raise HTTPException(status_code=404, detail="Villager not found.")
    return dict(row)


@app.get(
    "/villagers/{villager_id}/location",
    tags=["Villagers"],
    summary="Get a villager's location from given game conditions",
)
def get_location(
    conn: DB,
    villager_id: Annotated[int, Path(ge=1, le=2**63 - 1)],
    season: Literal["spring", "summer", "fall", "winter"],
    day: Annotated[int, Query(ge=1, le=28)],
    time: Annotated[
        datetime.time,
        Query(
            description="24-hour HH:MM. Times from 00:00 to 02:00 and 06:00 to 23:59 are valid."
        ),
        AfterValidator(check_game_time),
    ],
    weather: Literal["rain", "green_rain"] | None = None,
):
    """
    Get a villager's location based on the season, day, time, and optionally, the weather.

    Returns:
        A villager's location, 404 if no qualifying villager or schedule was found,
        or 422 if any input is invalid.
    """
    game_time = to_game_time(time)

    villager = villager_from_id(conn, villager_id)
    if villager is None:
        raise HTTPException(status_code=404, detail="Villager not found.")
    block = get_schedule_block(conn, villager_id, season, day, game_time, weather)

    if block is None:
        raise HTTPException(
            status_code=404,
            detail="No valid schedule block found for that villager at that time.",
        )

    start_time = block["start_time"]
    start_time_converted = to_clock_time(start_time)

    return {
        "location": block["location"],
        "start_time": start_time_converted,
        "schedule_label": block["schedule_label"],
    }
