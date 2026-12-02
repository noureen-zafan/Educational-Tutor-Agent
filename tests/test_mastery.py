import pytest
from contracts.mastery import update_mastery


def test_first_attempt_moves_from_neutral():
    assert update_mastery(None, 10, 10) == 0.65
    assert update_mastery(None, 0, 10) == 0.35


def test_recent_attempts_matter_more():
    m = None
    for s in (10, 10, 10, 0):
        m = update_mastery(m, s, 10)
    assert m < update_mastery(update_mastery(update_mastery(None, 10, 10), 10, 10), 10, 10)


def test_stays_in_range():
    m = None
    for _ in range(50):
        m = update_mastery(m, 10, 10)
    assert 0 <= m <= 1


def test_invalid_score_rejected():
    with pytest.raises(ValueError):
        update_mastery(0.5, 11, 10)
