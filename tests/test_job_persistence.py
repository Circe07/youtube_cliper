from app.api.schemas import CreateJobRequest
from app.services.jobs import JobService


def test_job_persists_across_service_instances() -> None:
    service_a = JobService()
    created = service_a.create_job(
        CreateJobRequest(
            youtube_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            language="es",
            clip_count=1,
            min_duration=20,
            max_duration=45,
            enable_gifs=False,
        )
    )

    service_b = JobService()
    loaded = service_b.get_job(created.job_id)

    assert loaded is not None
    assert loaded.job_id == created.job_id
