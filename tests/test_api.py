def test_service_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_equipment_flow(client):
    r = client.post("/equipment", json={"name": "TR-01", "type": "transformer", "location": "DC1"})
    assert r.status_code == 201
    eq_id = r.json()["id"]

    assert client.get("/equipment").json()[0]["name"] == "TR-01"

    for parameter, value in [("insulation_resistance", 50), ("insulation_resistance", 1500)]:
        r = client.post(f"/equipment/{eq_id}/measurements", json={"parameter": parameter, "value": value})
        assert r.status_code == 201

    assert len(client.get(f"/equipment/{eq_id}/measurements").json()) == 2

    health = client.get(f"/equipment/{eq_id}/health").json()
    assert health["health_index"] == 100  # en son ölçüm kullanılır
    assert health["category"] == "iyi"
    assert "dga_tdcg" in health["missing_parameters"]


def test_unknown_parameter_rejected(client):
    eq_id = client.post("/equipment", json={"name": "CJ-1", "type": "cable_joint"}).json()["id"]
    r = client.post(f"/equipment/{eq_id}/measurements", json={"parameter": "dga_tdcg", "value": 1})
    assert r.status_code == 422


def test_missing_equipment_404(client):
    assert client.get("/equipment/999/health").status_code == 404
