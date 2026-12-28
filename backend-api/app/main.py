import datetime
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query
from pydantic import AfterValidator

from app.db import get_connection
from app.lookup import (
    get_schedule_block,
    to_clock_time,
    to_game_time,
    villager_from_id,
)
from app.models import check_game_time

DESCRIPTION = """
This is a demo version that uses sample schedules, not real game data.
The scope of this project only includes Bachelor(ette)s.
"""

TAGS_METADATA = [
    {"name": "System", "description": "Service status checks."},
    {"name": "Villagers", "description": "Villager details."},
]

app = FastAPI(
    title="Stardew Valley Villager Finder API",
    version="0.1.0",
    summary="Find where an NPC should be based on your in-game conditions.",
    description=DESCRIPTION,
    openapi_tags=TAGS_METADATA,
)


@app.get("/health", tags=["System"], summary="Check app health")
def health_check():
    """Check if the app is running."""
    return {"status": "ok"}


@app.get("/villagers/{villager_id}", tags=["Villagers"], summary="Get a villager by ID")
def get_villager(villager_id: int):
    """
    Get a villager from the database using their ID.

    Returns:
        The villager's ID and name, or 404 if no villager with that ID is found.
    """
    conn = get_connection()
    try:
        row = villager_from_id(conn, villager_id)
    finally:
        conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Villager not found.")
    return dict(row)


@app.get(
    "/villagers/{villager_id}/location",
    tags=["Villagers"],
    summary="Get a villager's location from given game conditions",
)
def get_location(
    villager_id: int,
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
        A villager's location, 422 if a time is outside of the game day,
        or 404 if there is no qualifying villager or schedule entry for that villager.
    """
    game_time = to_game_time(time)

    conn = get_connection()
    try:
        villager = villager_from_id(conn, villager_id)
        if villager is None:
            raise HTTPException(status_code=404, detail="Villager not found.")
        block = get_schedule_block(conn, villager_id, season, day, game_time, weather)
    finally:
        conn.close()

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
