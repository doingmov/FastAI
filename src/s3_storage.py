import argparse
import asyncio
from contextlib import AbstractAsyncContextManager
from pathlib import Path, PurePath
from typing import Any
from urllib.parse import quote, urlencode

import aioboto3
from aiobotocore.config import AioConfig

from env_settings import S3Settings, get_settings

HTML_KEY = "index.html"

CONTENT_TYPES = {
    ".html": "text/html",
    ".png": "image/png",
    ".jpeg": "image/jpeg",
    ".jpg": "image/jpeg",
    ".webp": "image/webp",
}

DEFAULT_CONTENT_TYPE = "application/octet-stream"


def get_screenshot_key(image_format: str) -> str:
    return f"index.{image_format}"


def get_content_type(key: str) -> str:
    suffix = PurePath(key).suffix.lower()
    return CONTENT_TYPES.get(suffix, DEFAULT_CONTENT_TYPE)


def get_public_url(
    settings: S3Settings,
    key: str,
    *,
    download: bool = False,
) -> str:
    endpoint_url = settings.endpoint_url.rstrip("/")
    url = f"{endpoint_url}/{settings.bucket_name}/{quote(key)}"
    if not download:
        return url
    query = urlencode(
        {"response-content-disposition": "attachment"},
        quote_via=quote,
    )
    return f"{url}?{query}"


def create_s3_client(
    settings: S3Settings,
) -> AbstractAsyncContextManager[Any]:
    config_options: dict[str, Any] = {
        "signature_version": "s3v4",
        "s3": {"addressing_style": "path"},
    }
    optional_options = {
        "connect_timeout": settings.connect_timeout,
        "read_timeout": settings.read_timeout,
        "max_pool_connections": settings.max_connections,
    }
    config_options.update(
        {k: v for k, v in optional_options.items() if v is not None},
    )
    return aioboto3.Session().client(
        "s3",
        endpoint_url=settings.endpoint_url,
        aws_access_key_id=settings.aws_access_key.get_secret_value(),
        aws_secret_access_key=settings.aws_secret_key.get_secret_value(),
        region_name=settings.region_name,
        config=AioConfig(**config_options),
    )


async def upload_object(
    client: Any,
    bucket: str,
    key: str,
    body: bytes,
) -> None:
    await client.put_object(
        Bucket=bucket,
        Key=key,
        Body=body,
        ContentType=get_content_type(key),
        ContentDisposition="inline",
        CacheControl="no-cache",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Загрузить файл в бакет S3")
    parser.add_argument("path", type=Path, help="Путь к файлу на диске")
    parser.add_argument(
        "--key",
        help="Имя файла в бакете (по умолчанию имя исходного файла)",
    )
    return parser.parse_args()


async def upload_file_from_cli() -> None:
    args = parse_args()
    if not args.path.exists():
        raise FileNotFoundError(f"Файл не найден: {args.path}")
    key = args.key or args.path.name
    settings = get_settings().s3
    body = args.path.read_bytes()
    async with create_s3_client(settings) as client:
        await upload_object(client, settings.bucket_name, key, body)
    print("Файл загружен. Откройте в браузере:")
    print(get_public_url(settings, key))
    print("Ссылка для скачивания:")
    print(get_public_url(settings, key, download=True))


if __name__ == "__main__":
    asyncio.run(upload_file_from_cli())
