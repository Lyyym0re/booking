# Booking API

Учебный API для бронирования переговорных. На текущем этапе приложение умеет читать список переговорных из PostgreSQL.

`GET /rooms` возвращает массив объектов с полями `id`, `name` и `capacity`. Если вместимость неизвестна, `capacity` равна `null`. На пустой базе маршрут возвращает `[]`.

Стек проекта — Python 3.13, FastAPI, SQLAlchemy с асинхронными сессиями, psycopg 3, Alembic и PostgreSQL 17 в Docker.

## Локальный запуск на Windows

Понадобятся Python 3.13 и запущенный Docker Desktop. Выполняй команды в PowerShell из корня репозитория.

**1. Подними PostgreSQL.**

При первом запуске создай контейнер:

```powershell
docker run -d --name booking-db -p 127.0.0.1:5433:5432 -e POSTGRES_DB=booking -e POSTGRES_PASSWORD=booking_dev -v booking_pgdata:/var/lib/postgresql/data postgres:17
```

Если контейнер уже создан и остановлен, запусти его командой `docker start booking-db`. Для проверки состояния используй `docker ps`, для просмотра сообщений PostgreSQL — `docker logs booking-db`. Именованный том `booking_pgdata` хранит данные между запусками.

**2. Установи зависимости Python.**

Если в проекте уже есть `venv`, пропусти его создание.

```powershell
py -3.13 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

**3. Настрой подключение к базе.**

Создай `.env` в корне проекта. Ниже учебные настройки для контейнера из первого шага. Если ты задал другой пароль, подставь его в строку подключения. Git игнорирует локальный `.env`.

```dotenv
DATABASE_URL=postgresql+psycopg://postgres:booking_dev@127.0.0.1:5433/booking
```

**4. Примени миграции и запусти API.**

```powershell
.\venv\Scripts\python.exe -m alembic upgrade head
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload --env-file .env
```

Alembic создаст таблицу `rooms` и добавит столбец вместимости. Команда с `--reload` предназначена для локальной разработки. В используемой версии Uvicorn этот режим на Windows выбирает цикл событий, совместимый с асинхронным psycopg.

## Проверка API

Открой [Swagger UI](http://127.0.0.1:8000/docs) и вызови `GET /rooms`. Ожидается HTTP `200`. Если в базе уже есть переговорная, ответ будет выглядеть примерно так:

```json
[
  {"id": 1, "name": "my_room", "capacity": 6}
]
```

Миграции создают схему без демонстрационных записей, поэтому `[]` после первого запуска — нормальный результат.

## Структура

- `app/main.py` — создаёт FastAPI и подключает роутер.
- `app/api/rooms.py` — маршрут списка переговорных.
- `app/db.py` — SQLAlchemy Engine и выдача асинхронной сессии на запрос.
- `app/repositories/rooms.py` — чтение переговорных через ORM.
- `app/models.py` — ORM-модель `Room`.
- `app/schemas.py` — схема ответа API.
- `migrations/` — миграции Alembic.
