from contextlib import AbstractAsyncContextManager
from pathlib import PurePath
from typing import Any
from urllib.parse import quote, urlencode

import aioboto3
from aiobotocore.config import AioConfig

from env_settings import S3Settings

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
    endpoint_url = str(settings.endpoint_url).rstrip("/")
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
        {key: value for key, value in optional_options.items() if value is not None},
    )

    return aioboto3.Session().client(
        "s3",
        endpoint_url=str(settings.endpoint_url),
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
