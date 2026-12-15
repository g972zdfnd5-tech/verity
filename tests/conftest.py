"""Настройки pytest: окно pygame не нужно, берём «пустые» драйверы.

Ответственный: Саша.

Файл сгенерирован ИИ.
"""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
