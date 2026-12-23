from datetime import datetime
from typing import Annotated

from pydantic import (
    AnyHttpUrl,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)
from pydantic.alias_generators import to_camel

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
    email: EmailStr = Field(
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
    html_code_url: AnyHttpUrl | None = Field(
        description="Ссылка для просмотра HTML-кода сайта",
        examples=[EXAMPLE_HTML_URL],
    )
    html_code_download_url: AnyHttpUrl | None = Field(
        description="Ссылка для скачивания HTML-кода сайта",
        examples=[EXAMPLE_DOWNLOAD_URL],
    )
    screenshot_url: AnyHttpUrl | None = Field(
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
