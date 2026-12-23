import logging
from collections.abc import AsyncIterator
from functools import partial
from typing import Any

import anyio
import httpx
from anyio.abc import TaskGroup
from anyio.streams.memory import (
    MemoryObjectReceiveStream,
    MemoryObjectSendStream,
)
from html_page_generator import AsyncPageGenerator, PageGeneratorError

from env_settings import GotenbergSettings
from s3_storage import HTML_KEY, get_screenshot_key, upload_object

logger = logging.getLogger("uvicorn.error")

StreamItem = str | Exception


class SiteGenerationError(Exception):
    def __init__(self, message: str, *, is_timeout: bool = False) -> None:
        super().__init__(message)
        self.is_timeout = is_timeout


def is_timeout_error(error: BaseException | None) -> bool:
    while error is not None:
        if isinstance(error, httpx.TimeoutException | TimeoutError):
            return True
        error = error.__cause__ or error.__context__
    return False


async def send_chunk(
    sender: MemoryObjectSendStream[StreamItem],
    item: StreamItem,
) -> bool:
    try:
        await sender.send(item)
    except (anyio.BrokenResourceError, anyio.ClosedResourceError):
        return False

    return True


async def generate_html(
    prompt: str,
    sender: MemoryObjectSendStream[StreamItem],
) -> str:
    generator = AsyncPageGenerator()

    async for _ in generator.search_images(prompt):
        pass

    client_connected = True

    async for chunk in generator.generate_html(prompt):
        if client_connected:
            client_connected = await send_chunk(sender, chunk)

    html_code = generator.html_page.html_code

    if not html_code.strip():
        raise PageGeneratorError("Нейросеть вернула пустой ответ")

    return html_code


async def generate_screenshot(
    html_code: str,
    gotenberg_client: httpx.AsyncClient,
    settings: GotenbergSettings,
) -> bytes:
    response = await gotenberg_client.post(
        "/forms/chromium/screenshot/html",
        files={
            "files": (
                "index.html",
                html_code.encode("utf-8"),
                "text/html",
            ),
        },
        data={
            "width": str(settings.width),
            "format": settings.format,
            "waitDelay": f"{settings.wait_delay}s",
        },
    )
    response.raise_for_status()

    return response.content


async def run_generation(  # noqa: PLR0913
    prompt: str,
    sender: MemoryObjectSendStream[StreamItem],
    *,
    s3_client: Any,
    bucket: str,
    gotenberg_client: httpx.AsyncClient,
    gotenberg_settings: GotenbergSettings,
) -> None:
    async with sender:
        try:
            html_code = await generate_html(prompt, sender)

            with anyio.CancelScope(shield=True):
                await upload_object(
                    s3_client,
                    bucket,
                    HTML_KEY,
                    html_code.encode("utf-8"),
                )
                logger.info(
                    "HTML загружен в бакет: %s/%s",
                    bucket,
                    HTML_KEY,
                )

                screenshot = await generate_screenshot(
                    html_code,
                    gotenberg_client,
                    gotenberg_settings,
                )

                screenshot_key = get_screenshot_key(gotenberg_settings.format)
                await upload_object(s3_client, bucket, screenshot_key, screenshot)

                logger.info(
                    "Скриншот загружен в бакет: %s/%s",
                    bucket,
                    screenshot_key,
                )

        except Exception as error:
            logger.exception("Не удалось сгенерировать сайт")

            is_timeout = is_timeout_error(error)
            message = "Сервис ИИ не ответил вовремя" if is_timeout else "Не удалось сгенерировать сайт"

            await send_chunk(
                sender,
                SiteGenerationError(
                    message,
                    is_timeout=is_timeout,
                ),
            )

        else:
            logger.info("Генерация сайта завершена успешно")


async def stream_chunks(
    first_chunk: str,
    receiver: MemoryObjectReceiveStream[StreamItem],
) -> AsyncIterator[str]:
    try:
        yield first_chunk

        async with receiver:
            async for item in receiver:
                if isinstance(item, Exception):
                    raise item

                yield item
    finally:
        receiver.close()


async def start_site_generation(  # noqa: PLR0913
    task_group: TaskGroup,
    prompt: str,
    *,
    s3_client: Any,
    bucket: str,
    gotenberg_client: httpx.AsyncClient,
    gotenberg_settings: GotenbergSettings,
) -> AsyncIterator[str]:
    sender, receiver = anyio.create_memory_object_stream[StreamItem](
        max_buffer_size=10,
    )

    task_group.start_soon(
        partial(
            run_generation,
            prompt,
            sender,
            s3_client=s3_client,
            bucket=bucket,
            gotenberg_client=gotenberg_client,
            gotenberg_settings=gotenberg_settings,
        ),
    )

    try:
        first_item = await receiver.receive()
    except anyio.EndOfStream:
        receiver.close()
        raise SiteGenerationError(
            "Генерация завершилась без результата",
        ) from None
    except BaseException:
        receiver.close()
        raise

    if isinstance(first_item, Exception):
        receiver.close()
        raise first_item

    return stream_chunks(first_item, receiver)
