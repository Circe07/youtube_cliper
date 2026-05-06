from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol
from uuid import uuid4

from sqlalchemy import delete
from sqlalchemy.orm import sessionmaker

from app.api.schemas import CreateJobRequest
from app.core.config import settings
from app.db.models import Base, Clip, Job
from app.db.session import SessionLocal
from app.services.queue import SqsQueueClient


@dataclass
class JobRecord:
    job_id: str
    youtube_url: str
    status: str
    created_at: str | None = None
    error_message: str | None = None
    clips: list[dict[str, str | None]] | None = None


class QueuePublisher(Protocol):
    def publish(self, message: dict[str, str]) -> None:
        ...


class InMemoryQueuePublisher:
    def __init__(self) -> None:
        self.messages: list[dict[str, str]] = []

    def publish(self, message: dict[str, str]) -> None:
        self.messages.append(message)


class JobService:
    def __init__(
        self,
        queue_publisher: QueuePublisher | None = None,
        session_factory: sessionmaker = SessionLocal,
    ) -> None:
        self._queue_publisher = queue_publisher
        self._session_factory = session_factory
        bind = self._session_factory.kw.get("bind")
        if bind is not None:
            Base.metadata.create_all(bind=bind)

    def create_job(self, payload: CreateJobRequest) -> JobRecord:
        job_id = str(uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        with self._session_factory() as session:
            model = Job(
                job_id=job_id,
                youtube_url=str(payload.youtube_url),
                status="queued",
                created_at=created_at,
                error_message=None,
            )
            session.add(model)
            session.commit()

        if self._queue_publisher is not None:
            self._queue_publisher.publish(
                {
                    "job_id": job_id,
                    "youtube_url": str(payload.youtube_url),
                    "language": payload.language,
                    "clip_count": str(payload.clip_count),
                    "min_duration": str(payload.min_duration),
                    "max_duration": str(payload.max_duration),
                    "enable_gifs": str(payload.enable_gifs),
                }
            )
        return JobRecord(
            job_id=job_id,
            youtube_url=str(payload.youtube_url),
            status="queued",
            created_at=created_at,
        )

    def get_job(self, job_id: str) -> JobRecord | None:
        with self._session_factory() as session:
            model = session.get(Job, job_id)
            if model is None:
                return None
            clips = [
                {
                    "clip_path": clip.clip_path,
                    "clip_s3_uri": clip.clip_s3_uri,
                    "download_url": clip.download_url,
                }
                for clip in model.clips
            ]
            return JobRecord(
                job_id=model.job_id,
                youtube_url=model.youtube_url,
                status=model.status,
                created_at=model.created_at,
                error_message=model.error_message,
                clips=clips,
            )

    def update_status(self, job_id: str, status: str, error_message: str | None = None) -> None:
        with self._session_factory() as session:
            model = session.get(Job, job_id)
            if model is None:
                return
            model.status = status
            model.error_message = error_message
            session.commit()

    def set_clips(self, job_id: str, clips: list[dict[str, str | None]]) -> None:
        with self._session_factory() as session:
            model = session.get(Job, job_id)
            if model is None:
                return
            session.execute(delete(Clip).where(Clip.job_id == job_id))
            for clip in clips:
                session.add(
                    Clip(
                        job_id=job_id,
                        clip_path=clip.get("clip_path") or "",
                        clip_s3_uri=clip.get("clip_s3_uri"),
                        download_url=clip.get("download_url"),
                    )
                )
            session.commit()


def build_job_service() -> JobService:
    if settings.sqs_queue_url:
        publisher = SqsQueueClient(
            queue_url=settings.sqs_queue_url,
            region_name=settings.aws_region,
        )
        return JobService(queue_publisher=publisher)
    return JobService()


job_service = build_job_service()
