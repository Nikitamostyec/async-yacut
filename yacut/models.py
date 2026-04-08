from yacut import db
from datetime import datetime


class URLMap(db.Model):
    __tablename__ = 'url_map'

    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.String(2048), nullable=False)
    short = db.Column(db.String(16), unique=True, nullable=False, index=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_file = db.Column(db.Boolean, default=False)
    yandex_url = db.Column(db.String(512), nullable=True)

    def __repr__(self):
        return f'<URLMap {self.short} -> {self.original}>'