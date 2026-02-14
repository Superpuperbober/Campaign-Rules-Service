from decimal import Decimal

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_history_not_written_on_dry_run(client):
    # create campaign
    resp = client.post(
        "/campaigns",
        json={
            "name": "API test",
            "is_managed": True,
            "schedule_enabled": False,
            "current_status": "active",
            "target_status": "active",
            "stock_days_left": 10,
            "stock_days_min": 5,
            "spend_today": "0.00",
            "budget_limit": "100.00",
        },
    )
    assert resp.status_code == 201
    cid = resp.json()["id"]

    # normal evaluate -> should log
    r1 = client.post(f"/campaigns/{cid}/evaluate")
    assert r1.status_code == 200

    h1 = client.get(f"/campaigns/{cid}/history")
    assert h1.status_code == 200
    count1 = len(h1.json())
    assert count1 == 1

    # dry_run evaluate -> should NOT log
    r2 = client.post(f"/campaigns/{cid}/evaluate?dry_run=true")
    assert r2.status_code == 200

    h2 = client.get(f"/campaigns/{cid}/history")
    assert h2.status_code == 200
    count2 = len(h2.json())

    assert count2 == count1

