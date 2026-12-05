import asyncio
from collections.abc import AsyncIterator
from datetime import datetime
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel

SRC_DIR = Path(__file__).resolve().parent
BASE_DIR = SRC_DIR.parent
FRONTEND_DIR = BASE_DIR / 'frontend'
SITE_STUB_PATH = SRC_DIR / 'site_stub.html'

MAX_TITLE_LENGTH = 100
STREAM_CHUNK_SIZE = 200
STREAM_CHUNK_DELAY = 0.1

MOCK_API_URL = 'http://127.0.0.1:8000/frontend-api'
MOCK_SITE_URL = f'{MOCK_API_URL}/media/index.html'
MOCK_DOWNLOAD_URL = f'{MOCK_API_URL}/media/download/index.html'
MOCK_SCREENSHOT_URL = (
    'https://www.google.com/images/branding/googlelogo/'
    '2x/googlelogo_color_272x92dp.png'
)
MOCK_DATETIME = datetime.fromisoformat('2025-06-15T18:29:56+00:00')
GENERATE_RESPONSE_EXAMPLE = (
    '<!DOCTYPE html>\n<html lang="ru">\n<head>\n'
    '    <title>Фан клуб Домино</title>\n</head>\n'
    '<body>\n    <h1>Фан клуб Домино</h1>\n</body>\n</html>'
)


SiteTitle = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=MAX_TITLE_LENGTH,
    ),
]

SitePrompt = Annotated[str, StringConstraints(min_length=1)]


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class UserProfile(CamelModel):
    profile_id: str = Field(
        description='Идентификатор профиля',
        examples=['1'],
    )
    email: str = Field(
        description='E-mail пользователя',
        examples=['example@example.com'],
    )
    username: str = Field(
        description='Имя пользователя',
        examples=['user123'],
    )
    is_active: bool = Field(
        description='Статус активности профиля',
        examples=[True],
    )
    registered_at: datetime = Field(
        description='Дата и время регистрации',
        examples=['2025-06-15T18:29:56+00:00'],
    )
    updated_at: datetime = Field(
        description='Дата и время последнего обновления профиля',
        examples=['2025-06-15T18:29:56+00:00'],
    )


class CreateSiteRequest(CamelModel):
    title: SiteTitle | None = Field(
        default=None,
        description='Название сайта',
        examples=['Фан клуб Домино'],
    )
    prompt: SitePrompt = Field(
        description='Описание сайта для генерации',
        examples=['Сайт любителей играть в домино'],
    )


class GenerateSiteRequest(CamelModel):
    prompt: SitePrompt = Field(
        description='Описание сайта для генерации',
        examples=['Сайт любителей играть в домино'],
    )


class Site(CamelModel):
    id: int = Field(description='Идентификатор сайта', examples=[1])
    title: SiteTitle = Field(
        description='Название сайта',
        examples=['Фан клуб Домино'],
    )
    prompt: SitePrompt = Field(
        description='Описание сайта для генерации',
        examples=['Сайт любителей играть в домино'],
    )
    html_code_url: str = Field(
        description='Ссылка для просмотра HTML-кода сайта',
        examples=[MOCK_SITE_URL],
    )
    html_code_download_url: str = Field(
        description='Ссылка для скачивания HTML-кода сайта',
        examples=[MOCK_DOWNLOAD_URL],
    )
    screenshot_url: str = Field(
        description='Ссылка на скриншот сайта',
        examples=[MOCK_SCREENSHOT_URL],
    )
    created_at: datetime = Field(
        description='Дата и время создания сайта',
        examples=['2025-06-15T18:29:56+00:00'],
    )
    updated_at: datetime = Field(
        description='Дата и время последнего обновления сайта',
        examples=['2025-06-15T18:29:56+00:00'],
    )


class SitesList(CamelModel):
    sites: list[Site] = Field(description='Список сайтов пользователя')


class ErrorResponse(CamelModel):
    detail: str = Field(
        description='Описание ошибки',
        examples=['Site not found'],
    )


class StreamingTextResponse(StreamingResponse):
    media_type = 'text/plain'


MOCK_SITE = Site(
    id=1,
    title='Фан клуб Домино',
    prompt='Сайт любителей играть в домино',
    html_code_url=MOCK_SITE_URL,
    html_code_download_url=MOCK_DOWNLOAD_URL,
    screenshot_url=MOCK_SCREENSHOT_URL,
    created_at=MOCK_DATETIME,
    updated_at=MOCK_DATETIME,
)


async def stream_site_html() -> AsyncIterator[str]:
    html = SITE_STUB_PATH.read_text(encoding='utf-8')
    for start in range(0, len(html), STREAM_CHUNK_SIZE):
        yield html[start:start + STREAM_CHUNK_SIZE]
        await asyncio.sleep(STREAM_CHUNK_DELAY)


api = FastAPI()


@api.get('/media/index.html', include_in_schema=False)
async def media_site_page() -> FileResponse:
    return FileResponse(SITE_STUB_PATH, media_type='text/html')


@api.get('/media/download/index.html', include_in_schema=False)
async def media_site_download() -> FileResponse:
    return FileResponse(
        SITE_STUB_PATH,
        media_type='text/html',
        filename='index.html',
    )


@api.get(
    '/users/me',
    response_model=UserProfile,
    tags=['Users'],
    summary='Получить данные профиля',
)
async def get_me() -> UserProfile:
    return UserProfile(
        profile_id='1',
        email='example@example.com',
        username='user123',
        is_active=True,
        registered_at=MOCK_DATETIME,
        updated_at=MOCK_DATETIME,
    )


@api.post(
    '/sites/create',
    response_model=Site,
    tags=['Sites'],
    summary='Создать сайт',
)
async def create_site(payload: CreateSiteRequest) -> Site:
    return MOCK_SITE


@api.get(
    '/sites/my',
    response_model=SitesList,
    tags=['Sites'],
    summary='Получить список сайтов пользователя',
)
async def get_my_sites() -> SitesList:
    return SitesList(sites=[MOCK_SITE])


@api.post(
    '/sites/{site_id}/generate',
    response_class=StreamingTextResponse,
    responses={
        200: {
            'description': 'Successful Response',
            'content': {
                'text/plain': {
                    'schema': {'type': 'string'},
                    'example': GENERATE_RESPONSE_EXAMPLE,
                },
            },
        },
    },
    tags=['Sites'],
    summary='Сгенерировать HTML-код сайта',
    description='Код сайта будет транслироваться стримом по мере генерации.',
)
async def generate_site(
    site_id: int,
    payload: GenerateSiteRequest | None = None,
):
    return StreamingTextResponse(stream_site_html())


@api.get(
    '/sites/{site_id}',
    response_model=Site,
    responses={404: {'model': ErrorResponse, 'description': 'Сайт не найден'}},
    tags=['Sites'],
    summary='Получить данные сайта',
)
async def get_site(site_id: int) -> Site:
    return MOCK_SITE


app = FastAPI()
app.mount('/frontend-api', api)


@app.get('/')
async def index():
    return FileResponse(FRONTEND_DIR / 'index.html')


app.mount('/', StaticFiles(directory=FRONTEND_DIR), name='frontend')
