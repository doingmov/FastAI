# FastAI

ИИ-генератор сайтов. Репозиторий для бэкенд-разработчиков.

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

| Переменная | Назначение | По умолчанию |
|---|---|---|
| `DEBUG` | Режим отладки: ответ нейросети дублируется в терминал | `false` |
| `DEEPSEEK__API_KEY` | Токен API DeepSeek или совместимого сервиса (обязательно) | нет |
| `DEEPSEEK__BASE_URL` | Адрес API | `https://api.deepseek.com/v1` |
| `DEEPSEEK__MODEL` | Модель | `deepseek-chat` |
| `DEEPSEEK__MAX_CONNECTIONS` | Лимит соединений | не ограничен |
| `DEEPSEEK__TIMEOUT` | Таймаут в секундах | не задан |
| `UNSPLASH__API_KEY` | Access Key приложения Unsplash (обязательно) | нет |
| `UNSPLASH__MAX_CONNECTIONS` | Лимит соединений | не ограничен |
| `UNSPLASH__TIMEOUT` | Таймаут в секундах | не задан |

### Где взять значения

- **DeepSeek:** [документация и цены API](https://api-docs.deepseek.com/quick_start/pricing).
- **VseGPT** (альтернатива): ключ на [странице API](https://vsegpt.ru/User/API), `DEEPSEEK__BASE_URL=https://api.vsegpt.ru/v1`, `DEEPSEEK__MODEL=deepseek/deepseek-chat`, баланс пополняется [здесь](https://vsegpt.ru/User/Money).
- **Unsplash:** [регистрация разработчика](https://unsplash.com/documentation#creating-a-developer-account), затем [создайте приложение](https://unsplash.com/oauth/applications) и скопируйте `Access Key`.

