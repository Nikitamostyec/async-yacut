from flask import Flask, render_template
from config import Config
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)

    # Регистрируем blueprints
    from yacut.views import main_bp
    from yacut.api_views import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')

    @app.errorhandler(404)
    def not_found(error):
        return render_template('base.html', error='Страница не найдена'), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template('base.html',
                               error='Внутренняя ошибка сервера'), 500
    return app


app = create_app()