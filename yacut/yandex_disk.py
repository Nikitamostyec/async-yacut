import aiohttp
import asyncio
from http import HTTPStatus


class YandexDiskUploader:
    """Асинхронный загрузчик файлов на Яндекс.Диск."""

    BASE_URL = 'https://cloud-api.yandex.net/v1/disk'

    def __init__(self, token):
        self.token = token
        self.headers = {'Authorization': f'OAuth {token}'}

    async def upload_file(self, session, file_data, filename):
        """Загрузка одного файла на Яндекс.Диск."""
        upload_url = f'{self.BASE_URL}/resources/upload'
        params = {'path': f'/yacut/{filename}', 'overwrite': 'true'}

        async with session.get(upload_url,
                               headers=self.headers, params=params) as resp:
            if resp.status != HTTPStatus.OK:
                return None
            data = await resp.json()
            href = data.get('href')

            if not href:
                return None

            async with session.put(href, data=file_data) as upload_resp:
                if upload_resp.status == HTTPStatus.CREATED:
                    return await self.get_download_link(session, filename)
                return None

    async def get_download_link(self, session, filename):
        """Получение прямой ссылки для скачивания файла."""
        download_url = f'{self.BASE_URL}/resources/download'
        params = {'path': f'/yacut/{filename}'}

        async with session.get(download_url,
                               headers=self.headers, params=params) as resp:
            if resp.status != HTTPStatus.OK:
                return None
            data = await resp.json()
            return data.get('href')

    async def upload_files_async(self, files):
        """Асинхронная загрузка нескольких файлов."""
        async with aiohttp.ClientSession() as session:
            tasks = []
            for file_storage in files:
                filename = file_storage.filename
                file_data = file_storage.read()
                tasks.append(self.upload_file(session, file_data, filename))

            results = await asyncio.gather(*tasks)
            return results


def run_async_upload(files, app):
    """Запуск асинхронной загрузки из синхронного кода Flask."""
    uploader = YandexDiskUploader(app.config['DISK_TOKEN'])
    # Здесь мы в синхронном обработчике Flask, активного event loop нет.
    # asyncio.run корректно создаёт и закрывает loop, избегая утечек ресурсов.
    return asyncio.run(uploader.upload_files_async(files))
