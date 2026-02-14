def test_schedule_rule_pauses_when_no_slots_today(client):
    resp = client.post(
        "/campaigns",
        json={
            "name": "Schedule check",
            "is_managed": True,
            "schedule_enabled": True,
            "current_status": "active",
            "target_status": "active",
            "stock_days_left": 999,
            "stock_days_min": 1,
            "spend_today": "0.00",
            "budget_limit": "999.00",
        },
    )
    assert resp.status_code == 201
    cid = resp.json()["id"]

    # не добавляем слоты => schedule должен сработать
    r = client.post(f"/campaigns/{cid}/evaluate")
    assert r.status_code == 200
    data = r.json()

    assert data["triggered_rule"] == "schedule"
    assert data["target_status"] == "paused"
