def test_create_task(client, auth_headers):
    res = client.post("/api/tasks", json={"title": "Test task"}, headers=auth_headers)
    assert res.status_code == 201
    assert res.get_json()["task"]["title"] == "Test task"

def test_create_task_with_all_fields(client, auth_headers):
    res = client.post("/api/tasks", json={
        "title": "Full task",
        "description": "A detailed description",
        "priority": "high",
        "status": "in_progress",
        "due_date": "2025-12-31T23:59:59"
    }, headers=auth_headers)
    assert res.status_code == 201
    task = res.get_json()["task"]
    assert task["priority"] == "high"
    assert task["status"] == "in_progress"

def test_get_tasks(client, auth_headers):
    client.post("/api/tasks", json={"title": "Task 1"}, headers=auth_headers)
    client.post("/api/tasks", json={"title": "Task 2"}, headers=auth_headers)
    res = client.get("/api/tasks", headers=auth_headers)
    assert res.status_code == 200
    assert len(res.get_json()["tasks"]) == 2

def test_filter_tasks_by_status(client, auth_headers):
    client.post("/api/tasks", json={"title": "Todo task", "status": "todo"}, headers=auth_headers)
    client.post("/api/tasks", json={"title": "Done task", "status": "done"}, headers=auth_headers)
    res = client.get("/api/tasks?status=todo", headers=auth_headers)
    tasks = res.get_json()["tasks"]
    assert all(t["status"] == "todo" for t in tasks)

def test_update_task(client, auth_headers):
    res = client.post("/api/tasks", json={"title": "Old title"}, headers=auth_headers)
    task_id = res.get_json()["task"]["id"]
    res = client.patch(f"/api/tasks/{task_id}", json={"title": "New title", "status": "in_progress"}, headers=auth_headers)
    assert res.status_code == 200
    assert res.get_json()["task"]["title"] == "New title"

def test_complete_task_sets_completed_at(client, auth_headers):
    res = client.post("/api/tasks", json={"title": "Complete me"}, headers=auth_headers)
    task_id = res.get_json()["task"]["id"]
    res = client.patch(f"/api/tasks/{task_id}", json={"status": "done"}, headers=auth_headers)
    assert res.get_json()["task"]["completed_at"] is not None

def test_delete_task(client, auth_headers):
    res = client.post("/api/tasks", json={"title": "To delete"}, headers=auth_headers)
    task_id = res.get_json()["task"]["id"]
    res = client.delete(f"/api/tasks/{task_id}", headers=auth_headers)
    assert res.status_code == 200
    res = client.get(f"/api/tasks/{task_id}", headers=auth_headers)
    assert res.status_code == 404

def test_task_isolation(client, auth_headers):
    """Users cannot access each other's tasks."""
    res = client.post("/api/tasks", json={"title": "Private task"}, headers=auth_headers)
    task_id = res.get_json()["task"]["id"]
    client.post("/api/auth/register", json={"username": "other", "email": "other@test.com", "password": "OtherPass1"})
    res2 = client.post("/api/auth/login", json={"username": "other", "password": "OtherPass1"})
    other_headers = {"Authorization": f"Bearer {res2.get_json()['access_token']}"}
    res = client.get(f"/api/tasks/{task_id}", headers=other_headers)
    assert res.status_code == 404

def test_task_stats(client, auth_headers):
    client.post("/api/tasks", json={"title": "T1", "priority": "high"}, headers=auth_headers)
    client.post("/api/tasks", json={"title": "T2", "status": "done"}, headers=auth_headers)
    res = client.get("/api/tasks/stats", headers=auth_headers)
    assert res.status_code == 200
    data = res.get_json()
    assert "by_status" in data
    assert "by_priority" in data
    assert "total" in data
