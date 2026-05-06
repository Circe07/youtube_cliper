from fastapi.testclient import TestClient

from app.api.main import app
from app.services.jobs import job_service


def test_get_job_clips_returns_clip_list() -> None:
    client = TestClient(app)
    create_response = client.post(
        "/jobs",
        json={
            "youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "language": "es",
            "clip_count": 1,
            "min_duration": 20,
            "max_duration": 45,
            "enable_gifs": False,
        },
    )
    job_id = create_response.json()["job_id"]
    job_service.set_clips(
        job_id,
        [
            {
                "clip_path": "/tmp/clip_001.mp4",
                "clip_s3_uri": "s3://bucket/jobs/job/clip_001.mp4",
                "download_url": "https://example.com/clip_001.mp4?signature=abc",
            }
        ],
    )

    response = client.get(f"/jobs/{job_id}/clips")

    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == job_id
    assert len(data["clips"]) == 1
    assert data["clips"][0]["clip_s3_uri"] == "s3://bucket/jobs/job/clip_001.mp4"
