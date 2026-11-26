def test_register_smart_meter_success(client):
    t = client.post("/api/v1/tariffs", json={"category_code": "R1-1300VA", "rate_per_kwh": 1500}).get_json()["data"]
    r = client.post(
        "/api/v1/rooms", json={"tariff_id": t["id"], "room_code": "RM-01", "name": "Kamar 01", "max_power_watt": 1300}
    ).get_json()["data"]

    res = client.post("/api/v1/meters", json={"room_id": r["id"], "device_serial": "PZEM-001"})
    body = res.get_json()
    assert res.status_code == 201
    assert "x_device_token" in body["data"]


def test_register_meter_invalid_room_404(client):
    res = client.post("/api/v1/meters", json={"room_id": 999, "device_serial": "PZEM-999"})
    assert res.status_code == 404