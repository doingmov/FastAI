import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Annotated

import anyio
import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from html_page_generator import AsyncDeepseekClient, AsyncUnsplashClient
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel

from env_settings import Settings, get_settings
from s3_storage import (
    HTML_KEY,
    create_s3_client,
    get_public_url,
    get_screenshot_key,
)
from site_generation import SiteGenerationError, start_site_generation

SRC_DIR = Path(__file__).resolve().parent
BASE_DIR = SRC_DIR.parent
FRONTEND_DIR = BASE_DIR / "frontend"

MAX_TITLE_LENGTH = 100

EXAMPLE_HTML_URL = "http://127.0.0.1:9000/fastai/index.html"
EXAMPLE_DOWNLOAD_URL = f"{EXAMPLE_HTML_URL}?response-content-disposition=attachment"
EXAMPLE_SCREENSHOT_URL = "http://127.0.0.1:9000/fastai/index.png"
MOCK_DATETIME = datetime.fromisoformat("2025-06-15T18:29:56+00:00")
GENERATE_RESPONSE_EXAMPLE = (
    '<!DOCTYPE html>\n<html lang="ru">\n<head>\n'
    "    <title>Фан клуб Домино</title>\n</head>\n"
    "<body>\n    <h1>Фан клуб Домино</h1>\n</body>\n</html>"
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
        description="Идентификатор профиля",
        examples=["1"],
    )
    email: str = Field(
        description="E-mail пользователя",
        examples=["example@example.com"],
    )
    username: str = Field(
        description="Имя пользователя",
        examples=["user123"],
    )
    is_active: bool = Field(
        description="Статус активности профиля",
        examples=[True],
    )
    registered_at: datetime = Field(
        description="Дата и время регистрации профиля",
        examples=["2025-06-15T18:29:56+00:00"],
    )
    updated_at: datetime = Field(
        description="Дата и время последнего обновления профиля",
        examples=["2025-06-15T18:29:56+00:00"],
    )


class CreateSiteRequest(CamelModel):
    title: SiteTitle | None = Field(
        default=None,
        description="Название сайта",
        examples=["Фан клуб Домино"],
    )
    prompt: SitePrompt = Field(
        description="Описание сайта для генерации",
        examples=["Сайт любителей играть в домино"],
    )


class GenerateSiteRequest(CamelModel):
    prompt: SitePrompt = Field(
        description="Описание сайта для генерации",
        examples=["Сайт любителей играть в домино"],
    )


class Site(CamelModel):
    id: int = Field(description="Идентификатор сайта", examples=[1])
    title: SiteTitle = Field(
        description="Название сайта",
        examples=["Фан клуб Домино"],
    )
    prompt: SitePrompt = Field(
        description="Описание сайта для генерации",
        examples=["Сайт любителей играть в домино"],
    )
    html_code_url: str = Field(
        description="Ссылка для просмотра HTML-кода сайта",
        examples=[EXAMPLE_HTML_URL],
    )
    html_code_download_url: str = Field(
        description="Ссылка для скачивания HTML-кода сайта",
        examples=[EXAMPLE_DOWNLOAD_URL],
    )
    screenshot_url: str = Field(
        description="Ссылка на скриншот сайта",
        examples=[EXAMPLE_SCREENSHOT_URL],
    )
    created_at: datetime = Field(
        description="Дата и время создания сайта",
        examples=["2025-06-15T18:29:56+00:00"],
    )
    updated_at: datetime = Field(
        description="Дата и время последнего обновления сайта",
        examples=["2025-06-15T18:29:56+00:00"],
    )


class SitesList(CamelModel):
    sites: list[Site] = Field(description="Список сайтов пользователя")


class ErrorResponse(CamelModel):
    detail: str = Field(
        description="Описание ошибки",
        examples=["Site not found"],
    )


class StreamingTextResponse(StreamingResponse):
    media_type = "text/plain"


def build_mock_site(settings: Settings) -> Site:
    s3_settings = settings.s3
    screenshot_key = get_screenshot_key(settings.gotenberg.format)
    return Site(
        id=1,
        title="Фан клуб Домино",
        prompt="Сайт любителей играть в домино",
        html_code_url=get_public_url(s3_settings, HTML_KEY),
        html_code_download_url=get_public_url(
            s3_settings,
            HTML_KEY,
            download=True,
        ),
        screenshot_url=get_public_url(s3_settings, screenshot_key),
        created_at=MOCK_DATETIME,
        updated_at=MOCK_DATETIME,
    )


