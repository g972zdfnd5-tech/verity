"""Тесты логики окна и отрисовки (Саша)."""
import pygame
import pytest

from verity import game
from verity.errors import GameError
from verity.game import (BG_COLOR, DEAD_COLOR, PLAYER_COLOR, SOLID_COLOR,
                         SPIKE_COLOR, draw_level, draw_player, draw_stats,
                         run_game, spike_triangles)
from verity.physics import Player
from verity.session import Session


def make_level(solids=None, spikes=None):
    """Маленький уровень для проверок."""
    return {"length": 10.0, "height": 5.0, "start": {"x": 0, "y": 4},
            "finish": {"x": 9.0}, "solids": solids or [],
            "spikes": spikes or []}


def make_font():
    """Шрифт pygame (окно не нужно)."""
    pygame.font.init()
    return pygame.font.Font(None, 32)


def pixel(screen, pos):
    """Цвет пикселя без альфа-канала."""
    return tuple(screen.get_at(pos))[:3]


def test_upward_spike_apex():
    """Остриё верхнего шипа находится посередине верхней стороны."""
    triangles = spike_triangles([0, 0, 1, 1], "up")
    assert triangles[0][2] == (0.5, 0.0)


def test_spike_triangles_rejects_incomplete_rectangle():
    """Прямоугольник без высоты отклоняется."""
    with pytest.raises(ValueError):
        spike_triangles([0, 0, 1], "up")


def test_draw_player_colors():
    """Живой и мёртвый игрок рисуются разными цветами."""
    screen = pygame.Surface((200, 200))
    player = Player(1, 1)
    draw_player(screen, player, 0)
    assert pixel(screen, (60, 60)) == PLAYER_COLOR
    player.alive = False
    draw_player(screen, player, 0)
    assert pixel(screen, (60, 60)) == DEAD_COLOR


def test_draw_player_rejects_non_finite_position():
    """Бесконечная координата игрока вызывает ValueError."""
    screen = pygame.Surface((200, 200))
    with pytest.raises(ValueError, match="Координаты игрока"):
        draw_player(screen, Player(float("inf"), 1), 0)


def test_draw_level_objects():
    """Блок и шип нарисованы, пустое место осталось фоном."""
    level = make_level(solids=[[1, 1, 2, 2]],
                       spikes=[{"rect": [4, 4, 1, 1], "dir": "up"}])
    screen = pygame.Surface((400, 300))
    draw_level(screen, level, 0)
    assert pixel(screen, (80, 80)) == SOLID_COLOR
    assert pixel(screen, (180, 190)) == SPIKE_COLOR
    assert pixel(screen, (300, 100)) == BG_COLOR


def test_draw_level_rejects_missing_height():
    """Карта без высоты вызывает ValueError при отрисовке."""
    level = make_level()
    del level["height"]
    screen = pygame.Surface((400, 300))
    with pytest.raises(ValueError, match="нужна высота уровня"):
        draw_level(screen, level, 0)


def test_draw_stats_panel():
    """Панель статистики закрывает игру своим фоном."""
    screen = pygame.Surface((1000, 640))
    screen.fill((0, 0, 0))
    draw_stats(screen, make_font(), ["Statistics"])
    assert pixel(screen, (260, 117)) == BG_COLOR
    assert pixel(screen, (10, 10)) == (0, 0, 0)


def test_draw_stats_rejects_non_text_line():
    """Число вместо надписи статистики вызывает TypeError."""
    screen = pygame.Surface((1000, 640))
    with pytest.raises(TypeError, match="должна быть строкой"):
        draw_stats(screen, make_font(), [67])


def test_run_game_returns_session_on_quit(monkeypatch):
    """Штатное закрытие окна возвращает результаты сессии."""
    def quit_events():
        return [pygame.event.Event(pygame.QUIT)]

    monkeypatch.setattr(pygame.event, "get", quit_events)
    stats = {"best": 55.0, "deaths": 0, "best_time": None}

    session = run_game(make_level(), stats)

    assert type(session) is Session
    assert session.best == 55.0
    assert not pygame.display.get_init()


def test_run_game_wraps_pygame_error(monkeypatch):
    """Ошибка pygame превращается в GameError."""
    def broken(size):
        raise pygame.error("нет дисплея")
    monkeypatch.setattr(game.pygame.display, "set_mode", broken)
    stats = {"best": 0.0, "deaths": 0, "best_time": None}
    with pytest.raises(GameError):
        run_game(make_level(), stats)
