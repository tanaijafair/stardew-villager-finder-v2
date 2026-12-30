WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def to_game_time(time):
    """
    Return the 24-hour HH:MM time converted into an integer from 600 to 2600
    or None if time is after 02:00 and before 06:00.
    """
    game_time = time.hour * 100 + time.minute
    if time.hour < 6:
        game_time += 2400
    if game_time > 2600:
        return None
    return game_time


def to_clock_time(start_time):
    """Return the integer start time converted back into 24-hour HH:MM time."""
    hours, minutes = divmod(start_time, 100)
    return f"{hours % 24:02d}:{minutes:02d}"


def schedule_priority(daily_schedule):
    """Rank which game conditions have the highest priority in schedules."""
    return (
        daily_schedule["weather"] == "green_rain",
        daily_schedule["day"] is not None,
        daily_schedule["weather"] == "rain",
        daily_schedule["weekday"] is not None,
        daily_schedule["season"] is not None,
    )


def pick_block(conn, schedule_id, time):
    """Return the block in the schedule that matches the time."""
    schedule_block = conn.execute(
        """
        SELECT l.name AS location, s.start_time
        FROM schedule_blocks AS s
        JOIN locations AS l
            ON l.id = s.location_id
        WHERE s.schedule_id = ?
        AND s.start_time <= ?
        ORDER BY s.start_time DESC
        LIMIT 1
        """,
        (schedule_id, time),
    ).fetchone()

    return schedule_block


def villager_from_id(conn, villager_id):
    """Return villager with this ID or None if they do not exist."""
    villager = conn.execute(
        "SELECT id, name FROM villagers WHERE id = ?", (villager_id,)
    ).fetchone()

    return villager


def get_weekday(day):
    """Return weekday based on the given day of the season."""
    return WEEKDAYS[(day - 1) % 7]


def get_schedule_block(conn, villager_id, season, day, time, weather):
    """Return the villager's schedule block using the season, day, time, and weather."""
    weekday = get_weekday(day)

    daily_schedules = conn.execute(
        """
        SELECT id, game_file_key, season, day, weekday, weather
        FROM daily_schedules
        WHERE villager_id = ?
        AND (season = ? OR season IS NULL)
        AND (day = ? OR day IS NULL)
        AND (weekday = ? OR weekday IS NULL)
        AND (weather = ? OR weather IS NULL)
        AND milestone_id IS NULL
        """,
        (villager_id, season, day, weekday, weather),
    ).fetchall()

    daily_schedule = max(daily_schedules, key=schedule_priority, default=None)

    if daily_schedule is None:
        return None

    block = pick_block(conn, daily_schedule["id"], time)
    if block is None:
        return None

    result = dict(block)
    result["schedule_label"] = daily_schedule["game_file_key"]

    return result
