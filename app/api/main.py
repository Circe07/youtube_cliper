from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes_jobs import router as jobs_router
from app.api.schemas import HealthResponse
from app.core.logging import configure_logging, request_logging_middleware
from app.db.models import Base
from app.db.session import engine

@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Clipper AI API", version="0.1.0", lifespan=lifespan)
app.middleware("http")(request_logging_middleware)
app.include_router(jobs_router)


@app.get("/health", response_model=HealthResponse)
def healthcheck() -> HealthResponse:
    return HealthResponse(status="ok")
