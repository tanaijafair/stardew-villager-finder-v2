from fastapi import FastAPI

DESCRIPTION = """
This is a demo version that uses sample schedules, not real game data. The scope of this project only includes Bachelor(ette)s.
"""

TAGS_METADATA = [
    {"name": "System", "description": "Service status checks."},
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
