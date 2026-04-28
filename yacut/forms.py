from flask_wtf import FlaskForm
from wtforms import StringField, FileField, SubmitField
from wtforms.validators import DataRequired, URL, Optional, Length
from wtforms.validators import ValidationError

from yacut.utils import validate_custom_id
from yacut.constants import MAX_ORIGINAL_LENGTH, MAX_SHORT_LENGTH


class URLForm(FlaskForm):
    original_link = StringField(
        'Длинная ссылка',
        validators=[DataRequired(message='Обязательное поле'),
                    URL(message='Некорректный URL'),
                    Length(max=MAX_ORIGINAL_LENGTH,
                           message=f'Не более {MAX_ORIGINAL_LENGTH} символов')]
    )
    custom_id = StringField(
        'Ваш вариант короткой ссылки',
        validators=[Optional(),
                    Length(max=MAX_SHORT_LENGTH,
                           message=f'Не более {MAX_SHORT_LENGTH} символов')]
    )
    submit = SubmitField('Создать')

    def validate_custom_id(self, field):
        if field.data:
            valid, error = validate_custom_id(field.data)
            if not valid:
                raise ValidationError(error)


class FileUploadForm(FlaskForm):
    files = FileField('Файлы',
                      validators=[DataRequired(message='Выберите файлы')])
    submit = SubmitField('Загрузить')
