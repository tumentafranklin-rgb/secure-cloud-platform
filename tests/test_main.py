import pytest

from app.main import app, equipment

client = app.test_client()


@pytest.fixture(autouse=True)
def reset_equipment():
    saved = list(equipment)
    yield
    equipment[:] = saved


def test_health_is_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_list_has_radio():
    response = client.get("/equipment")
    names = [item["name"] for item in response.get_json()]
    assert "Radio" in names


def test_add_good_item():
    response = client.post("/equipment", json={"name": "Drone"})
    assert response.status_code == 201
    assert response.get_json()["status"] == "ready"


def test_reject_bad_status():
    response = client.post("/equipment", json={"name": "Truck", "status": "stolen"})
    assert response.status_code == 400


def test_reject_missing_name():
    response = client.post("/equipment", json={"status": "ready"})
    assert response.status_code == 400


def test_low_stock_shows_generator():
    response = client.get("/low-stock")
    assert response.get_json() == [{"name": "Generator", "order": 2}]


def test_readiness_percent():
    response = client.get("/readiness")
    assert response.get_json() == {"ready": 15, "total": 17, "percent": 88.2}


def test_reject_negative_quantity():
    response = client.post("/equipment", json={"name": "Truck", "quantity": -5})
    assert response.status_code == 400