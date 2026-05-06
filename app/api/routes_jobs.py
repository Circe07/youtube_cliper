from fastapi import APIRouter, HTTPException, status

from app.api.schemas import (
    CreateJobRequest,
    JobClipsResponse,
    JobCreatedResponse,
    JobStatusResponse,
)
from app.services.jobs import job_service

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("", response_model=JobCreatedResponse, status_code=status.HTTP_201_CREATED)
def create_job(payload: CreateJobRequest) -> JobCreatedResponse:
    job = job_service.create_job(payload)
    return JobCreatedResponse(job_id=job.job_id, status=job.status)


@router.get("/{job_id}", response_model=JobStatusResponse)
def get_job(job_id: str) -> JobStatusResponse:
    job = job_service.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="job_not_found")
    return JobStatusResponse(job_id=job.job_id, status=job.status, youtube_url=job.youtube_url)


@router.get("/{job_id}/clips", response_model=JobClipsResponse)
def get_job_clips(job_id: str) -> JobClipsResponse:
    job = job_service.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="job_not_found")
    return JobClipsResponse(job_id=job.job_id, clips=job.clips or [])
