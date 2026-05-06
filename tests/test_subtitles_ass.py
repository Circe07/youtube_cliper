from pathlib import Path

from app.services.subtitles_ass import generate_dynamic_ass_subtitles
from app.services.transcribe import WordTimestamp


def test_generate_dynamic_ass_subtitles_creates_ass_file(tmp_path: Path) -> None:
    words = [
        WordTimestamp(word="hola", start=0.0, end=0.4),
        WordTimestamp(word="mundo", start=0.4, end=0.9),
    ]

    output_path = generate_dynamic_ass_subtitles(words=words, output_dir=str(tmp_path))

    ass_file = Path(output_path)
    assert ass_file.exists()
    content = ass_file.read_text(encoding="utf-8")
    assert "[Script Info]" in content
    assert "Style: Default" in content
    assert r"{\k40}hola {\k50}mundo" in content
