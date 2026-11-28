from datetime import datetime
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / 'frontend'


class UserProfile(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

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


api = FastAPI()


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
        registered_at=datetime.fromisoformat('2025-06-15T18:29:56+00:00'),
        updated_at=datetime.fromisoformat('2025-06-15T18:29:56+00:00'),
    )


app = FastAPI()
app.mount('/frontend-api', api)


@app.get('/')
async def index():
    return FileResponse(FRONTEND_DIR / 'index.html')


app.mount('/', StaticFiles(directory=FRONTEND_DIR), name='frontend')
