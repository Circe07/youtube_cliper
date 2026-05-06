import pytest

from app.services.transcribe import WordTimestamp, transcribe_with_timestamps


class FakeWord:
    def __init__(self, word: str, start: float, end: float) -> None:
        self.word = word
        self.start = start
        self.end = end


class FakeSegment:
    def __init__(self, words: list[FakeWord]) -> None:
        self.words = words


class FakeModel:
    def transcribe(self, video_path: str, language: str, word_timestamps: bool, vad_filter: bool):
        assert video_path == "sample.mp4"
        assert language == "es"
        assert word_timestamps is True
        assert vad_filter is True
        segments = [
            FakeSegment(
                words=[
                    FakeWord(" hola", 0.0, 0.2),
                    FakeWord(" mundo ", 0.21, 0.48),
                ]
            )
        ]
        return segments, {"language": "es"}


def test_transcribe_with_timestamps_returns_word_timestamps() -> None:
    words = transcribe_with_timestamps(
        video_path="sample.mp4",
        language="es",
        model_factory=lambda: FakeModel(),
    )

    assert words == [
        WordTimestamp(word="hola", start=0.0, end=0.2),
        WordTimestamp(word="mundo", start=0.21, end=0.48),
    ]


def test_transcribe_raises_runtime_error_when_model_unavailable() -> None:
    with pytest.raises(RuntimeError):
        transcribe_with_timestamps(video_path="sample.mp4", model_factory=lambda: None)
