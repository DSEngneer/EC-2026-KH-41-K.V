"""A06:2025 Insecure Design: поле description має верхню межу.

Без межі один запит кладе в пам'ять процесу рядок будь-якого розміру, а
записи живуть у пам'яті без обмеження на кількість.
"""

from fastapi.testclient import TestClient

from app.main import app
from app.models import DESCRIPTION_MAX_LENGTH
from app.storage import storage

client = TestClient(app)


def test_create_rejects_description_over_limit():
    storage.clear()
    payload = {"title": "Запис", "description": "x" * (DESCRIPTION_MAX_LENGTH + 1)}

    response = client.post("/items", json=payload)

    assert response.status_code == 422


def test_create_accepts_description_at_limit():
    storage.clear()
    payload = {"title": "Запис", "description": "x" * DESCRIPTION_MAX_LENGTH}

    response = client.post("/items", json=payload)

    assert response.status_code == 201


def test_update_rejects_description_over_limit():
    storage.clear()
    item_id = client.post("/items", json={"title": "Запис"}).json()["id"]

    response = client.patch(
        f"/items/{item_id}", json={"description": "x" * (DESCRIPTION_MAX_LENGTH + 1)}
    )

    assert response.status_code == 422
