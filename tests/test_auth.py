def test_register(client):
    res = client.post("/api/auth/register", json={
        "username": "alice", "email": "alice@example.com", "password": "AlicePass1"
    })
    assert res.status_code == 201
    data = res.get_json()
    assert "access_token" in data
    assert data["user"]["username"] == "alice"

def test_register_duplicate_username(client):
    payload = {"username": "bob", "email": "bob@example.com", "password": "BobPass1"}
    client.post("/api/auth/register", json=payload)
    res = client.post("/api/auth/register", json={**payload, "email": "bob2@example.com"})
    assert res.status_code == 409

def test_login(client):
    client.post("/api/auth/register", json={
        "username": "carol", "email": "carol@example.com", "password": "CarolPass1"
    })
    res = client.post("/api/auth/login", json={"username": "carol", "password": "CarolPass1"})
    assert res.status_code == 200
    assert "access_token" in res.get_json()

def test_login_wrong_password(client):
    client.post("/api/auth/register", json={
        "username": "dave", "email": "dave@example.com", "password": "DavePass1"
    })
    res = client.post("/api/auth/login", json={"username": "dave", "password": "wrong"})
    assert res.status_code == 401

def test_me(client, auth_headers):
    res = client.get("/api/auth/me", headers=auth_headers)
    assert res.status_code == 200
    assert res.get_json()["user"]["username"] == "testuser"
