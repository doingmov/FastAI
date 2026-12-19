import logging
import math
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


class ChunkPublisher:
    def __init__(self, sender: MemoryObjectSendStream[StreamItem]) -> None:
        self._sender = sender
        self._client_connected = True

    def publish(self, item: StreamItem) -> None:
        if not self._client_connected:
            return
        try:
            self._sender.send_nowait(item)
        except (anyio.BrokenResourceError, anyio.ClosedResourceError):
            self._client_connected = False
            logger.info("Клиент отключился, генерация продолжается")


def echo(text: str, *, debug: bool) -> None:
    if debug:
        print(text, end="", flush=True)


async def generate_html(
    prompt: str,
    publisher: ChunkPublisher,
    *,
    debug: bool,
) -> str:
    generator = AsyncPageGenerator()

    async for token in generator.search_images(prompt):
        echo(token, debug=debug)

    async for chunk in generator.generate_html(prompt):
        echo(chunk, debug=debug)
        publisher.publish(chunk)

    echo("\n", debug=debug)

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
    debug: bool,
    s3_client: Any,
    bucket: str,
    gotenberg_client: httpx.AsyncClient,
    gotenberg_settings: GotenbergSettings,
) -> None:
    publisher = ChunkPublisher(sender)

    async with sender:
        try:
            html_code = await generate_html(
                prompt,
                publisher,
                debug=debug,
            )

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

            publisher.publish(
                SiteGenerationError(
                    message,
                    is_timeout=is_timeout,
                ),
            )

        else:
            logger.info("Генерация сайта завершена успешно")


async def receive_first_item(
    receiver: MemoryObjectReceiveStream[StreamItem],
) -> str:
    try:
        item = await receiver.receive()
    except anyio.EndOfStream:
        item = SiteGenerationError(
            "Генерация завершилась без результата",
        )
    except BaseException:
        receiver.close()
        raise

    if isinstance(item, Exception):
        receiver.close()
        raise item

    return item


async def stream_chunks(
    first_chunk: str,
    receiver: MemoryObjectReceiveStream[StreamItem],
) -> AsyncIterator[str]:
    with receiver:
        item: StreamItem = first_chunk

        while not isinstance(item, Exception):
            yield item

            try:
                item = await receiver.receive()
            except anyio.EndOfStream:
                return


async def start_site_generation(  # noqa: PLR0913
    task_group: TaskGroup,
    prompt: str,
    *,
    debug: bool,
    s3_client: Any,
    bucket: str,
    gotenberg_client: httpx.AsyncClient,
    gotenberg_settings: GotenbergSettings,
) -> AsyncIterator[str]:
    sender, receiver = anyio.create_memory_object_stream[StreamItem](
        max_buffer_size=math.inf,
    )

    task_group.start_soon(
        partial(
            run_generation,
            prompt,
            sender,
            debug=debug,
            s3_client=s3_client,
            bucket=bucket,
            gotenberg_client=gotenberg_client,
            gotenberg_settings=gotenberg_settings,
        ),
    )

    first_chunk = await receive_first_item(receiver)

    return stream_chunks(first_chunk, receiver)
