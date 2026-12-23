# FastAI

FastAI — это ИИ-генератор сайтов. Он создаёт HTML-код сайта по текстовому описанию пользователя. Сгенерированные страницы можно просматривать и скачивать, а также получать их скриншоты для предварительного просмотра.

Для генерации HTML используется модель DeepSeek через API-сервис VseGPT. Для поиска изображений используется Unsplash. Готовые HTML-страницы и скриншоты сохраняются в S3-совместимом хранилище, а для создания скриншотов используется Gotenberg.

Инструкции для тех, кто вносит изменения в код (линтеры, форматирование, коммиты, схемы приложения), собраны в документе [CONTRIBUTING.md](./CONTRIBUTING.md).

## Как запустить локально (Windows 11)

Понадобятся [Git for Windows](https://git-scm.com/) (вместе с Git Bash), [uv](https://docs.astral.sh/uv/) и Make. Как установить Make, описано в [CONTRIBUTING.md](./CONTRIBUTING.md#необходимое-по).

Все команды выполняйте в **Git Bash**.

1. Склонируйте репозиторий и перейдите в его папку:

```shell
$ git clone https://github.com/doingmov/FastAI.git
$ cd FastAI
```

2. Установите зависимости и нужную версию Python:

```shell
$ uv sync
```

3. Активируйте виртуальное окружение. В начале строки терминала появится `(.venv)`:

```shell
$ source .venv/Scripts/activate
```

4. Запустите проект:

```shell
$ fastapi dev src/main.py
```

### Как проверить, что всё работает

В консоли появится сообщение о запуске сервера и адрес `http://127.0.0.1:8000`, ошибок быть не должно:
```
   FastAPI   Starting development server 🚀

             Searching for package file structure from directories with __init__.py files
             Importing from C:\Devman\FastAI\src

    module   🐍 main.py

      code   Importing the FastAPI app object from the module with the following code:

             from main import app

       app   Using import string: main:app

    server   Server started at http://127.0.0.1:8000
    server   Documentation at http://127.0.0.1:8000/docs

       tip   Running in development mode, for production use: fastapi run

             Logs:

      INFO   Will watch for changes in these directories: ['C:\\Devman\\FastAI']
      INFO   Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
      INFO   Started reloader process [6268] using WatchFiles
      INFO   Started server process [1012]
      INFO   Waiting for application startup.
      INFO   Application startup complete.
```

Откройте `http://127.0.0.1:8000` в браузере.

Остановить сервер: `Ctrl+C`.

## Переменные окружения

Настройки читаются из переменных окружения и файла `.env`.

1. Скопируйте шаблон и откройте `.env` для редактирования:

```shell
$ cp example.env .env
```

2. Впишите значения `DEEPSEEK__API_KEY` и `UNSPLASH__API_KEY`.

> **Важно.** Файл `.env` должен быть в `.gitignore` и не попадать в коммиты.

| Переменная | Назначение | Обязательная | По умолчанию |
|---|---|---|---|
| `DEBUG` | Режим отладки: ответ нейросети дублируется в терминал | нет | `false` |
| `DEEPSEEK__API_KEY` | Токен API DeepSeek или совместимого сервиса | да | нет |
| `DEEPSEEK__BASE_URL` | Адрес API | нет | `https://api.deepseek.com/v1` |
| `DEEPSEEK__MODEL` | Модель | нет | `deepseek-chat` |
| `DEEPSEEK__MAX_CONNECTIONS` | Лимит соединений, целое больше 0 | нет | не ограничен |
| `DEEPSEEK__TIMEOUT` | Таймаут в секундах, целое больше 0 | нет | не задан |
| `UNSPLASH__API_KEY` | Access Key приложения Unsplash | да | нет |
| `UNSPLASH__MAX_CONNECTIONS` | Лимит соединений, целое больше 0 | нет | не ограничен |
| `UNSPLASH__TIMEOUT` | Таймаут в секундах, целое больше 0 | нет | не задан |
| `S3__ENDPOINT_URL` | Адрес API хранилища | да | нет |
| `S3__AWS_ACCESS_KEY` | Логин хранилища (секретное значение) | да | нет |
| `S3__AWS_SECRET_KEY` | Пароль хранилища (секретное значение) | да | нет |
| `S3__BUCKET_NAME` | Имя бакета | да | нет |
| `S3__REGION_NAME` | Регион | нет | `us-east-1` |
| `S3__CONNECT_TIMEOUT` | Таймаут подключения, секунды | нет | 60 |
| `S3__READ_TIMEOUT` | Таймаут чтения, секунды | нет | 60 |
| `S3__MAX_CONNECTIONS` | Лимит одновременных подключений | нет | 10 |

### Настройки хранилища S3

Сайты и их скриншоты хранятся в S3-совместимом хранилище (MinIO). Настройки собраны в группу `S3` и задаются в файле `.env`. Имя группы и поля разделяются двойным подчёркиванием.

- `S3__ENDPOINT_URL`: адрес API хранилища, например `http://127.0.0.1:9000`;
- `S3__AWS_ACCESS_KEY` и `S3__AWS_SECRET_KEY`: логин и пароль (в MinIO это `MINIO_ROOT_USER` и `MINIO_ROOT_PASSWORD`). Секретные значения, в логах скрыты;
- `S3__BUCKET_NAME`: имя бакета. Бакет должен быть публичным (для чтения);
- `S3__REGION_NAME`: регион, для локального MinIO менять не нужно;
- `S3__CONNECT_TIMEOUT`, `S3__READ_TIMEOUT`: таймауты подключения и чтения в секундах;
- `S3__MAX_CONNECTIONS`: лимит одновременных подключений.

Обязательные переменные: `S3__ENDPOINT_URL`, `S3__AWS_ACCESS_KEY`, `S3__AWS_SECRET_KEY`, `S3__BUCKET_NAME`. Остальные необязательные.

Пример:

```
S3__ENDPOINT_URL=http://127.0.0.1:9000
S3__AWS_ACCESS_KEY=admin
S3__AWS_SECRET_KEY=пароль-хранилища
S3__BUCKET_NAME=fastai
S3__CONNECT_TIMEOUT=5
S3__READ_TIMEOUT=30
S3__MAX_CONNECTIONS=10
```

Шаблон со всеми переменными лежит в `example.env`. Подробнее, как поднять хранилище локально, см. [CONTRIBUTING.md](./CONTRIBUTING.md#хранилище-файлов-s3).


### Где взять значения

- **DeepSeek:** [документация и цены API](https://api-docs.deepseek.com/quick_start/pricing).
- **VseGPT** (альтернатива): ключ на [странице API](https://vsegpt.ru/User/API), `DEEPSEEK__BASE_URL=https://api.vsegpt.ru/v1`, `DEEPSEEK__MODEL=deepseek/deepseek-chat`, баланс пополняется [здесь](https://vsegpt.ru/User/Money).
- **Unsplash:** [регистрация разработчика](https://unsplash.com/documentation#creating-a-developer-account), затем [создайте приложение](https://unsplash.com/oauth/applications) и скопируйте `Access Key`.
