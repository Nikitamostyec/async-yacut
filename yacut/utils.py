import random
import string
from sqlalchemy.exc import IntegrityError
from typing import Optional

from yacut import db
from yacut.models import URLMap


def generate_short_id(length=6):
    """Генерация случайного короткого идентификатора."""
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))


def get_unique_short_id():
    """Генерация уникального короткого идентификатора."""
    while True:
        short_id = generate_short_id()
        if not URLMap.query.filter_by(short=short_id).first():
            return short_id


def validate_custom_id(custom_id):
    """Проверка кастомного ID на валидность."""
    return validate_custom_id_for(custom_id, for_api=False)


def validate_custom_id_for(custom_id, *, for_api: bool):
    """Проверка кастомного ID на валидность.

    Разные интерфейсы (UI/API) требуют разных формулировок ошибок.
    """
    if not custom_id:
        return True, None

    if len(custom_id) > 16:
        if for_api:
            return False, 'Указано недопустимое имя для короткой ссылки'
        return False, 'Длина короткой ссылки не должна превышать 16 символов'

    if custom_id == 'files':
        return False, 'Предложенный вариант короткой ссылки уже существует.'

    existing = URLMap.query.filter_by(short=custom_id).first()
    if existing:
        return False, 'Предложенный вариант короткой ссылки уже существует.'

    allowed = set(string.ascii_letters + string.digits)
    if not all(c in allowed for c in custom_id):
        if for_api:
            return False, 'Указано недопустимое имя для короткой ссылки'
        return False, 'Используйте только латинские буквы и цифры'

    return True, None


def create_url_map(*, original: str, custom_id: Optional[str] | None = None,
                   is_file: bool = False,
                   yandex_url: Optional[str] | None = None,
                   validate_mode: Optional[str] = 'ui'):
    """Создаёт и сохраняет запись URLMap.

    validate_mode:
      - 'ui'  — сообщения под веб-формы
      - 'api' — сообщения под API-спецификацию
    """
    for_api = (validate_mode == 'api')

    if custom_id:
        valid, error = validate_custom_id_for(custom_id, for_api=for_api)
        if not valid:
            return None, error
        short = custom_id
    else:
        short = get_unique_short_id()

    url_map = URLMap(
        original=original,
        short=short,
        is_file=is_file,
        yandex_url=yandex_url
    )
    db.session.add(url_map)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        # Возможная гонка по short. Для автогенерации пробуем ещё раз,
        # для custom_id возвращаем ошибку "занято".
        if not custom_id:
            return create_url_map(
                original=original,
                custom_id=None,
                is_file=is_file,
                yandex_url=yandex_url,
                validate_mode=validate_mode
            )
        return None, 'Предложенный вариант короткой ссылки уже существует.'

    return url_map, None