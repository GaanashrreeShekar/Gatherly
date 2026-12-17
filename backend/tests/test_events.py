def test_event_admin_access_and_search(client, accounts, event_payload, make_event):
    assert client.post("/api/events", json=event_payload, headers=accounts["user"]).status_code == 403
    assert client.get("/api/events?search=Gathering&category=Community").json["events"][0]["id"] == make_event


def test_event_update_and_delete(client, accounts, event_payload, make_event):
    assert client.patch(f"/api/events/{make_event}", json={"capacity": 2}, headers=accounts["admin"]).status_code == 200
    assert client.delete(f"/api/events/{make_event}", headers=accounts["admin"]).status_code == 200
    assert client.get(f"/api/events/{make_event}").status_code == 404
