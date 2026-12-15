"""Тесты загрузки уровня (Даша)."""
import pytest

from verity.errors import InvalidLevelError
from verity.level import (is_finished, load_level, progress_percent,
                          validate_level)

LEVEL = "levels/level_map.json"


def test_load_real_level():
    """Настоящий уровень загружается."""
    level = load_level(LEVEL)
    assert level["height"] == 16.0
    assert level["solids"] and level["spikes"]


def test_missing_file():
    """Отсутствующий файл карты приводит к InvalidLevelError."""
    with pytest.raises(InvalidLevelError):
        load_level("no/such/file.json")


def test_progress_middle():
    """Половина пути - 50 процентов."""
    assert progress_percent(5, 10) == 50


def test_progress_bad_length():
    """Нулевая длина - ошибка."""
    with pytest.raises(ValueError):
        progress_percent(1, 0)


def test_is_finished():
    """Финиш засчитывается на линии и после её пересечения."""
    assert not is_finished(9.9, 10)
    assert is_finished(10, 10)
    assert is_finished(10.1, 10)


def test_validate_good_level():
    """Верный уровень проходит проверку."""
    level = {
        "length": 10,
        "height": 5,
        "start": {"x": 0, "y": 4},
        "finish": {"x": 9},
        "solids": [[1, 1, 2, 1]],
        "spikes": [{"rect": [4, 4, 1, 1], "dir": "up"}],
    }
    validate_level(level)


def test_validate_not_a_dict():
    """Список вместо словаря карты приводит к InvalidLevelError."""
    with pytest.raises(InvalidLevelError):
        validate_level([1, 2, 3])
