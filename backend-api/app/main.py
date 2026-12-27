from fastapi import FastAPI, HTTPException

from app.db import get_connection

DESCRIPTION = """
This is a demo version that uses sample schedules, not real game data. The scope of this project only includes Bachelor(ette)s.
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
    """
    Check if the app is running.
    """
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
        row = conn.execute(
            "SELECT id, name FROM villagers WHERE id = ?", (villager_id,)
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Villager not found")
    return dict(row)
