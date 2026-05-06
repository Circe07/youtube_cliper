from pathlib import Path
from typing import Any, Callable

from app.core.config import settings
from app.services.clip_candidates import generate_candidates
from app.services.ingest_youtube import download_youtube_video
from app.services.render_ffmpeg import render_vertical_clip_with_subtitles
from app.services.storage_s3 import S3Storage
from app.services.subtitles_ass import generate_dynamic_ass_subtitles
from app.services.transcribe import WordTimestamp, transcribe_with_timestamps


def process_pipeline(
    message: dict[str, str],
    video_workdir: str | None = None,
    downloader: Callable[[str, str], str] = download_youtube_video,
    transcriber: Callable[..., list[WordTimestamp]] = transcribe_with_timestamps,
    subtitle_generator: Callable[[list[WordTimestamp], str], str] = generate_dynamic_ass_subtitles,
    renderer: Callable[[str, str, Any, str, int], str] = render_vertical_clip_with_subtitles,
    storage: S3Storage | None = None,
) -> dict[str, Any]:
    job_id = message["job_id"]
    youtube_url = message["youtube_url"]
    language = message.get("language", "es")
    clip_count = int(message.get("clip_count", "3"))

    base_workdir = video_workdir or settings.video_workdir
    output_dir = str(Path(base_workdir) / job_id)
    video_path = downloader(youtube_url=youtube_url, output_dir=output_dir)
    words = transcriber(video_path=video_path, language=language)
    candidates = generate_candidates(words=words, clip_count=clip_count)
    subtitles_ass_path = subtitle_generator(words=words, output_dir=output_dir)
    rendered_clips_paths = [
        renderer(
            video_path=video_path,
            subtitles_ass_path=subtitles_ass_path,
            candidate=candidate,
            output_dir=output_dir,
            index=index,
        )
        for index, candidate in enumerate(candidates)
    ]
    rendered_clips: list[dict[str, str | None]] = [
        {"clip_path": clip_path, "clip_s3_uri": None, "download_url": None}
        for clip_path in rendered_clips_paths
    ]

    result = {
        "job_id": job_id,
        "video_path": video_path,
        "clips_count": str(len(candidates)),
        "subtitles_ass_path": subtitles_ass_path,
        "clips": rendered_clips,
    }
    if storage is None and settings.s3_bucket:
        storage = S3Storage(bucket=settings.s3_bucket, region_name=settings.aws_region)
    if storage is not None:
        key = f"jobs/{job_id}/{Path(video_path).name}"
        result["source_s3_uri"] = storage.upload_file(local_path=video_path, key=key)
        for item in rendered_clips:
            clip_path = item["clip_path"]
            if not clip_path:
                continue
            clip_name = Path(clip_path).name
            clip_key = f"jobs/{job_id}/clips/{clip_name}"
            item["clip_s3_uri"] = storage.upload_file(local_path=clip_path, key=clip_key)
            item["download_url"] = storage.generate_presigned_url(key=clip_key)

    return result
