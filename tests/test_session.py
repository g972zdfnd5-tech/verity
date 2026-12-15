"""Проверки шага игровой сессии (Ясин)."""
from verity.session import DEAD, WON, Session


def test_step_reaches_finish():
    """Шаг за линию финиша переводит сессию в состояние победы."""
    level = {"length": 10, "height": 5, "start": {"x": 0, "y": 4},
             "finish": {"x": 0.1}, "solids": [], "spikes": []}
    session = Session(level)

    session.step(False)

    assert session.status == WON
    assert session.win_time == session.elapsed()
    assert session.elapsed() > 0


def test_step_after_death_does_nothing():
    """Шаг после гибели не меняет позицию и счётчик смертей."""
    level = {"length": 10, "height": 5, "start": {"x": 0, "y": 4},
             "finish": {"x": 9}, "solids": [],
             "spikes": [{"rect": [0.5, 4, 1, 1], "dir": "up"}]}
    session = Session(level)
    session.step(False)
    assert session.status == DEAD
    position = (session.player.x, session.player.y)
    assert session.deaths == 1

    session.step(True)

    assert session.status == DEAD
    assert (session.player.x, session.player.y) == position
    assert session.deaths == 1
