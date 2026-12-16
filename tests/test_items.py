from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_created_item_is_readable_back():
    storage.clear()

    created = client.post("/items", json={"title": "Перший запис"})
    assert created.status_code == 201
    item_id = created.json()["id"]

    assert client.get("/items").json() != []
    assert client.get(f"/items/{item_id}").json()["title"] == "Перший запис"


def test_patch_changes_only_sent_fields():
    storage.clear()
    created = client.post("/items", json={"title": "Лекція, А101", "description": "Потік 1"}).json()

    response = client.patch(f"/items/{created['id']}", json={"status": "done"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "done"
    assert body["title"] == "Лекція, А101"
    assert body["description"] == "Потік 1"
    assert body["created_at"] == created["created_at"]


def test_patch_can_change_title_and_description():
    storage.clear()
    item_id = client.post("/items", json={"title": "Стара назва"}).json()["id"]

    response = client.patch(
        f"/items/{item_id}", json={"title": "Нова назва", "description": "Опис"}
    )

    assert response.json()["title"] == "Нова назва"
    assert client.get(f"/items/{item_id}").json()["description"] == "Опис"


def test_patch_unknown_id_returns_404():
    storage.clear()

    response = client.patch("/items/999", json={"status": "done"})

    assert response.status_code == 404


def test_delete_removes_item_from_list():
    storage.clear()
    item_id = client.post("/items", json={"title": "Помилковий запит"}).json()["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert client.get("/items").json() == []
    assert client.get(f"/items/{item_id}").status_code == 404


def test_repeated_delete_returns_404():
    storage.clear()
    item_id = client.post("/items", json={"title": "Помилковий запит"}).json()["id"]
    client.delete(f"/items/{item_id}")

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 404
