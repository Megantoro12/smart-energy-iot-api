def test_create_tariff_success(client):
    res = client.post("/api/v1/tariffs", json={"category_code": "R1-1300VA", "rate_per_kwh": 1444.7})
    assert res.status_code == 201
    assert res.get_json()["data"]["category_code"] == "R1-1300VA"


def test_create_tariff_duplicate_code(client):
    client.post("/api/v1/tariffs", json={"category_code": "R1-1300VA", "rate_per_kwh": 1444.7})
    res = client.post("/api/v1/tariffs", json={"category_code": "R1-1300VA", "rate_per_kwh": 1500.0})
    assert res.status_code == 409


def test_create_room_success(client):
    t = client.post("/api/v1/tariffs", json={"category_code": "R1-1300VA", "rate_per_kwh": 1444.7}).get_json()["data"]
    res = client.post(
        "/api/v1/rooms", json={"tariff_id": t["id"], "room_code": "RM-01", "name": "Kamar 01", "max_power_watt": 1300}
    )
    assert res.status_code == 201
    assert res.get_json()["data"]["room_code"] == "RM-01"


def test_search_and_update_room(client):
    t = client.post("/api/v1/tariffs", json={"category_code": "R1-1300VA", "rate_per_kwh": 1444.7}).get_json()["data"]
    r = client.post(
        "/api/v1/rooms", json={"tariff_id": t["id"], "room_code": "RM-02", "name": "Studio", "max_power_watt": 1000}
    ).get_json()["data"]

    search_res = client.get("/api/v1/rooms?q=Studio")
    assert len(search_res.get_json()["data"]) == 1

    upd_res = client.put(f"/api/v1/rooms/{r['id']}", json={"max_power_watt": 2200})
    assert upd_res.status_code == 200
    assert upd_res.get_json()["data"]["max_power_watt"] == 2200.0


def test_get_nonexistent_room_404(client):
    res = client.get("/api/v1/rooms/999")
    assert res.status_code == 404