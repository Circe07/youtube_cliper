from dataclasses import dataclass

from app.services.transcribe import WordTimestamp


@dataclass
class ClipCandidate:
    start: float
    end: float
    score: float
    reason: str


def generate_candidates(words: list[WordTimestamp], clip_count: int) -> list[ClipCandidate]:
    if not words:
        return []
    duration = max(words[-1].end, 1.0)
    window = min(max(duration, 20.0), 45.0)
    return [
        ClipCandidate(start=0.0, end=window, score=0.5, reason="mvp_default_candidate")
        for _ in range(clip_count)
    ]
