def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_add_task_requires_login(client):
    assert client.post("/tasks", params={"title": "x"}).status_code == 401


def test_add_and_list_task(signed_in):
    r = signed_in.post("/tasks", params={"title": "learn git"})
    assert r.status_code == 201
    assert r.json()["owner"] == "testuser"
    assert len(signed_in.get("/tasks").json()) == 1


def test_delete_task(signed_in):
    task_id = signed_in.post("/tasks", params={"title": "x"}).json()["id"]
    assert signed_in.delete(f"/tasks/{task_id}").status_code == 204
    assert signed_in.get("/tasks").json() == []


def test_ids_are_not_reused_after_delete(signed_in):
    first = signed_in.post("/tasks", params={"title": "a"}).json()["id"]
    signed_in.delete(f"/tasks/{first}")
    second = signed_in.post("/tasks", params={"title": "b"}).json()["id"]
    assert second != first