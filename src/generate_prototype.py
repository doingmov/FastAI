import asyncio
import sys

from html_page_generator import (
    AsyncDeepseekClient,
    AsyncPageGenerator,
    AsyncUnsplashClient,
)

from env_settings import get_settings

PROMPT = 'Сайт любителей играть в домино'
OUTPUT_FILE = 'site.html'


async def main() -> None:
    settings = get_settings()
    if settings.deepseek is None or settings.unsplash is None:
        raise SystemExit(
            'Укажите DEEPSEEK__API_KEY и UNSPLASH__API_KEY в .env',
        )

    async with (
        AsyncUnsplashClient.setup(
            settings.unsplash.api_key,
            timeout=settings.unsplash.timeout or 3,
        ),
        AsyncDeepseekClient.setup(
            settings.deepseek.api_key,
            settings.deepseek.base_url,
            settings.deepseek.model,
        ),
    ):
        generator = AsyncPageGenerator()
        async for chunk in generator(PROMPT):
            print(chunk, end='', flush=True)

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as file:
        file.write(generator.html_page.html_code)
    print(f'\nФайл сохранён: {OUTPUT_FILE}')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    asyncio.run(main())
