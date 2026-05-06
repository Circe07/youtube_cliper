from pathlib import Path

from app.services.pipeline import process_pipeline
from app.services.transcribe import WordTimestamp


def test_process_pipeline_generates_subtitle_file(tmp_path: Path) -> None:
    def fake_downloader(youtube_url: str, output_dir: str) -> str:
        _ = youtube_url
        target = Path(output_dir)
        target.mkdir(parents=True, exist_ok=True)
        video = target / "sample.mp4"
        video.write_text("fake", encoding="utf-8")
        return str(video)

    def fake_transcriber(video_path: str, language: str) -> list[WordTimestamp]:
        _ = (video_path, language)
        return [
            WordTimestamp(word="hola", start=0.0, end=0.4),
            WordTimestamp(word="mundo", start=0.4, end=0.9),
        ]

    def fake_renderer(
        video_path: str,
        subtitles_ass_path: str,
        candidate: object,
        output_dir: str,
        index: int,
    ) -> str:
        _ = (video_path, subtitles_ass_path, candidate, output_dir, index)
        clip = tmp_path / "job-123" / "clip_001.mp4"
        clip.parent.mkdir(parents=True, exist_ok=True)
        clip.write_text("rendered", encoding="utf-8")
        return str(clip)

    result = process_pipeline(
        message={
            "job_id": "job-123",
            "youtube_url": "https://youtube.com/watch?v=abc",
            "clip_count": "1",
        },
        video_workdir=str(tmp_path),
        downloader=fake_downloader,
        transcriber=fake_transcriber,
        renderer=fake_renderer,
    )

    assert result["job_id"] == "job-123"
    assert result["clips_count"] == "1"
    assert Path(result["subtitles_ass_path"]).exists()
    assert len(result["clips"]) == 1
    assert Path(result["clips"][0]["clip_path"]).exists()
