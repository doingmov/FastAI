from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from api_schemas import (
    GENERATE_RESPONSE_EXAMPLE,
    MOCK_DATETIME,
    CreateSiteRequest,
    ErrorResponse,
    GenerateSiteRequest,
    Site,
    SitesList,
    UserProfile,
)
from env_settings import S3Settings
from s3_storage import HTML_KEY, get_public_url, get_screenshot_key
from site_generation import SiteGenerationError, start_site_generation

router = APIRouter()


class StreamingTextResponse(StreamingResponse):
    media_type = "text/plain"


def build_mock_site(
    s3_settings: S3Settings,
    screenshot_format: str,
) -> Site:
    screenshot_key = get_screenshot_key(screenshot_format)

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


@router.get(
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


@router.post(
    "/sites/create",
    response_model=Site,
    tags=["Sites"],
    summary="Создать сайт",
)
async def create_site(request: Request, payload: CreateSiteRequest) -> Site:
    return build_mock_site(request.app.state.settings)


@router.get(
    "/sites/my",
    response_model=SitesList,
    tags=["Sites"],
    summary="Получить список сайтов пользователя",
)
async def get_my_sites(request: Request) -> SitesList:
    return SitesList(sites=[build_mock_site(request.app.state.settings)])


@router.post(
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


@router.get(
    "/sites/{site_id}",
    response_model=Site,
    responses={404: {"model": ErrorResponse, "description": "Сайт не найден"}},
    tags=["Sites"],
    summary="Получить данные сайта",
)
async def get_site(request: Request, site_id: int) -> Site:
    return build_mock_site(request.app.state.settings)
