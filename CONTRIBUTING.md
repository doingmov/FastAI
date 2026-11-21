# Разработчикам бэкенда

[TOC]

## Как развернуть локально

### Необходимое ПО

Для запуска ПО вам понадобятся консольный Git и Make. Инструкции по их установке ищите на
официальных сайтах:

- [Git SCM](https://git-scm.com/)
- [GNU Make](https://www.gnu.org/software/make/)

Вы можете проверить, установлены ли эти программы с помощью команд:
```shell
$ git --version
git version 2.37.1.windows.1

$ make --version
GNU Make 4.4.1
Built for Windows32
<...>
```

Для тех, кто использует Windows необходимы также программы **git** и **git bash**. В **git bash** необходимо дополнительно установить
**make**:

- Перейдите на сайт [ezwinports](https://sourceforge.net/projects/ezwinports/files/)
- Скачайте `make-4.4.1-without-guile-w32-bin.zip` (выберите версию без `guile`)
- Извлеките архив
- Скопируйте содержимое архива в `C:\Program Files\Git\mingw64\` **БЕЗ** перезаписи/замены любых вложенных файлов.

Все дальнейшие команды запускать из-под **git bash**.

### Создание виртуального окружения для работы с IDE

IDE для корректной работы подсказок необходимо развернуть виртуальное окружение со всеми установленными зависимостями.

В качестве пакетного менеджера на проекте используется [uv](https://docs.astral.sh/uv/).

[Установите uv](https://gitlab.dvmn.org/root/fastapi-articles/-/wikis/Uv-package-manager#1-%D1%83%D1%81%D1%82%D0%B0%D0%BD%D0%BE%D0%B2%D0%BA%D0%B0-uv) и в корне репозитория выполните команду

```shell
$ uv sync
```

[uv](https://docs.astral.sh/uv/) создаст виртуальное окружение, установит необходимую версию Python и все необходимые зависимости.

После этого активируйте виртуальное окружение в текущей сессии терминала:

```shell
$ source .venv/bin/activate  # для Linux
$ source .venv/Scripts/activate  # для Windows (git bash)
$ .\.venv\Scripts\activate  # для Windows (cmd / PowerShell)
```

После активации в начале строки терминала появится `(.venv)`, это значит, что окружение активно.

Проверьте, что активная версия Python совпадает с версией в `pyproject.toml` (поле `requires-python`). Эта же версия записана в `uv.lock`:

```shell
$ python --version
Python 3.13.5
```

Проверьте, что установлены все зависимости. Список должен совпадать с версиями из `uv.lock`:

```shell
$ uv pip list
```

Убедитесь, что код запускается без ошибок:

```shell
$ fastapi dev src/main.py
```

Остановить сервер можно сочетанием клавиш `Ctrl+C`.

### Настройка pre-commit хуков

В репозитории используются хуки [pre-commit](https://pre-commit.com/), чтобы автоматически запускать линтеры и автотесты.

В корне репозитория в **активированном виртуальном окружении** запустите команду для настройки хуков:

```shell
$ pre-commit install
pre-commit installed at .git/hooks/pre-commit
```

В последующем при коммите автоматически будут запускаться линтеры и другие проверки. Если проверки не пройдут, то коммит прервётся с ошибкой.

Проверьте, что хуки работают. Внесите мелкое исправление в `src/main.py` (например, добавьте комментарий) и сделайте коммит:

```shell
$ git add src/main.py
$ git commit -m "Проверка pre-commit хуков"
check for added large files..............................................Passed
editorconfig-checker.....................................................Passed
ruff.....................................................................Passed
[main eca98b9] Проверка pre-commit хуков
 1 file changed, 1 insertion(+)
```

Все проверки должны завершиться статусом `Passed`, а коммит должен создаться.

Хуки запускаются из виртуального окружения. Если появилась ошибка `Executable ... not found`, активируйте окружение и повторите коммит.

Если вам потребуется сделать коммит без проверок, используйте флаг `-n` (или `--no-verify`). Подробнее в разделе [Как сделать коммит](#как-сделать-коммит).

## Схемы приложения

Перед внесением изменений ознакомьтесь с архитектурой FastAI:

- [Схема локальной инсталляции бэкенда](<https://dvmn.org/media/filer_public/15/32/1532e61b-c7dc-4338-af61-e3ce9df42686/backend_local_installationdrawio.png>)
- [Схема продовой инсталляции бэкенда](<https://dvmn.org/media/filer_public/91/78/9178f016-77d6-4d69-bc85-d1012b374773/backend_prod_installationdrawio.png>)
- [Схема подсистем бэкенда](<https://dvmn.org/media/filer_public/2c/03/2c038f84-84fb-4dd0-b69b-d685620aafa8/backend_decompositiondrawio.png>)

## Как вести разработку

Код проекта находится в папке `/src`.

Находясь в корневой директории проекта, запустить проект можно командой:

```shell
$ fastapi dev src/main.py
```

Проект будет работать по адресу http://127.0.0.1:8000/

### Как установить python-пакет в виртуальное окружение

В качестве менеджера пакетов используется [uv](https://docs.astral.sh/uv/).

Вот пример как добавить в зависимости библиотеку `beautifulsoup4`.

```shell
$ uv add beautifulsoup4
```

Конфигурационные файлы `pyproject.toml` и `uv.lock` обновятся автоматически.

Аналогичным образом можно удалять python-пакеты:

```shell
$ uv remove beautifulsoup4
```

Если необходимо обновить `uv.lock` вручную, то используйте команду:

```shell
$ uv lock
```

### Команды для быстрого запуска с помощью make

Для вывода списка часто используемых коротких команд используйте команду

```shell
$ make list
Список доступных команд:
lint     Проверить линтерами код в репозитории
format   Запустить автоформатер
list     Отобразить список доступных команд и их описание
```

### Проверка кода линтерами

Перед коммитом проверьте код линтером [Ruff](https://docs.astral.sh/ruff/). В активированном виртуальном окружении, из корня репозитория:

```shell
$ make lint
```

Если ошибок нет, Ruff сообщит об успешной проверке. Если найдены ошибки, в консоли будет список проблем: файл, строка, код правила и пояснение. Например, так выглядит ошибка порядка импортов:

```
$ make lint
ruff check ./src
src\main.py:1:1: I001 [*] Import block is un-sorted or un-formatted
  |
1 | / from fastapi import FastAPI
2 | | import os
  | |_________^ I001
3 |
4 |   app = FastAPI()
  |
  = help: Organize imports

Found 1 error.
[*] 1 fixable with the `--fix` option.
make: *** [Makefile:2: lint] Error 1
```

По умолчанию Ruff проверяет все файлы проекта и выводит общую статистику по найденным проблемам.

### Форматирование кода

Посмотреть, что изменит автоформатер, не применяя изменений:

```shell
$ ruff format --diff .
```

Применить форматирование:

```shell
$ ruff format .
```

Автоматически исправить то, что можно исправить (например, порядок импортов):

```shell
$ ruff check --fix .
```

После форматирования Ruff выводит список изменённых файлов.

Если код нельзя исправить автоматически, например функция слишком сложная, Ruff покажет ошибку с путём к файлу и номером строки:

```
$ make lint
ruff check ./src
src\main.py:6:5: C901 `too_complex` is too complex (9 > 7)
  |
6 | def too_complex(flags):
  |     ^^^^^^^^^^^ C901
7 |     result = 0
8 |     if flags[0]:
  |

Found 1 error.
make: *** [Makefile:3: lint] Error 1
```

Такую ошибку нужно исправить вручную, например разбив функцию на несколько.

Для FastAPI-кода форматирование может сработать по-особому на декораторах с многострочными параметрами, длинных аннотациях типов в Pydantic-моделях и больших async-функциях.

### Проверка editorconfig

В проекте используется [editorconfig](https://editorconfig.org/): правила отступов, переносов и завершения файлов. Если редактор их не поддерживает, проверьте файлы вручную:

```shell
$ uv run ec
```

Эта же проверка запускается перед коммитом. Если в файле неверные переводы строк (например, Windows-формат CRLF вместо LF) или нет завершающего перевода строки, например в `src/main.py`, коммит будет прерван:

```
$ git commit -m "Проверка editorconfig"
check for added large files..............................................Passed
editorconfig-checker.....................................................Failed
- hook id: editorconfig-checker
- exit code: 1

src/main.py:
        Wrong line endings or no final newline
        Not all lines have the correct end of line character

2 errors found
```

В ошибке указаны проверка (editorconfig-checker), файл и суть замечания (неверное завершение файла). Исправьте файл и повторите коммит.

## Как сделать коммит

Перед коммитом автоматически запускаются проверки (pre-commit хуки): editorconfig-checker, Ruff и другие. Хуки запускаются из активированного виртуального окружения.

```shell
$ git add .
$ git commit -m "Описание изменений"
```

Если проверки не прошли, коммит не создаётся. В выводе будет список проблем: какой сервис нашёл ошибку, путь к файлу, номер строки, категория и пояснение:

```
$ git commit -m "Проверка линтеров"
check for added large files..............................................Passed
editorconfig-checker.....................................................Passed
ruff.....................................................................Failed
- hook id: linters-ruff
- exit code: 1

src\bad.py:1:1: E401 [*] Multiple imports on one line
  |
1 | import os,sys
  | ^^^^^^^^^^^^^ E401
  |
  = help: Split imports

src\bad.py:1:1: I001 [*] Import block is un-sorted or un-formatted
  |
1 | import os,sys
  | ^^^^^^^^^^^^^ I001
  |
  = help: Organize imports

src\bad.py:1:8: F401 [*] `os` imported but unused
  |
1 | import os,sys
  |        ^^ F401
  |
  = help: Remove unused import

src\bad.py:1:10: E231 [*] Missing whitespace after ','
  |
1 | import os,sys
  |          ^ E231
  |
  = help: Add missing whitespace

src\bad.py:1:11: F401 [*] `sys` imported but unused
  |
1 | import os,sys
  |           ^^^ F401
  |
  = help: Remove unused import

Found 5 errors.
[*] 5 fixable with the `--fix` option.
```

Хуки запускаются по очереди, и первая же ошибка останавливает остальные проверки (`fail_fast`). Исправьте найденную ошибку и повторите коммит: следующие проверки сработают после неё.

Добавьте файлы в индекс заново (`git add .`) и повторите коммит.

### Коммит без проверок

Если изменения касаются только документации, а ждать линтеры не нужно, отключите хуки для одного коммита флагом `-n` (или `--no-verify`):

```shell
$ git status   # убедитесь, что изменён только файл документации
$ git commit -m "Правки документации" -n
```

Проверьте название последнего коммита:

```shell
$ git log -1
```
