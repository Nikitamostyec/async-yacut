from flask import (Blueprint,
                   render_template,
                   redirect, request, flash, current_app)
from yacut.forms import URLForm, FileUploadForm
from yacut.models import URLMap
from yacut.utils import create_url_map, get_unique_short_id
from yacut.yandex_disk import run_async_upload


main_bp = Blueprint('main', __name__)


@main_bp.route('/', methods=['GET', 'POST'])
def index():
    form = URLForm()
    short_url = None

    if form.validate_on_submit():
        original = form.original_link.data
        custom_id = form.custom_id.data
        url_map, error = create_url_map(
            original=original,
            custom_id=custom_id or None,
            is_file=False,
            validate_mode='ui'
        )
        if error:
            flash(error, 'error')
            return render_template('index.html', form=form, short_url=None)

        short_url = request.url_root + url_map.short
    return render_template('index.html', form=form, short_url=short_url)


@main_bp.route('/files', methods=['GET', 'POST'])
def files_page():
    form = FileUploadForm()
    uploaded_files = []

    if form.validate_on_submit():
        files = request.files.getlist('files')

        if not files or files[0].filename == '':
            flash('Выберите файлы для загрузки', 'error')
            return render_template('files.html', form=form, uploaded_files=[])

        try:
            yandex_urls = run_async_upload(files,
                                           current_app._get_current_object())
        except Exception as e:
            flash(f'Ошибка загрузки на Яндекс.Диск: {str(e)}', 'error')
            return render_template('files.html', form=form, uploaded_files=[])

        for i, file in enumerate(files):
            if file.filename and yandex_urls[i]:
                # Для файлов short_id генерируется только сервисом (без custom_id).
                url_map, error = create_url_map(
                    original=yandex_urls[i],
                    custom_id=None,
                    is_file=True,
                    yandex_url=yandex_urls[i],
                    validate_mode='ui'
                )
                if error:
                    flash(error, 'error')
                    return render_template(
                        'files.html', form=form, uploaded_files=[]
                    )

                short_url = request.url_root + url_map.short
                uploaded_files.append({
                    'filename': file.filename,
                    'short_url': short_url
                })

    return render_template('files.html', form=form,
                           uploaded_files=uploaded_files)


@main_bp.route('/<short_id>')
def redirect_to_url(short_id):
    """Переадресация по короткой ссылке."""
    url_map = URLMap.query.filter_by(short=short_id).first_or_404()

    if url_map.is_file:
        download_url = url_map.original
        if '?' in download_url:
            download_url += '&force_download=true'
        else:
            download_url += '?force_download=true'
        return redirect(download_url)
    else:
        return redirect(url_map.original)