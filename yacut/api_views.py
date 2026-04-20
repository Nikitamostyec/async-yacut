from flask import Blueprint, request, jsonify, url_for, current_app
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
        return api_error('Запрос должен быть в формате JSON', 400)
    # В случае пустого body с content-type application/json Flask может выбросить
    # BadRequest при парсинге. Для контрактных ошибок возвращаем JSON-ответ сами.
    data = request.get_json(silent=True)

    if not data:
        return api_error('Отсутствует тело запроса', 400)

    original = data.get('url')
    if not original:
        return api_error('"url" является обязательным полем!', 400)

    custom_id = data.get('custom_id')
    if custom_id:
        valid, error = validate_custom_id_for(custom_id, for_api=True)
        if not valid:
            return api_error(error, 400)

    url_map, error = create_url_map(
        original=original,
        custom_id=custom_id or None,
        is_file=False,
        validate_mode='api'
    )
    if error:
        return api_error(error, 400)

    return jsonify({
        'url': original,
        'short_link': request.url_root + url_map.short
    }), 201


@api_bp.route('/id/<short_id>/', methods=['GET'])
def get_original_link(short_id):
    """
    GET /api/id/<short_id>/.

    Получение оригинальной ссылки по короткому ID
    """
    url_map = URLMap.query.filter_by(short=short_id).first()

    if not url_map:
        return jsonify({'message': 'Указанный id не найден'}), 404

    return jsonify({'url': url_map.original}), 200