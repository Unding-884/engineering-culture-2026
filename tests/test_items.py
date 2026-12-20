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


def test_items_search_matches_title_without_case_sensitivity():
    storage.clear()

    client.post("/items", json={"title": "Теорія ймовірності"})
    client.post("/items", json={"title": "Філософія"})

    response = client.get("/items", params={"q": "ЙМОВІРНОСТІ"})

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Теорія ймовірності"]


def test_items_search_with_empty_query_returns_all_items():
    storage.clear()

    client.post("/items", json={"title": "Теорія ймовірності"})
    client.post("/items", json={"title": "Філософія"})

    response = client.get("/items", params={"q": ""})

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_items_search_combines_with_status_filter():
    storage.clear()

    client.post("/items", json={"title": "Консультація з Python", "status": "new"})
    client.post("/items", json={"title": "Консультація з Python", "status": "done"})
    client.post("/items", json={"title": "Консультація з Java", "status": "done"})

    response = client.get("/items", params={"q": "python", "status": "done"})

    assert response.status_code == 200
    items = response.json()
    assert len(items) == 1
    assert items[0]["title"] == "Консультація з Python"
    assert items[0]["status"] == "done"


def test_items_filter_by_invalid_status_returns_422():
    storage.clear()

    response = client.get("/items", params={"status": "unknown"})

    assert response.status_code == 422


def test_items_filter_by_status_returns_only_matching_items():
    storage.clear()

    client.post("/items", json={"title": "Очікує", "status": "new"})
    client.post("/items", json={"title": "Проведена", "status": "done"})

    response = client.get("/items", params={"status": "done"})

    assert response.status_code == 200
    items = response.json()
    assert len(items) == 1
    assert items[0]["title"] == "Проведена"
    assert items[0]["status"] == "done"


def test_items_without_status_returns_all_items():
    storage.clear()

    client.post("/items", json={"title": "Очікує", "status": "new"})
    client.post("/items", json={"title": "Проведена", "status": "done"})

    response = client.get("/items")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_delete_item_removes_it_from_queue():
    storage.clear()

    created = client.post("/items", json={"title": "Запис для видалення"})
    item_id = created.json()["id"]

    delete_response = client.delete(f"/items/{item_id}")

    assert delete_response.status_code == 204
    assert client.get(f"/items/{item_id}").status_code == 404
    assert client.get("/items").json() == []


def test_delete_item_twice_returns_404():
    storage.clear()

    created = client.post("/items", json={"title": "Тимчасовий запис"})
    item_id = created.json()["id"]

    assert client.delete(f"/items/{item_id}").status_code == 204

    second_delete = client.delete(f"/items/{item_id}")

    assert second_delete.status_code == 404
