import aiohttp
import asyncio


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
            if resp.status != 200:
                return None
            data = await resp.json()
            href = data.get('href')

            if not href:
                return None

            async with session.put(href, data=file_data) as upload_resp:
                if upload_resp.status == 201:
                    return await self.get_public_link(session, filename)
                return None

    async def get_public_link(self, session, filename):
        """Создание публичной ссылки на файл."""
        publish_url = f'{self.BASE_URL}/resources/publish'
        params = {'path': f'/yacut/{filename}'}

        async with session.put(publish_url,
                               headers=self.headers, params=params) as resp:
            if resp.status == 200:
                info_url = f'{self.BASE_URL}/resources'
                params_info = {'path': f'/yacut/{filename}'}
                async with session.get(info_url, headers=self.headers,
                                       params=params_info) as info_resp:
                    if info_resp.status == 200:
                        data = await info_resp.json()
                        return data.get('public_url')
            return None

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
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    uploader = YandexDiskUploader(app.config['DISK_TOKEN'])
    return loop.run_until_complete(uploader.upload_files_async(files))