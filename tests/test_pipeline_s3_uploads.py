from pathlib import Path

from app.services.pipeline import process_pipeline
from app.services.transcribe import WordTimestamp


class FakeStorage:
    def __init__(self) -> None:
        self.uploaded: list[tuple[str, str]] = []

    def upload_file(self, local_path: str, key: str) -> str:
        self.uploaded.append((local_path, key))
        return f"s3://bucket/{key}"

    def generate_presigned_url(self, key: str, expires_in: int = 3600) -> str:
        return f"https://signed.local/{key}?expires={expires_in}"


def test_process_pipeline_uploads_source_and_clips_when_storage_present(tmp_path: Path) -> None:
    storage = FakeStorage()

    def fake_downloader(youtube_url: str, output_dir: str) -> str:
        _ = youtube_url
        target = Path(output_dir)
        target.mkdir(parents=True, exist_ok=True)
        video = target / "source.mp4"
        video.write_text("video", encoding="utf-8")
        return str(video)

    def fake_transcriber(video_path: str, language: str) -> list[WordTimestamp]:
        _ = (video_path, language)
        return [WordTimestamp(word="hola", start=0.0, end=0.5)]

    def fake_renderer(
        video_path: str,
        subtitles_ass_path: str,
        candidate: object,
        output_dir: str,
        index: int,
    ) -> str:
        _ = (video_path, subtitles_ass_path, candidate)
        clip = Path(output_dir) / f"clip_{index + 1:03d}.mp4"
        clip.write_text("clip", encoding="utf-8")
        return str(clip)

    result = process_pipeline(
        message={"job_id": "job-99", "youtube_url": "https://youtube.com/watch?v=x", "clip_count": "1"},
        video_workdir=str(tmp_path),
        downloader=fake_downloader,
        transcriber=fake_transcriber,
        renderer=fake_renderer,
        storage=storage,
    )

    assert result["source_s3_uri"].startswith("s3://bucket/jobs/job-99/source.mp4")
    assert len(result["clips"]) == 1
    assert result["clips"][0]["clip_s3_uri"].startswith("s3://bucket/jobs/job-99/clips/clip_001.mp4")
    assert "download_url" in result["clips"][0]
