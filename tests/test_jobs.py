from fastapi.testclient import TestClient

from app.api.main import app


def test_create_job_returns_queued_job() -> None:
    client = TestClient(app)

    payload = {
        "youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "language": "es",
        "clip_count": 3,
        "min_duration": 20,
        "max_duration": 45,
        "enable_gifs": True,
    }
    response = client.post("/jobs", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "queued"
    assert data["job_id"]


def test_get_job_returns_status() -> None:
    client = TestClient(app)
    create_response = client.post(
        "/jobs",
        json={
            "youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "language": "es",
            "clip_count": 3,
            "min_duration": 20,
            "max_duration": 45,
            "enable_gifs": False,
        },
    )
    job_id = create_response.json()["job_id"]

    response = client.get(f"/jobs/{job_id}")

    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == job_id
    assert data["status"] == "queued"