def httpx_options(settings: BaseModel) -> dict[str, object]:
    options: dict[str, object] = {}
    if settings.timeout is not None:
        options["timeout"] = settings.timeout
    if settings.max_connections is not None:
        options["limits"] = httpx.Limits(
            max_connections=settings.max_connections,
        )
    return options


api = FastAPI()


@api.get(
    "/users/me",
    response_model=UserProfile,
    tags=["Users"],
    summary="Получить данные профиля",
)
async def get_me() -> UserProfile:
    return UserProfile(
        profile_id="1",
        email="example@example.com",
        username="user123",
        is_active=True,
        registered_at=MOCK_DATETIME,
        updated_at=MOCK_DATETIME,
    )


@api.post(
    "/sites/create",
    response_model=Site,
    tags=["Sites"],
    summary="Создать сайт",
)
async def create_site(request: Request, payload: CreateSiteRequest) -> Site:
    return build_mock_site(request.app.state.settings)


@api.get(
    "/sites/my",
    response_model=SitesList,
    tags=["Sites"],
    summary="Получить список сайтов пользователя",
)
async def get_my_sites(request: Request) -> SitesList:
    return SitesList(sites=[build_mock_site(request.app.state.settings)])


@api.post(
    "/sites/{site_id}/generate",
    response_class=StreamingTextResponse,
    responses={
        200: {
            "description": "Successful Response",
            "content": {
                "text/plain": {
                    "schema": {"type": "string"},
                    "example": GENERATE_RESPONSE_EXAMPLE,
                },
            },
        },
        502: {"model": ErrorResponse, "description": "Ошибка сервиса ИИ"},
        504: {"model": ErrorResponse, "description": "Сервис ИИ не ответил"},
    },
    tags=["Sites"],
    summary="Сгенерировать HTML-код сайта",
    description="Код сайта будет транслироваться стримом по мере генерации.",
)
async def generate_site(
    request: Request,
    site_id: int,
    payload: GenerateSiteRequest | None = None,
):
    if payload is None:
        raise HTTPException(status_code=422, detail="Не указан prompt")

    state = request.app.state

    try:
        chunks = await start_site_generation(
            state.task_group,
            payload.prompt,
            debug=state.settings.debug,
            s3_client=state.s3_client,
            bucket=state.settings.s3.bucket_name,
            gotenberg_client=state.gotenberg_client,
            gotenberg_settings=state.settings.gotenberg,
        )
    except SiteGenerationError as error:
        status_code = 504 if error.is_timeout else 502
        raise HTTPException(
            status_code=status_code,
            detail=str(error),
        ) from error

    return StreamingTextResponse(chunks)


@api.get(
    "/sites/{site_id}",
    response_model=Site,
    responses={404: {"model": ErrorResponse, "description": "Сайт не найден"}},
    tags=["Sites"],
    summary="Получить данные сайта",
)
async def get_site(request: Request, site_id: int) -> Site:
    return build_mock_site(request.app.state.settings)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    settings = get_settings()
    print(settings.model_dump_json(indent=2), flush=True)

    async with (
        AsyncUnsplashClient.setup(
            settings.unsplash.api_key,
            **httpx_options(settings.unsplash),
        ),
        AsyncDeepseekClient.setup(
            settings.deepseek.api_key,
            settings.deepseek.base_url,
            settings.deepseek.model,
            **httpx_options(settings.deepseek),
        ),
        httpx.AsyncClient(
            base_url=settings.gotenberg.base_url,
            timeout=httpx.Timeout(
                connect=settings.gotenberg.timeout,
                read=30.0,
                write=settings.gotenberg.timeout,
                pool=settings.gotenberg.timeout,
            ),
            limits=httpx.Limits(
                max_connections=settings.gotenberg.max_connections,
            ),
        ) as gotenberg_client,
        create_s3_client(settings.s3) as s3_client,
        anyio.create_task_group() as task_group,
    ):
        for application in (app, api):
            application.state.settings = settings
            application.state.s3_client = s3_client
            application.state.gotenberg_client = gotenberg_client
            application.state.task_group = task_group

        yield

        task_group.cancel_scope.cancel()


app = FastAPI(lifespan=lifespan)
app.mount("/frontend-api", api)


@app.get("/")
async def index():
    return FileResponse(FRONTEND_DIR / "index.html")


app.mount("/", StaticFiles(directory=FRONTEND_DIR), name="frontend")
