"""Reference mastery update used by the Planner. Mastery is 0 to 1 per student and topic.

Exponentially weighted average: recent attempts count more than old ones.
    new = old + ALPHA * (score / max_score - old)
A student with no history starts at INITIAL (neutral), so one attempt cannot jump to 0 or 1.
"""
ALPHA = 0.3
INITIAL = 0.5


def update_mastery(old: float | None, score: int, max_score: int, alpha: float = ALPHA) -> float:
    if max_score < 1 or not 0 <= score <= max_score:
        raise ValueError("invalid score")
    old = INITIAL if old is None else old
    return round(old + alpha * (score / max_score - old), 4)
