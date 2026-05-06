# Clipper AI MVP (API)

MVP backend scaffold in Python for generating short clips from YouTube videos.

## Local setup

1. Create virtualenv and install dependencies:
   - `python -m venv .venv`
   - `.venv\\Scripts\\activate`
   - `pip install -r requirements.txt`
2. Run tests:
   - `python -m pytest -q`
3. Start API locally:
   - `uvicorn app.api.main:app --reload`

## Persistence

- Jobs and clips are persisted with SQLAlchemy.
- Default DB: `sqlite:///./clipper_ai.db`
- Configure Postgres via `DATABASE_URL`, for example:
  - `postgresql+psycopg://user:password@host:5432/clipper_ai`

## Docker

- `docker compose up --build`
- API health: `http://localhost:8000/health`
- Includes:
  - `db` (Postgres 16) with persistent volume `postgres_data`
  - `localstack` (S3/SQS for local AWS emulation)
  - `api` + `worker` both configured with `DATABASE_URL`

### ECS/Fargate-ready env vars

- `DATABASE_URL` (RDS Postgres): `postgresql+psycopg://user:password@host:5432/clipper_ai`
- `AWS_REGION`
- `S3_BUCKET`
- `SQS_QUEUE_URL`

## AWS deployment scaffold

- Terraform scaffold is available at `infra/terraform`.
- Includes ECS (API + worker), ECR, RDS, S3, SQS, IAM and CloudWatch logs.
- Production additions included:
  - public ALB for API
  - worker autoscaling by SQS backlog
  - Secrets Manager injection for `DATABASE_URL`
- Start with `infra/terraform/terraform.tfvars.example` and follow `infra/terraform/README.md`.
- CI/CD workflow is included at `.github/workflows/deploy-aws.yml`.
- Workflow now supports AWS OIDC role assumption (`AWS_ROLE_TO_ASSUME`) instead of static keys.

## Current endpoints

- `POST /jobs`
- `GET /jobs/{job_id}`
- `GET /jobs/{job_id}/clips`
- `GET /health`

## Queue + worker flow (MVP)

- `POST /jobs` persists the job and publishes a message to SQS when `SQS_QUEUE_URL` is configured.
- `app/workers/sqs_worker.py` consumes queue messages and runs the processing pipeline.
- Pipeline currently includes:
  - YouTube download (`yt-dlp`)
  - Timestamped transcription (`faster-whisper`)
  - Candidate clips stub
  - Dynamic subtitle file generation (`.ass`, karaoke-style word timing)
  - Clip render with `ffmpeg` (`9:16` crop + burned subtitles)
  - Optional S3 upload for source + rendered clips when `S3_BUCKET` is configured
  - Pre-signed URLs for clip downloads
