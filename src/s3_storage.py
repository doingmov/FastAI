import asyncio
from pathlib import Path
from urllib.parse import quote

import aioboto3
from botocore.config import Config

from src.env_settings import get_settings

BASE_DIR = Path(__file__).resolve().parent.parent
HTML_PATH = BASE_DIR / "media" / "index.html"
OBJECT_NAME = "index.html"


async def upload_html() -> None:
    settings = get_settings()
    session = aioboto3.Session()

    if not HTML_PATH.exists():
        raise FileNotFoundError(f"Файл не найден: {HTML_PATH}")

    async with session.client(
        "s3",
        endpoint_url=settings.s3.endpoint_url,
        aws_access_key_id=(settings.s3.aws_access_key.get_secret_value()),
        aws_secret_access_key=(settings.s3.aws_secret_key.get_secret_value()),
        region_name=settings.s3.region_name,
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"},
        ),
    ) as s3:
        with HTML_PATH.open("rb") as html_file:
            await s3.put_object(
                Bucket=settings.s3.bucket_name,
                Key=OBJECT_NAME,
                Body=html_file.read(),
                ContentType="text/html",
                ContentDisposition="inline",
            )

        print("HTML-файл успешно загружен!")

        public_url = f"{settings.s3.endpoint_url}/{settings.s3.bucket_name}/{quote(OBJECT_NAME)}"

        print(f"Публичная ссылка: {public_url}")

        download_url = await s3.generate_presigned_url(
            "get_object",
            Params={
                "Bucket": settings.s3.bucket_name,
                "Key": OBJECT_NAME,
                "ResponseContentDisposition": ('attachment; filename="index.html"'),
            },
            ExpiresIn=3600,
        )

        print(f"Ссылка для скачивания: {download_url}")


if __name__ == "__main__":
    asyncio.run(upload_html())
