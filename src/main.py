from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

import anyio
import httpx
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from html_page_generator import AsyncDeepseekClient, AsyncUnsplashClient

from api_routes import router
from env_settings import get_settings
from s3_storage import create_s3_client

SRC_DIR = Path(__file__).resolve().parent
BASE_DIR = SRC_DIR.parent
FRONTEND_DIR = BASE_DIR / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()

    async with (
        AsyncUnsplashClient.setup(
            settings.unsplash.api_key,
            timeout=settings.unsplash.timeout,
            limits=httpx.Limits(
                max_connections=settings.unsplash.max_connections,
            ),
        ),
        AsyncDeepseekClient.setup(
            settings.deepseek.api_key,
            str(settings.deepseek.base_url),
            settings.deepseek.model,
            timeout=settings.deepseek.timeout,
            limits=httpx.Limits(
                max_connections=settings.deepseek.max_connections,
            ),
        ),
        httpx.AsyncClient(
            base_url=str(settings.gotenberg.base_url),
            timeout=httpx.Timeout(
                connect=settings.gotenberg.timeout,
                read=settings.gotenberg.read_timeout,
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
        app.state.settings = settings
        app.state.s3_client = s3_client
        app.state.gotenberg_client = gotenberg_client
        app.state.task_group = task_group

        yield

        task_group.cancel_scope.cancel()


app = FastAPI(lifespan=lifespan)

app.include_router(router, prefix="/frontend-api")


@app.get("/")
async def index():
    return FileResponse(FRONTEND_DIR / "index.html")


app.mount("/", StaticFiles(directory=FRONTEND_DIR), name="frontend")
