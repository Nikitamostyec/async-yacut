from datetime import datetime
import random
import string

from flask import url_for
from sqlalchemy.exc import IntegrityError
from typing import Optional

from yacut import db
from yacut.constants import (
    MAX_ORIGINAL_LENGTH, MAX_SHORT_LENGTH, MAX_YANDEX_URL_LENGTH,
    SHORT_ID_LENGTH, MAX_ATTEMPTS, FORBIDDEN_NAMES, ALLOWED_CHARS
)
from yacut.exceptions import ValidationError, GenerationError


class URLMap(db.Model):
    __tablename__ = 'url_map'

    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.String(MAX_ORIGINAL_LENGTH), nullable=False)
    short = db.Column(db.String(MAX_SHORT_LENGTH), unique=True,
                      nullable=False, index=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_file = db.Column(db.Boolean, default=False)
    yandex_url = db.Column(db.String(MAX_YANDEX_URL_LENGTH), nullable=True)

    def __repr__(self):
        return f'<URLMap {self.short} -> {self.original}>'

    def short_link(self) -> str:
        return url_for('main.redirect_to_url',
                       short_id=self.short, _external=True)

    def to_dict(self):
        return {'url': self.original, 'short_link': self.short_link()}

    @classmethod
    def get_by_short_id(cls, short_id: str):
        return cls.query.filter_by(short=short_id).first()

    @classmethod
    def get_by_short_id_or_404(cls, short_id: str):
        return cls.query.filter_by(short=short_id).first_or_404()

    @classmethod
    def _generate_short_id(cls, length: int = SHORT_ID_LENGTH) -> str:
        chars = string.ascii_letters + string.digits
        return ''.join(random.choice(chars) for _ in range(length))

    @classmethod
    def get_unique_short_id(cls) -> str:
        for _ in range(MAX_ATTEMPTS):
            short_id = cls._generate_short_id()
            if not cls.get_by_short_id(short_id):
                return short_id
        raise GenerationError('Не удалось сгенерировать уникальный ID')

    @classmethod
    def validate_custom_id(cls,
                           custom_id: Optional[str], *, for_api: bool) -> None:
        if not custom_id:
            return

        if len(custom_id) > MAX_SHORT_LENGTH:
            if for_api:
                raise ValidationError(
                    'Указано недопустимое имя для короткой ссылки')
            raise ValidationError(
                'Длина короткой ссылки не должна превышать 16 символов')

        if custom_id in FORBIDDEN_NAMES:
            raise ValidationError(
                'Предложенный вариант короткой ссылки уже существует.')

        allowed = set(ALLOWED_CHARS)
        if not all(c in allowed for c in custom_id):
            if for_api:
                raise ValidationError(
                    'Указано недопустимое имя для короткой ссылки')
            raise ValidationError(
                'Используйте только латинские буквы и цифры')

        if cls.get_by_short_id(custom_id):
            raise ValidationError(
                'Предложенный вариант короткой ссылки уже существует.')

    @classmethod
    def create(
        cls,
        *,
        original: str,
        custom_id: Optional[str] = None,
        is_file: bool = False,
        yandex_url: Optional[str] = None,
        for_api: bool = False,
    ) -> "URLMap":
        cls.validate_custom_id(custom_id, for_api=for_api)

        short = custom_id or cls.get_unique_short_id()

        url_map = cls(
            original=original,
            short=short,
            is_file=is_file,
            yandex_url=yandex_url,
        )
        db.session.add(url_map)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            # Возможная гонка по short. Для автогенерации пробуем ещё раз,
            # для custom_id возвращаем ошибку "занято".
            if custom_id:
                raise ValidationError(
                    'Предложенный вариант короткой ссылки уже существует.')
            return cls.create(
                original=original,
                custom_id=None,
                is_file=is_file,
                yandex_url=yandex_url,
                for_api=for_api,
            )

        return url_map
