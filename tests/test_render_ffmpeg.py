from pathlib import Path

from app.services.clip_candidates import ClipCandidate
from app.services.render_ffmpeg import render_vertical_clip_with_subtitles


def test_render_vertical_clip_with_subtitles_invokes_runner(tmp_path: Path) -> None:
    video_path = tmp_path / "input.mp4"
    subtitles_path = tmp_path / "subtitles.ass"
    video_path.write_text("video", encoding="utf-8")
    subtitles_path.write_text("subs", encoding="utf-8")
    candidate = ClipCandidate(start=1.2, end=4.8, score=0.9, reason="test")
    captured: dict[str, list[str]] = {}

    def fake_runner(command: list[str]) -> None:
        captured["command"] = command
        output = Path(command[-1])
        output.write_text("rendered", encoding="utf-8")

    output_path = render_vertical_clip_with_subtitles(
        video_path=str(video_path),
        subtitles_ass_path=str(subtitles_path),
        candidate=candidate,
        output_dir=str(tmp_path),
        index=0,
        command_runner=fake_runner,
    )

    assert Path(output_path).exists()
    assert "-vf" in captured["command"]
    vf_index = captured["command"].index("-vf")
    vf_arg = captured["command"][vf_index + 1]
    assert "subtitles=" in vf_arg
    assert "scale=1080:1920:force_original_aspect_ratio=increase" in vf_arg
    assert "crop=1080:1920" in vf_arg
