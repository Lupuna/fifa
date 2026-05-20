## Стек

| Слой | Технология |
|---|---|
| Backend | FastAPI (async), Python 3.12 |
| ORM | SQLAlchemy 2.x async + asyncpg |
| Миграции | Alembic (sync psycopg) |
| БД | PostgreSQL 16 |
| Очереди / планировщик | Celery + beat, брокер Redis |
| Конфигурация | pydantic-settings |
| Зависимости | Poetry |
| Тесты | pytest + pytest-asyncio (unit на service-слой, БД мокается) |
| Контейнеризация | Docker + docker compose |

## Архитектура

Внутри каждого модуля (`books/`, `genres/`, `users/`, `ratings/`, `recommendations/`)
четыре слоя:

- `routers.py` — HTTP-интерфейс, Pydantic-валидация, формирование ответа.
- `services.py` — вся бизнес-логика и валидации, не знает про HTTP и SQL.
- `repositories.py` — единственное место, где обращаются к БД.
- `exceptions.py` + `exception_handlers.py` — модульные доменные ошибки и их маппинг в HTTP.

Сборка приложения и регистрация обработчиков ошибок происходит в `src/app.py`.
DI-зависимости (сессия → репозиторий → сервис) описаны в `deps.py` каждого модуля.

Пересчёт рекомендаций реализован как Celery-таски:

- `recommendations.recompute_all` — обрабатывает всех пользователей. Запускается Celery
  beat по расписанию `RECOMMENDATIONS_RECOMPUTE_INTERVAL_SECONDS`.
- `recommendations.recompute_for_user` — пересчёт для одного пользователя, триггерится
  через `POST /recommendations/{user_id}/recompute`.

API-процесс отдаёт уже посчитанные рекомендации из таблицы `recommendations`, ничего
не считает в момент запроса.

## Структура каталогов

```
recomedetions_service/
├── pyproject.toml, poetry.lock
├── Dockerfile, docker-compose.yml
├── .env.example, .gitignore, README.md
└── src/
    ├── app.py                       # FastAPI app, include_router, exception handlers
    ├── config.py                    # pydantic-settings
    ├── infrastructure/
    │   ├── database.py              # async engine, sessionmaker, get_db
    │   ├── celery_app.py            # Celery + beat_schedule
    │   ├── api_key.py               # verify_api_key Depends
    │   └── logging.py
    ├── alembic/
    │   ├── alembic.ini, env.py, script.py.mako
    │   └── versions/0001_initial.py
    ├── books/        { models, schemas, repositories, services,
    │                   routers, deps, exceptions, exception_handlers }
    ├── genres/       { тот же набор }
    ├── users/        { тот же набор }
    ├── ratings/      { тот же набор }
    ├── recommendations/
    │   ├── + services.py            # ReadService + ComputeService
    │   ├── + tasks.py               # Celery-обёртки над ComputeService
    │   └── { остальные модули }
    └── commands/seed.py             # python -m commands.seed
└── tests/
    ├── conftest.py
    └── test_*_service.py            # unit-тесты сервисов с AsyncMock на репо
```

## Быстрый старт

```bash
git clone <repo>
cd recomedetions_service
cp .env.example .env

docker compose up --build -d
# api автоматически применяет миграции при старте

# наполняем демо-данными: 5 жанров, 20 книг, 3 пользователя с оценками
docker compose exec api python -m commands.seed
```

После `seed` сразу же запускается `recompute_all` — рекомендации готовы.

Swagger: http://localhost:8000/docs

Все эндпоинты, кроме `/docs` и `/openapi.json`, требуют заголовок
`X-API-Key: <значение API_KEY из .env>`.

## Алгоритм рекомендаций

Content-based по жанрам. Для каждого пользователя:

1. Если оценок нет — отдаём top-N книг по средней оценке (cold start).
2. Иначе строим вектор предпочтений по жанрам: для каждой оценённой книги
   `weight[genre] += (score - 3)`. Центрирование вокруг 3 даёт отрицательный вес для
   жанров, которые пользователь оценивает низко.
3. L2-нормализация вектора (с защитой от деления на ноль, если все оценки = 3).
4. Кандидаты — все непрочитанные пользователем книги.
5. Score кандидата = сумма весов его жанров.
6. Сортировка по score, отбираем top-N (`RECOMMENDATIONS_TOP_N`).
7. Атомарное замещение прошлых рекомендаций пользователя в одной транзакции
   (`DELETE WHERE user_id` + `INSERT`).

`recompute_all` итерирует по всем пользователям и вызывает `recompute_for_user`.

## API

| Method | Path | Описание |
|---|---|---|
| GET, POST | `/genres/` | Список / создание |
| GET, POST | `/books/`, `/books/{id}` | CRUD, фильтры `?genre_id&author&limit&offset` |
| DELETE | `/books/{id}` | 204 / 404 |
| GET, POST | `/users/`, `/users/{id}` | Создание / список / получение |
| POST | `/ratings/` | Upsert оценки `(user_id, book_id, score 1..5)` |
| GET | `/ratings/user/{user_id}` | Оценки пользователя |
| GET | `/recommendations/{user_id}` | Precomputed рекомендации, `?limit=N` |
| POST | `/recommendations/{user_id}/recompute` | Триггер Celery-таски, возвращает `task_id` |

Пример:

```bash
curl -H "X-API-Key: super-secret-demo-key" \
     http://localhost:8000/recommendations/<user-uuid>?limit=5
```

## Тесты

Unit-тесты на service-слой. Репозитории мокаются `unittest.mock.AsyncMock`,
реальная БД не нужна.

```bash
poetry install
poetry run pytest -v
```

Что покрываем:

- CRUD-сервисы (genres / users / books / ratings) — happy path и валидации
  (несуществующие жанры, дубликаты email, score вне диапазона).
- Ошибки существования: `UserNotFound`, `BookNotFound`, `GenreNotFound`.
- Алгоритм рекомендаций: cold start, golden path (юзер любит fantasy → fantasy
  на первом месте), исключение уже оценённых книг, защита от zero-norm, ограничение
  по top-N, итерация `recompute_all` по всем пользователям.
- `RecommendationReadService`: проксирование в репозиторий и валидация существования
  пользователя.

## Переменные окружения

Полный список — в `.env.example`. Ключевые:

| Переменная | Назначение |
|---|---|
| `API_KEY` | Общий API-ключ для заголовка `X-API-Key`. |
| `DATABASE_URL` | Async URL Postgres для рантайма (`postgresql+asyncpg://...`). |
| `ALEMBIC_DATABASE_URL` | Sync URL для миграций (`postgresql+psycopg://...`). |
| `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` | URL Redis для очереди и результатов. |
| `RECOMMENDATIONS_RECOMPUTE_INTERVAL_SECONDS` | Интервал batch-пересчёта (Celery beat). |
| `RECOMMENDATIONS_TOP_N` | Сколько книг хранить в рекомендациях на пользователя. |

## Миграции

```bash
# применить
docker compose exec api alembic -c alembic/alembic.ini upgrade head

# создать новую ревизию
docker compose exec api \
  alembic -c alembic/alembic.ini revision --autogenerate -m "description"
```

## Ручной запуск пересчёта

- Один пользователь — `POST /recommendations/{user_id}/recompute` (возвращает `task_id`).
- Все пользователи — дождаться beat-тика либо
  `docker compose exec worker celery -A infrastructure.celery_app.celery_app call recommendations.recompute_all`.
