"""Тесты сохранения статистики (Даша)."""
import pytest

from verity.errors import SaveFileError
from verity.storage import (default_stats, load_stats, merge_stats,
                            normalize_stats, save_stats)

STATS = {"best": 30.0, "deaths": 2, "best_time": 50.0}


def test_save_and_load(tmp_path):
    """Записанная статистика читается обратно."""
    path = tmp_path / "best.json"
    stats = {"best": 42.5, "deaths": 3, "best_time": 38.25}
    save_stats(path, stats)
    assert load_stats(path) == stats


def test_broken_json(tmp_path):
    """Повреждённый JSON вызывает SaveFileError."""
    path = tmp_path / "best.json"
    path.write_text("{broken", encoding="utf-8")
    with pytest.raises(SaveFileError):
        load_stats(path)


def test_save_creates_folder(tmp_path):
    """Недостающие папки создаются."""
    path = tmp_path / "a" / "b" / "best.json"
    save_stats(path, STATS)
    assert path.exists()


def test_save_to_directory_fails(tmp_path):
    """Запись в папку вместо файла - исключение."""
    with pytest.raises(SaveFileError):
        save_stats(tmp_path, STATS)


def test_normalize_converts_types():
    """Числа приводятся к float, смерти остаются целыми."""
    stats = {"best": 5, "deaths": 2, "best_time": 40}
    result = normalize_stats(stats)
    assert result == {"best": 5.0, "deaths": 2, "best_time": 40.0}
    assert type(result["best"]) is float


def test_normalize_not_a_stats_object():
    """Статистика должна быть словарём."""
    with pytest.raises(SaveFileError):
        normalize_stats([])


def test_merge_improves_everything():
    """Прогресс, время растут/падают, смерти суммируются."""
    merged = merge_stats(STATS, 45.0, 3, 40.0)
    assert merged == {"best": 45.0, "deaths": 5, "best_time": 40.0}


def test_merge_bad_stats():
    """Неверная накопленная статистика - исключение."""
    with pytest.raises(SaveFileError):
        merge_stats({**STATS, "best": 500}, 1.0, 0)
