CREATE TABLE villagers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE milestones (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE locations (
    id INTEGER PRIMARY KEY,
    unlock_milestone_id INTEGER REFERENCES milestones(id),
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE daily_schedules (
    id INTEGER PRIMARY KEY,
    game_file_key TEXT NOT NULL,
    villager_id INTEGER NOT NULL REFERENCES villagers(id),
    season TEXT CHECK (season IN ('spring', 'summer', 'winter', 'fall')),
    day INTEGER CHECK (day BETWEEN 1 AND 28),
    weekday TEXT CHECK (weekday IN ('sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat')),
    weather TEXT CHECK (weather IN ('rain', 'green_rain')),
    milestone_id INTEGER REFERENCES milestones(id),
    CHECK (day IS NULL OR weekday IS NULL)
);

CREATE UNIQUE INDEX idx_daily_schedules_unique_key
    ON daily_schedules (villager_id, game_file_key, IFNULL(milestone_id, 0));

CREATE TABLE schedule_blocks (
    id INTEGER PRIMARY KEY,
    schedule_id INTEGER NOT NULL REFERENCES daily_schedules(id),
    location_id INTEGER NOT NULL REFERENCES locations(id),
    start_time INTEGER NOT NULL CHECK ((start_time BETWEEN 600 AND 2600)
        AND (start_time % 100 < 60)),
    UNIQUE (schedule_id, start_time)
);

CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    api_key TEXT NOT NULL UNIQUE,
    is_admin BOOLEAN NOT NULL CHECK (is_admin IN (0, 1)) DEFAULT 0
);

CREATE TABLE saves (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    spouse_id INTEGER REFERENCES villagers(id)
);

CREATE TABLE save_milestones (
    id INTEGER PRIMARY KEY,
    save_id INTEGER NOT NULL REFERENCES saves(id),
    milestone_id INTEGER NOT NULL REFERENCES milestones(id),
    UNIQUE (save_id, milestone_id)
);
