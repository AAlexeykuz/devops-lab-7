import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session
from user_backend.__main__ import app
from user_backend.db.session import engine
from user_backend.models.user import User

client = TestClient(app)

# Set this to the router prefix mounted in your app (e.g. "/api/v1/user" or "/user")
PREFIX = "/api/v1/users"

users = [
    {
        "id": 1,
        "name": "Ivan Ivanov",
        "age": 30,
        "male": True,
    },
    {
        "id": 2,
        "name": "Petr Petrov",
        "age": 25,
        "male": True,
    },
]


@pytest.fixture(autouse=True)
def reset_user_table():
    with Session(engine) as db:
        db.execute(text('TRUNCATE TABLE "user" RESTART IDENTITY CASCADE'))
        db.add_all(
            [
                User(
                    name=users[0]["name"],
                    age=users[0]["age"],
                    male=users[0]["male"],
                ),
                User(
                    name=users[1]["name"],
                    age=users[1]["age"],
                    male=users[1]["male"],
                ),
            ]
        )
        db.commit()


def test_get_existed_user():
    """Получение существующего пользователя по ID"""
    response = client.get(f"{PREFIX}/{users[0]['id']}")
    assert response.status_code == 200
    assert response.json() == users[0]


def test_get_unexisted_user():
    """Получение несуществующего пользователя"""
    response = client.get(f"{PREFIX}/999999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_create_user():
    """Создание пользователя"""
    new_user = {
        "name": "Pon Ponov",
        "age": 28,
        "male": True,
    }

    response = client.post(f"{PREFIX}/", json=new_user)
    assert response.status_code == 201

    created_id = response.json()
    assert isinstance(created_id, int)

    response = client.get(f"{PREFIX}/{created_id}")
    assert response.status_code == 200
    assert response.json() == {
        "id": created_id,
        **new_user,
    }


def test_update_user():
    """Изменение данных пользователя"""
    user_id = users[0]["id"]
    updated_data = {
        "name": "Updated Name",
        "age": 35,
        "male": False,
    }

    response = client.put(f"{PREFIX}/{user_id}", json=updated_data)
    assert response.status_code == 204

    response = client.get(f"{PREFIX}/{user_id}")
    assert response.status_code == 200
    assert response.json() == {
        "id": user_id,
        **updated_data,
    }


def test_delete_user():
    """Удаление пользователя"""
    user_id = users[0]["id"]

    response = client.delete(PREFIX, params={"user_id": user_id})
    assert response.status_code == 204

    response = client.get(f"{PREFIX}/{user_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
