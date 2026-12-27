def test_login_response_401(anon_client):
    # wrong username
    payload = {
        "username": "unkownuser",
        "email": "user@test.com",
        "password": "1234"
    }

    response = anon_client.post("/users/login", json=payload)
    assert response.status_code == 401

    # wrong email
    payload = {
        "username": "usertest",
        "email": "wrong@email.com",
        "password": "1234"
    }

    response = anon_client.post("/users/login", json=payload)
    assert response.status_code == 401

    # wrong password
    payload = {
        "username": "usertest",
        "email": "user@test.com",
        "password": "0000"
    }

    response = anon_client.post("/users/login", json=payload)
    assert response.status_code == 401


def test_login_response_200(anon_client):
    payload = {
        "username": "usertest",
        "email": "user@test.com",
        "password": "1234"
    }

    response = anon_client.post("/users/login", json=payload)
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()


def test_register_response_201(anon_client):
    payload = {
        "username": "test",
        "email": "test@example.com",
        "password": "1234",
        "password_confirm": "1234"
    }

    response = anon_client.post("/users/register", json=payload)
    assert response.status_code == 201
