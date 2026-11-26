
from backend.app import app


def test_health_api():
    client = app.test_client()

    response = client.get("/api/health")

    assert response.status_code == 200


def test_crop_list_api():
    client = app.test_client()

    response = client.get("/api/crops/")

    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert "crops" in data
    assert "count" in data


def test_crop_creation_requires_admin():
    client = app.test_client()

    response = client.post(
        "/api/crops/",
        json={
            "crop_name": "Pytest_Test_Crop",
            "description": "Temporary test crop"
        }
    )

    assert response.status_code == 401

    data = response.get_json()

    assert data["success"] is False
