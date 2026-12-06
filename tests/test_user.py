from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)

# Существующие пользователи
users = [
    {
        'id': 1,
        'name': 'Ivan Ivanov',
        'email': 'i.i.ivanov@mail.com',
    },
    {
        'id': 2,
        'name': 'Petr Petrov',
        'email': 'p.p.petrov@mail.com',
    }
]

def test_get_existed_user():
    '''Получение существующего пользователя'''
    response = client.get("/api/v1/user", params={'email': users[0]['email']})
    assert response.status_code == 200
    assert response.json() == users[0]

def test_get_unexisted_user():
    response = client.get(
        "/api/v1/user", params={"email": "missing@example.com"}
    )
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_create_user_with_valid_email():
    user = {"name": "New User", "email": "new-user@example.com"}

    try:
        response = client.post("/api/v1/user", json=user)
        assert response.status_code == 201
        created_id = response.json()
        assert isinstance(created_id, int)

        response = client.get(
            "/api/v1/user", params={"email": user["email"]}
        )
        assert response.status_code == 200
        assert response.json() == {"id": created_id, **user}
    finally:
        client.delete("/api/v1/user", params={"email": user["email"]})


def test_create_user_with_invalid_email():
    response = client.post(
        "/api/v1/user",
        json={"name": "Duplicate User", "email": users[0]["email"]},
    )
    assert response.status_code == 409
    assert response.json() == {
        "detail": "User with this email already exists"
    }


def test_delete_user():
    user = {"name": "Temporary User", "email": "temporary@example.com"}

    try:
        response = client.post("/api/v1/user", json=user)
        assert response.status_code == 201

        response = client.delete(
            "/api/v1/user", params={"email": user["email"]}
        )
        assert response.status_code == 204

        response = client.get(
            "/api/v1/user", params={"email": user["email"]}
        )
        assert response.status_code == 404
    finally:
        client.delete("/api/v1/user", params={"email": user["email"]})
