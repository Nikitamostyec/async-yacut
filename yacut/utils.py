"""Вспомогательные утилиты проекта.

Критичная бизнес-логика создания/валидации коротких ссылок вынесена
в модель `URLMap` (см. `yacut/models.py`).
"""

from __future__ import annotations

from yacut.exceptions import ValidationError
from yacut.models import URLMap


def validate_custom_id(custom_id):
    """Проверка кастомного ID на валидность (для веб-форм)."""
    return validate_custom_id_for(custom_id, for_api=False)


def validate_custom_id_for(custom_id, *, for_api: bool):
    """Проверка кастомного ID на валидность.

    Возвращает (bool, message|None) для обратной совместимости с формами/API.
    Внутри использует валидацию модели, которая поднимает `ValidationError`.
    """
    try:
        URLMap.validate_custom_id(custom_id, for_api=for_api)
    except ValidationError as e:
        return False, str(e)
    return True, None
