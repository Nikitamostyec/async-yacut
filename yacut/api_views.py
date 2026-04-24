from flask import Blueprint, request, jsonify
from http import HTTPStatus

from yacut.models import URLMap
from yacut.utils import create_url_map, validate_custom_id_for

api_bp = Blueprint('api', __name__)


def api_error(message, status_code):
    return jsonify({'message': message}), status_code


@api_bp.route('/id/', methods=['POST'])
def create_short_link():
    """
    POST /api/id/.

    Создание короткой ссылки
    """
    if not request.is_json:
        return api_error('Запрос должен быть в формате JSON',
                         HTTPStatus.BAD_REQUEST)

    data = request.get_json(silent=True)

    if not data:
        return api_error('Отсутствует тело запроса',
                         HTTPStatus.BAD_REQUEST)

    original = data.get('url')
    if not original:
        return api_error('"url" является обязательным полем!',
                         HTTPStatus.BAD_REQUEST)

    custom_id = data.get('custom_id')

    try:
        url_map, error = create_url_map(
            original=original,
            custom_id=custom_id or None,
            is_file=False,
            validate_mode='api'
        )
        if error:
            return api_error(error, HTTPStatus.BAD_REQUEST)

    except Exception as e:
        return api_error(f'Внутренняя ошибка сервера: {str(e)}',
                         HTTPStatus.INTERNAL_SERVER_ERROR)

    return jsonify(url_map.to_dict(base_url=request.url_root)), 201


@api_bp.route('/id/<short_id>/', methods=['GET'])
def get_original_link(short_id):
    """
    GET /api/id/<short_id>/.

    Получение оригинальной ссылки по короткому ID
    """
    url_map = URLMap.get_by_short_id(short_id)

    if not url_map:
        return jsonify({'message': 'Указанный id не найден'}), 404

    return jsonify({'url': url_map.original}), 200
