Ниже — пример README.md для вашего проекта (микро‑сервис сокращения ссылок + загрузка файлов на Яндекс.Диск).
Подставьте реальные названия, адреса и токены.

# Yacut – сервис коротких ссылок

Yacut позволяет:
- сокращать длинные URL в короткие (например, `yacut.ru/abc123`);
- загружать файлы на Яндекс.Диск и получать короткую ссылку на скачивание;
- работать через веб‑интерфейс или REST API.

## Технологии

- Python 3.12
- Flask
- SQLAlchemy + SQLite / PostgreSQL
- Яндекс.Диск REST API
- HTML + Bootstrap (шаблоны)

## Установка и запуск

### 1. Клонировать репозиторий

bash
git clone https://github.com/ваш-логин/yacut.git
cd yacut

2. Создать виртуальное окружение

bash
python -m venv venv
source venv/bin/activate      # Linux / macOS
venv\Scripts\activate         # Windows

3. Установить зависимости

bash
pip install -r requirements.txt

4. Настроить переменные окружения

Создайте файл .env в корне проекта:

env
SECRET_KEY=ваш-секретный-ключ
DATABASE_URI=sqlite:///yacut.db          # или PostgreSQL
DISK_TOKEN=яндекс-полигон-токен

Как получить DISK_TOKEN – см. ниже.

5. Инициализировать базу данных

bash
flask shell
>>> from yacut import db
>>> db.create_all()
>>> exit()

6. Запустить приложение

bash
flask run

Сервис будет доступен по адресу: http://127.0.0.1:5000

Как получить токен Яндекс.Диска

1. Перейдите на Яндекс.Полигон.
2. Нажмите «Получить токен».
3. Скопируйте полученный токен и вставьте в .env DISK_TOKEN.

## API

### Создать короткую ссылку

http
POST /api/id/
Content-Type: application/json

{
  "url": "https://example.com/very/long/url",
  "custom_id": "mylink"   (опционально)
}

Ответ (201):

json
{
  "url": "https://example.com/very/long/url",
  "short_link": "http://localhost:5000/mylink"
}

Получить оригинальный URL

http
GET /api/id/mylink

Ответ (200):

json
{
  "url": "https://example.com/very/long/url"
}

### Структура проекта

yacut/
├── templates/          # HTML-шаблоны
├── static/             # CSS / JS
├── yacut/
│   ├── init.py     # create_app()
│   ├── models.py       # URLMap
│   ├── api.py          # REST API
│   ├── views.py        # веб‑интерфейс
│   ├── forms.py        # WTForms
│   ├── utils.py        # генерация short_id, валидация
│   ├── yandex_disk.py  # асинхронная загрузка файлов
│   ├── exceptions.py   # ValidationError, GenerationError
│   └── config.py       # Config class
├── tests/              # pytest
├── requirements.txt
└── .env

### Автор

Nikita Mostynets / Яндекс.Практикум