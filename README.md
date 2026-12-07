# Booking API

Учебный REST API для бронирования переговорных. В нём можно создавать переговорные и временные слоты, бронировать свободные слоты и отменять свои брони. Администратор может удалить свободный слот или переговорную, у которой все слоты свободны.

Стек: Python 3.13, FastAPI, Pydantic, асинхронный SQLAlchemy, psycopg 3, PostgreSQL 17, Alembic, PyJWT и pytest.

## Локальный запуск на Windows

Понадобятся Python 3.13 и запущенный Docker Desktop. Выполняйте команды в PowerShell из корня проекта.

### 1. Запустите PostgreSQL

При первом запуске создайте контейнер:

```powershell
docker run -d --name booking-db -p 127.0.0.1:5433:5432 -e POSTGRES_DB=booking -e POSTGRES_PASSWORD=booking_dev -v booking_pgdata:/var/lib/postgresql/data postgres:17
```

Если контейнер уже создан и остановлен, выполните `docker start booking-db`. Данные хранятся в именованном томе `booking_pgdata`. Порт `5433` используется на компьютере, порт `5432` — внутри контейнера.

### 2. Установите зависимости и настройте окружение

```powershell
py -3.13 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Создайте `.env` в корне проекта. Подставьте пароль и порт своего контейнера, если они отличаются от примера.

```dotenv
DATABASE_URL=postgresql+psycopg://postgres:booking_dev@127.0.0.1:5433/booking
JWT_SECRET_KEY=replace_with_generated_secret
```

Секрет для JWT можно сгенерировать командой:

```powershell
.\venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

Вставьте результат в `JWT_SECRET_KEY`. Git игнорирует `.env`.

### 3. Примените миграции и запустите API

```powershell
.\venv\Scripts\python.exe -m alembic upgrade head
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload --env-file .env
```

Откройте [Swagger UI](http://127.0.0.1:8000/docs). Свежая база создаётся без пользователей и переговорных.

## Маршруты

| Метод и путь | Доступ | Действие |
| --- | --- | --- |
| `POST /auth/register` | Открытый | Зарегистрировать пользователя с ролью `user` |
| `POST /auth/login` | Открытый | Получить JWT по имени пользователя и паролю |
| `GET /auth/me` | Пользователь | Получить данные текущего пользователя |
| `GET /rooms` | Открытый | Получить список переговорных |
| `POST /rooms` | Открытый | Создать переговорную |
| `GET /rooms/slots` | Открытый | Получить слоты всех переговорных |
| `GET /rooms/{room_id}/slots` | Открытый | Получить слоты выбранной переговорной |
| `POST /rooms/{room_id}/slots` | Открытый | Создать слот для переговорной |
| `POST /bookings` | Пользователь | Забронировать слот |
| `GET /bookings` | Пользователь | Получить список своих броней |
| `DELETE /bookings/{booking_id}` | Владелец брони | Отменить бронь |
| `DELETE /rooms/slots/{slot_id}` | Администратор | Удалить свободный слот |
| `DELETE /rooms/{room_id}` | Администратор | Удалить переговорную вместе с её слотами, если все они свободны |

Чтобы попробовать бронирование, зарегистрируйтесь через `POST /auth/register`, получите `access_token` через `POST /auth/login` и вставьте токен в кнопку **Authorize** в Swagger UI. Для запросов вне Swagger передавайте заголовок `Authorization: Bearer <access_token>`.

Создайте переговорную с телом `{"name": "Переговорная А", "capacity": 6}`, затем слот с телом `{"starts_at": "2027-01-15T10:00:00+03:00", "ends_at": "2027-01-15T10:30:00+03:00"}`. Укажите часовое смещение в обоих значениях времени. Передайте ID созданного слота в теле `POST /bookings`, например `{"slot_id": 1}`. Первая бронь вернёт `201`, повторная — `409`. Ограничение PostgreSQL гарантирует одну бронь на слот и при одновременных запросах.

Оба маршрута чтения слотов принимают `?available_only=true`. Попытка удалить чужую бронь возвращает `403`. Если администратор пытается удалить занятый слот или переговорную, в которой есть занятый слот, API возвращает `409` и сохраняет переговорную, слоты и бронь.

## Локальный администратор и тесты

Зарегистрируйте через API отдельного пользователя, например `booking_test_admin`. Затем откройте консоль PostgreSQL:

```powershell
docker exec -it booking-db psql -U postgres -d booking
```

Выполните SQL, подставив имя зарегистрированного пользователя:

```sql
UPDATE users SET role = 'admin' WHERE username = 'booking_test_admin';
```

Для администраторского теста добавьте в `.env` имя и пароль этой учётной записи:

```dotenv
ADMIN_NAME=booking_test_admin
ADMIN_PASSWORD=replace_with_registration_password
```

При запущенном API на `127.0.0.1:8000` и доступной локальной базе выполните:

```powershell
.\venv\Scripts\python.exe -m pytest tests/test_booking.py -q
```

Тесты создают записи через API. Они проверяют конкурентное бронирование, запрет удаления чужой брони и отказ в удалении переговорной с занятым слотом.

## Структура

- `app/main.py` — создаёт приложение и подключает роутеры.
- `app/api/` — HTTP-маршруты, извлечение текущего пользователя и проверка прав администратора.
- `app/services/` — операции приложения, транзакции и обработка конфликтов базы.
- `app/repositories/` — запросы к PostgreSQL через SQLAlchemy.
- `app/db.py`, `app/models.py`, `app/schemas.py` — подключение к БД, ORM-модели и схемы API.
- `migrations/` — история миграций Alembic.
- `tests/` — интеграционные тесты.
