from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Job(Base):
    __tablename__ = "jobs"

    job_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    youtube_url: Mapped[str] = mapped_column(Text(), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[str] = mapped_column(String(64), nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text(), nullable=True)

    clips: Mapped[list["Clip"]] = relationship(
        "Clip", back_populates="job", cascade="all, delete-orphan"
    )


class Clip(Base):
    __tablename__ = "clips"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    job_id: Mapped[str] = mapped_column(ForeignKey("jobs.job_id"), nullable=False, index=True)
    clip_path: Mapped[str] = mapped_column(Text(), nullable=False)
    clip_s3_uri: Mapped[str | None] = mapped_column(Text(), nullable=True)
    download_url: Mapped[str | None] = mapped_column(Text(), nullable=True)

    job: Mapped[Job] = relationship("Job", back_populates="clips")
