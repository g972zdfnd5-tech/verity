"""Тесты точки входа (без запуска окна) (Ясин)."""
import pytest

import main as entry
from main import build_parser, main
from verity.errors import GameError
from verity.session import Session
from verity.storage import load_stats

LEVEL = "levels/level_map.json"


def fake_runner(deaths, best, win_time=None):
    """Подменяет окно игры: сразу возвращает готовую сессию."""
    def run(level, stats):
        session = Session(level, stats["best"])
        session.deaths, session.best = deaths, best
        session.win_time = win_time
        return session
    return lambda: run


def args_for(save):
    """Аргументы командной строки с настоящим уровнем."""
    return ["--level-file", LEVEL, "--save-file", str(save)]


def test_parser_custom_paths():
    """Пути можно задать при запуске."""
    args = build_parser().parse_args(
        ["--level-file", "x.json", "--save-file", "y.json"])
    assert args.level_file == "x.json" and args.save_file == "y.json"


def test_parser_rejects_missing_path():
    """Парсер отклоняет параметр без значения."""
    with pytest.raises(SystemExit) as error:
        build_parser().parse_args(["--level-file"])
    assert error.value.code == 2


def test_bad_level_returns_one():
    """Нет файла уровня - код выхода 1, без трассировки."""
    assert main(["--level-file", "no/such.json"]) == 1


def test_bad_save_returns_one(tmp_path):
    """Повреждённый файл сохранения - код выхода 1."""
    save = tmp_path / "best.json"
    save.write_text("{vasya", encoding="utf-8")
    assert main(args_for(save)) == 1


def test_success_saves_stats(tmp_path, monkeypatch):
    """После игры смерти и прогресс попадают в файл."""
    save = tmp_path / "best.json"
    monkeypatch.setattr(entry, "load_game_runner",
                        fake_runner(2, 55.0, 41.5))
    assert main(args_for(save)) == 0
    assert load_stats(save) == {"best": 55.0, "deaths": 2,
                                "best_time": 41.5}


def test_stats_accumulate_between_runs(tmp_path, monkeypatch):
    """Смерти суммируются между запусками."""
    save = tmp_path / "best.json"
    monkeypatch.setattr(entry, "load_game_runner", fake_runner(2, 55.0))
    main(args_for(save))
    monkeypatch.setattr(entry, "load_game_runner", fake_runner(3, 20.0))
    main(args_for(save))
    assert load_stats(save)["deaths"] == 5
    assert load_stats(save)["best"] == 55.0


def test_game_error_returns_one(tmp_path, monkeypatch):
    """Ошибка окна - код выхода 1, без трассировки."""
    def broken():
        raise GameError("нет окна")
    monkeypatch.setattr(entry, "load_game_runner", broken)
    assert main(args_for(tmp_path / "best.json")) == 1
