import subprocess
from pathlib import Path


def download_youtube_video(youtube_url: str, output_dir: str) -> str:
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    output_template = str(target_dir / "%(id)s.%(ext)s")
    command = [
        "yt-dlp",
        "-f",
        "mp4",
        "-o",
        output_template,
        youtube_url,
    ]
    subprocess.run(command, check=True)

    newest_file = max(target_dir.glob("*"), key=lambda p: p.stat().st_mtime)
    return str(newest_file)
