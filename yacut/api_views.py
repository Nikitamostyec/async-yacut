from flask import Blueprint, request, jsonify, url_for
from yacut import db
from yacut.models import URLMap
from yacut.utils import get_unique_short_id, validate_custom_id

api_bp = Blueprint('api', __name__)


@api_bp.route('/id/', methods=['POST'])
def create_short_link():
    """
    POST /api/id/.

    Создание короткой ссылки
    """
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Отсутствует тело запроса'}), 400

    # Проверяем наличие оригинальной ссылки
    original = data.get('url')
    if not original:
        return jsonify({'error': '"url" является обязательным полем'}), 400

    custom_id = data.get('custom_id')

    if custom_id:
        valid, error = validate_custom_id(custom_id)
        if not valid:
            return jsonify({'error': error}), 400
        # Проверяем, не существует ли уже
        existing = URLMap.query.filter_by(short=custom_id).first()
        if existing:
            return jsonify(
                {
                    'error': 'Предложенный вариант короткой ссылки уже есть'
                }), 400

        short = custom_id
    else:
        # Генерируем уникальный ID
        short = get_unique_short_id()

    url_map = URLMap(original=original, short=short, is_file=False)
    db.session.add(url_map)
    db.session.commit()

    return jsonify({
        'short_link': request.url_root + short,
        'short_id': short,
        'original_link': original
    }), 201


@api_bp.route('/id/<short_id>/', methods=['GET'])
def get_original_link(short_id):
    """
    GET /api/id/<short_id>/.

    Получение оригинальной ссылки по короткому ID.
    """
    url_map = URLMap.query.filter_by(short=short_id).first()

    if not url_map:
        return jsonify({'error': 'Короткая ссылка не найдена'}), 404

    return jsonify({
        'original_link': url_map.original,
        'short_id': short_id
    }), 200