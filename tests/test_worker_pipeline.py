from app.api.schemas import CreateJobRequest
from app.services.jobs import JobService
from app.workers.sqs_worker import process_job_message


def test_process_job_message_marks_job_completed() -> None:
    service = JobService()
    job = service.create_job(
        CreateJobRequest(
            youtube_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            language="es",
            clip_count=1,
            min_duration=20,
            max_duration=45,
            enable_gifs=False,
        )
    )

    message = {"job_id": job.job_id, "youtube_url": "https://youtube.com/x"}
    process_job_message(message=message, job_service=service, processor=lambda _: {})

    updated = service.get_job(job.job_id)
    assert updated is not None
    assert updated.status == "completed"
