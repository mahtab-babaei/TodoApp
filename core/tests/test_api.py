def test_login_response_401(anon_client):
    payload = {
        "username": "test",
        "email": "test@example.com",
        "password": "1234"
    }

    response = anon_client.post("/users/login", json=payload)
    assert response.status_code == 401


def test_register_response_201(anon_client):
    payload = {
        "username": "test",
        "email": "test@example.com",
        "password": "1234",
        "password_confirm": "1234"
    }

    response = anon_client.post("/users/register", json=payload)
    assert response.status_code == 201
