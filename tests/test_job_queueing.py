from app.api.schemas import CreateJobRequest
from app.services.jobs import InMemoryQueuePublisher, JobService


def test_create_job_publishes_message() -> None:
    queue = InMemoryQueuePublisher()
    service = JobService(queue_publisher=queue)

    job = service.create_job(
        CreateJobRequest(
            youtube_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            language="es",
            clip_count=3,
            min_duration=20,
            max_duration=45,
            enable_gifs=True,
        )
    )

    assert len(queue.messages) == 1
    assert queue.messages[0]["job_id"] == job.job_id
    assert queue.messages[0]["youtube_url"] == str(
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    )
