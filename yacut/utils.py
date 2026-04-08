import random
import string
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
    if not custom_id:
        return True, None

    if len(custom_id) > 16:
        return False, 'Длина короткой ссылки не должна превышать 16 символов'

    if custom_id == 'files':
        return False, 'Предложенный вариант короткой ссылки уже существует'

    existing = URLMap.query.filter_by(short=custom_id).first()
    if existing:
        return False, 'Предложенный вариант короткой ссылки уже существует'

    allowed = set(string.ascii_letters + string.digits)
    if not all(c in allowed for c in custom_id):
        return False, 'Используйте только латинские буквы и цифры'

    return True, None