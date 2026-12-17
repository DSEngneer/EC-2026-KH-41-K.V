"""Інтеграційні тести ендпойнтів: запит у сервіс і відповідь із нього."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_unknown_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_empty_title_is_rejected_with_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422


def test_rejected_item_is_not_saved():
    storage.clear()
    client.post("/items", json={"title": ""})

    assert client.get("/items").json() == []


def test_new_item_gets_status_new_by_default():
    storage.clear()

    response = client.post("/items", json={"title": "Лекція, А101"})

    assert response.json()["status"] == "new"
