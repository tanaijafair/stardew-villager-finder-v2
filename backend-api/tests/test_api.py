import pytest


@pytest.mark.parametrize(
    "villager_id, expected",
    [
        pytest.param(1, {"id": 1, "name": "Abigail"}, id="villager 1 found"),
        pytest.param(3, {"id": 3, "name": "Sam"}, id="villager 3 found"),
    ],
)
def test_get_villager_returns_200(client, villager_id, expected):
    response = client.get(f"/villagers/{villager_id}")

    assert response.status_code == 200
    assert response.json() == expected


def test_get_villager_returns_404(client):
    response = client.get("/villagers/99")

    assert response.status_code == 404
    assert response.json()["detail"] == "Villager not found."


def test_get_villager_returns_422_oversized_id(client):
    response = client.get(f"/villagers/{2**63}")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["path", "villager_id"]


@pytest.mark.parametrize(
    "params, expected",
    [
        pytest.param(
            {"season": "spring", "day": 4, "time": "13:00", "weather": "rain"},
            {"location": "Clinic", "start_time": "12:30", "schedule_label": "spring_4"},
            id="abigail's spring 4 checkup happens with rain",
        ),
        pytest.param(
            {"season": "spring", "day": 4, "time": "13:00"},
            {"location": "Clinic", "start_time": "12:30", "schedule_label": "spring_4"},
            id="abigail's spring 4 checkup happens",
        ),
        pytest.param(
            {"season": "winter", "day": 14, "time": "02:00"},
            {
                "location": "Pierre's General Store",
                "start_time": "20:00",
                "schedule_label": "Sun",
            },
            id="valid schedule returned for last valid time in game day",
        ),
        pytest.param(
            {"season": "winter", "day": 15, "time": "02:00"},
            {
                "location": "Pierre's General Store",
                "start_time": "00:00",
                "schedule_label": "winter_15",
            },
            id="midnight start time returned as 00:00",
        ),
    ],
)
def test_get_location_returns_200(client, params, expected):
    response = client.get("/villagers/1/location", params=params)

    assert response.status_code == 200
    assert response.json() == expected


def test_get_location_returns_404_invalid_villager(client):
    params = {
        "season": "spring",
        "day": 4,
        "time": "13:00",
        "weather": "rain",
    }
    response = client.get("/villagers/99/location", params=params)

    assert response.status_code == 404
    assert response.json()["detail"] == "Villager not found."


@pytest.mark.parametrize(
    "villager_id, params",
    [
        pytest.param(
            1,
            {"season": "spring", "day": 4, "time": "06:00"},
            id="this schedule's earliest block is 09:00",
        ),
        pytest.param(
            3,
            {"season": "winter", "day": 14, "time": "09:00"},
            id="no schedule blocks for sam's sunday",
        ),
        pytest.param(
            3,
            {"season": "fall", "day": 3, "time": "01:00"},
            id="no schedule exists for these conditions",
        ),
    ],
)
def test_get_location_returns_404_missing_block(client, villager_id, params):
    response = client.get(f"/villagers/{villager_id}/location", params=params)

    assert response.status_code == 404
    assert (
        response.json()["detail"]
        == "No valid schedule block found for that villager at that time."
    )


@pytest.mark.parametrize(
    "params, rejected",
    [
        pytest.param(
            {"season": "autumn", "day": 15, "time": "18:00"},
            "season",
            id="autumn should be fall",
        ),
        pytest.param(
            {"season": "winter", "day": 0, "time": "18:00"},
            "day",
            id="0 is not a valid day of the season",
        ),
        pytest.param(
            {"season": "winter", "day": 29, "time": "18:00"},
            "day",
            id="seasons only go up to 28 days",
        ),
        pytest.param(
            {"season": "winter", "day": 15, "time": "05:59"},
            "time",
            id="game day starts at 06:00",
        ),
        pytest.param(
            {"season": "winter", "day": 15, "time": "02:01"},
            "time",
            id="game day ends at 02:00",
        ),
        pytest.param(
            {"season": "winter", "day": 15, "time": "18:00", "weather": "storm"},
            "weather",
            id="storm is an invalid weather entry",
        ),
    ],
)
def test_get_location_returns_422_invalid_entry(client, params, rejected):
    response = client.get("/villagers/1/location", params=params)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", rejected]


def test_get_location_returns_422_oversized_id(client):
    params = {"season": "spring", "day": 4, "time": "13:00"}
    response = client.get(f"/villagers/{2**63}/location", params=params)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["path", "villager_id"]
