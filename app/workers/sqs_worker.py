import json
import logging
import time
from typing import Callable

from app.core.config import settings
from app.services.jobs import JobService, job_service
from app.services.pipeline import process_pipeline
from app.services.queue import SqsQueueClient

logger = logging.getLogger(__name__)


def process_job_message(
    message: dict[str, str],
    job_service: JobService,
    processor: Callable[[dict[str, str]], dict[str, str]] = process_pipeline,
) -> None:
    job_id = message["job_id"]
    job_service.update_status(job_id, "processing")
    try:
        result = processor(message)
        clips = result.get("clips", []) if isinstance(result, dict) else []
        if clips:
            job_service.set_clips(job_id, clips)
        job_service.update_status(job_id, "completed")
    except Exception as exc:  # pragma: no cover - defensive path
        job_service.update_status(job_id, "failed", error_message=str(exc))
        raise


def run() -> None:
    if not settings.sqs_queue_url:
        logger.warning("SQS_QUEUE_URL not configured, worker idling.")
        while True:
            time.sleep(10)

    client = SqsQueueClient(queue_url=settings.sqs_queue_url, region_name=settings.aws_region)
    while True:
        messages = client.receive_messages(max_number=5, wait_seconds=10)
        if not messages:
            continue

        for raw_message in messages:
            receipt_handle = raw_message["ReceiptHandle"]
            body = json.loads(raw_message["Body"])
            process_job_message(message=body, job_service=job_service)
            client.delete_message(receipt_handle=receipt_handle)


if __name__ == "__main__":
    run()
