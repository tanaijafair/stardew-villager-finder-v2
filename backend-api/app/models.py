from app.lookup import to_game_time


def check_game_time(time):
    """Raise ValueError if the time is outside the game day; otherwise return it unchanged."""
    if to_game_time(time) is None:
        raise ValueError("Time is outside the game day (06:00 to 02:00).")
    return time
