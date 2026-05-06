import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    aws_region: str = field(default_factory=lambda: os.getenv("AWS_REGION", "us-east-1"))
    sqs_queue_url: str | None = field(default_factory=lambda: os.getenv("SQS_QUEUE_URL"))
    s3_bucket: str | None = field(default_factory=lambda: os.getenv("S3_BUCKET"))
    video_workdir: str = field(default_factory=lambda: os.getenv("VIDEO_WORKDIR", "/tmp/clipper-ai"))
    database_url: str = field(default_factory=lambda: os.getenv("DATABASE_URL", "sqlite:///./clipper_ai.db"))


settings = Settings()
