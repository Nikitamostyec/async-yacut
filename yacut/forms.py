from flask_wtf import FlaskForm
from wtforms import StringField, FileField, SubmitField
from wtforms.validators import DataRequired, URL, Optional, Length
from wtforms.validators import ValidationError
from yacut.utils import validate_custom_id


class URLForm(FlaskForm):
    original_link = StringField(
        'Длинная ссылка',
        validators=[DataRequired(message='Обязательное поле'),
                    URL(message='Некорректный URL')]
    )
    custom_id = StringField(
        'Ваш вариант короткой ссылки',
        validators=[Optional(), Length(max=16, message='Не более 16 символов')]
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