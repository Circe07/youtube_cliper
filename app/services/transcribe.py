from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class WordTimestamp:
    word: str
    start: float
    end: float


def _default_model_factory() -> Any:
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError(
            "faster-whisper is not installed. Install requirements and rebuild the container."
        ) from exc

    return WhisperModel("base", compute_type="int8")


def transcribe_with_timestamps(
    video_path: str,
    language: str = "es",
    model_factory: Callable[[], Any] | None = None,
) -> list[WordTimestamp]:
    factory = model_factory or _default_model_factory
    model = factory()
    if model is None:
        raise RuntimeError("Whisper model could not be initialized.")

    segments, _info = model.transcribe(
        video_path,
        language=language,
        word_timestamps=True,
        vad_filter=True,
    )

    words: list[WordTimestamp] = []
    for segment in segments:
        for token in getattr(segment, "words", []) or []:
            text = str(getattr(token, "word", "")).strip()
            if not text:
                continue
            words.append(
                WordTimestamp(
                    word=text,
                    start=float(getattr(token, "start", 0.0)),
                    end=float(getattr(token, "end", 0.0)),
                )
            )

    return words
