def test_filter_and_resolve_overload_alert(client):
    t = client.post("/api/v1/tariffs", json={"category_code": "R1", "rate_per_kwh": 1500}).get_json()["data"]
    r = client.post(
        "/api/v1/rooms", json={"tariff_id": t["id"], "room_code": "R-01", "name": "Room 1", "max_power_watt": 1000}
    ).get_json()["data"]
    m = client.post("/api/v1/meters", json={"room_id": r["id"], "device_serial": "PZEM-01"}).get_json()["data"]

    ing = client.post(
        "/api/v1/readings",
        headers={"X-Device-Token": m["x_device_token"]},
        json={"meter_id": m["id"], "voltage": 220, "current": 6, "power_watt": 1320, "energy_kwh": 5},
    ).get_json()
    alert_id = ing["data"]["alert"]["id"]

    list_res = client.get("/api/v1/alerts?severity=critical&is_resolved=false")
    assert len(list_res.get_json()["data"]) == 1

    res_patch = client.patch(f"/api/v1/alerts/{alert_id}/resolve")
    assert res_patch.status_code == 200
    assert res_patch.get_json()["data"]["is_resolved"] is True