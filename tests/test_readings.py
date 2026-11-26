def _create_meter(client, max_watt=1000.0):
    t = client.post("/api/v1/tariffs", json={"category_code": "R1", "rate_per_kwh": 1500.0}).get_json()["data"]
    r = client.post(
        "/api/v1/rooms", json={"tariff_id": t["id"], "room_code": "R-01", "name": "Room 1", "max_power_watt": max_watt}
    ).get_json()["data"]
    m = client.post("/api/v1/meters", json={"room_id": r["id"], "device_serial": "PZEM-01"}).get_json()["data"]
    return m["id"], m["x_device_token"]


def test_ingest_reading_normal_and_cost(client):
    meter_id, token = _create_meter(client, 1000.0)
    res = client.post(
        "/api/v1/readings",
        headers={"X-Device-Token": token},
        json={"meter_id": meter_id, "voltage": 220, "current": 2, "power_watt": 440, "energy_kwh": 10},
    )
    body = res.get_json()
    assert res.status_code == 201
    assert body["data"]["reading"]["estimated_cost"] == 15000.0
    assert body["data"]["alert_triggered"] is False


def test_ingest_reading_missing_token_401(client):
    meter_id, _ = _create_meter(client)
    res = client.post(
        "/api/v1/readings",
        json={"meter_id": meter_id, "voltage": 220, "current": 1, "power_watt": 220, "energy_kwh": 1},
    )
    assert res.status_code == 401


def test_ingest_reading_invalid_token_403(client):
    meter_id, _ = _create_meter(client)
    res = client.post(
        "/api/v1/readings",
        headers={"X-Device-Token": "token_palsu"},
        json={"meter_id": meter_id, "voltage": 220, "current": 1, "power_watt": 220, "energy_kwh": 1},
    )
    assert res.status_code == 403


def test_ingest_reading_negative_value_400(client):
    meter_id, token = _create_meter(client)
    res = client.post(
        "/api/v1/readings",
        headers={"X-Device-Token": token},
        json={"meter_id": meter_id, "voltage": 220, "current": 1, "power_watt": -100, "energy_kwh": 1},
    )
    assert res.status_code == 400


def test_ingest_reading_triggers_warning(client):
    meter_id, token = _create_meter(client, 1000.0)
    res = client.post(
        "/api/v1/readings",
        headers={"X-Device-Token": token},
        json={"meter_id": meter_id, "voltage": 220, "current": 4.1, "power_watt": 900, "energy_kwh": 5},
    )
    body = res.get_json()
    assert res.status_code == 201
    assert body["data"]["alert_triggered"] is True
    assert body["data"]["alert"]["severity"] == "warning"


def test_ingest_reading_triggers_critical(client):
    meter_id, token = _create_meter(client, 1000.0)
    res = client.post(
        "/api/v1/readings",
        headers={"X-Device-Token": token},
        json={"meter_id": meter_id, "voltage": 215, "current": 5.5, "power_watt": 1182.5, "energy_kwh": 8},
    )
    body = res.get_json()
    assert res.status_code == 201
    assert body["data"]["alert_triggered"] is True
    assert body["data"]["alert"]["severity"] == "critical"


def test_readings_pagination_and_sorting(client):
    meter_id, token = _create_meter(client)
    for w in [100, 200, 300]:
        client.post(
            "/api/v1/readings",
            headers={"X-Device-Token": token},
            json={"meter_id": meter_id, "voltage": 220, "current": 1, "power_watt": w, "energy_kwh": 1},
        )
    res = client.get(f"/api/v1/readings?meter_id={meter_id}&page=1&per_page=2&sort=desc")
    body = res.get_json()
    assert res.status_code == 200
    assert len(body["data"]) == 2
    assert body["meta"]["total_items"] == 3
    assert body["meta"]["total_pages"] == 2