from pathlib import Path

from app.services.transcribe import WordTimestamp


def _format_ass_timestamp(seconds: float) -> str:
    total_centiseconds = int(round(seconds * 100))
    cs = total_centiseconds % 100
    total_seconds = total_centiseconds // 100
    secs = total_seconds % 60
    total_minutes = total_seconds // 60
    mins = total_minutes % 60
    hours = total_minutes // 60
    return f"{hours}:{mins:02d}:{secs:02d}.{cs:02d}"


def _word_to_karaoke(word: WordTimestamp) -> str:
    duration_cs = max(int(round((word.end - word.start) * 100)), 1)
    return rf"{{\k{duration_cs}}}{word.word}"


def generate_dynamic_ass_subtitles(words: list[WordTimestamp], output_dir: str) -> str:
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    ass_path = target_dir / "subtitles.ass"

    if words:
        start = _format_ass_timestamp(words[0].start)
        end = _format_ass_timestamp(words[-1].end)
        karaoke_line = " ".join(_word_to_karaoke(word) for word in words)
        dialogue = f"Dialogue: 0,{start},{end},Default,,0,0,0,,{karaoke_line}"
    else:
        dialogue = "Dialogue: 0,0:00:00.00,0:00:00.50,Default,,0,0,0,,"

    content = "\n".join(
        [
            "[Script Info]",
            "ScriptType: v4.00+",
            "PlayResX: 1080",
            "PlayResY: 1920",
            "",
            "[V4+ Styles]",
            "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,"
            "BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,"
            "BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
            "Style: Default,Arial,64,&H00FFFFFF,&H0000FFFF,&H00000000,&H64000000,"
            "-1,0,0,0,100,100,0,0,1,3,0,2,90,90,160,1",
            "",
            "[Events]",
            "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text",
            dialogue,
            "",
        ]
    )
    ass_path.write_text(content, encoding="utf-8")
    return str(ass_path)
