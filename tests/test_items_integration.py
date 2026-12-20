from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_nonexistent_item_returns_404():
    storage.clear()

    response = client.get("/items/9999")

    assert response.status_code == 404


def test_create_item_with_empty_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422


def test_create_item_without_title_returns_422():
    storage.clear()

    response = client.post("/items", json={})

    assert response.status_code == 422


def test_create_item_with_too_long_description_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": "Test", "description": "a" * 2001})

    assert response.status_code == 422


def test_create_item_title_length_boundary():
    storage.clear()

    ok_response = client.post("/items", json={"title": "a" * 200})
    bad_response = client.post("/items", json={"title": "a" * 201})

    assert ok_response.status_code == 201
    assert bad_response.status_code == 422
