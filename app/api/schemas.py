from pydantic import BaseModel, Field, HttpUrl


class CreateJobRequest(BaseModel):
    youtube_url: HttpUrl
    language: str = Field(default="es", min_length=2, max_length=5)
    clip_count: int = Field(default=3, ge=1, le=10)
    min_duration: int = Field(default=20, ge=5, le=120)
    max_duration: int = Field(default=45, ge=5, le=180)
    enable_gifs: bool = True


class JobCreatedResponse(BaseModel):
    job_id: str
    status: str


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    youtube_url: str


class JobClipItem(BaseModel):
    clip_path: str
    clip_s3_uri: str | None = None
    download_url: str | None = None


class JobClipsResponse(BaseModel):
    job_id: str
    clips: list[JobClipItem]


class HealthResponse(BaseModel):
    status: str
