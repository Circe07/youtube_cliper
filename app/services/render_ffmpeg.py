import subprocess
from pathlib import Path
from typing import Callable

from app.services.clip_candidates import ClipCandidate


def _escape_for_ffmpeg_filter(path: str) -> str:
    normalized = Path(path).resolve().as_posix()
    return normalized.replace(":", r"\:").replace("'", r"\'")


def _run_command(command: list[str]) -> None:
    subprocess.run(command, check=True)


def render_vertical_clip_with_subtitles(
    video_path: str,
    subtitles_ass_path: str,
    candidate: ClipCandidate,
    output_dir: str,
    index: int,
    command_runner: Callable[[list[str]], None] = _run_command,
) -> str:
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    output_path = target_dir / f"clip_{index + 1:03d}.mp4"

    ass_escaped = _escape_for_ffmpeg_filter(subtitles_ass_path)
    filter_graph = (
        "scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,"
        f"subtitles='{ass_escaped}'"
    )

    command = [
        "ffmpeg",
        "-y",
        "-ss",
        f"{candidate.start:.3f}",
        "-to",
        f"{candidate.end:.3f}",
        "-i",
        video_path,
        "-vf",
        filter_graph,
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-c:a",
        "aac",
        "-movflags",
        "+faststart",
        str(output_path),
    ]
    command_runner(command)
    return str(output_path)
