"""Собственные исключения проекта (Даша)."""


class InvalidLevelError(Exception):
    """Ошибка чтения файла, разбора JSON или проверки данных карты."""


class SaveFileError(Exception):
    """Файл сохранения не читается или не записывается."""


class GameError(Exception):
    """Не удалось запустить окно игры или pygame."""
