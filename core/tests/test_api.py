from tests.conftest import client


def test_root_response_200():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": "This response will be condensed if necessary."}


def test_login_response_401():
    payload = {
        "username": "test",
        "email": "test@example.com",
        "password": "1234"
    }

    response = client.post("/users/login", json=payload)
    assert response.status_code == 401
