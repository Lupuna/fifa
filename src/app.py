from fastapi import Depends, FastAPI

from books.exception_handlers import register_books_exception_handlers
from books.routers import router as books_router
from genres.exception_handlers import register_genres_exception_handlers
from genres.routers import router as genres_router
from infrastructure.api_key import verify_api_key
from infrastructure.logging import configure_logging
from ratings.exception_handlers import register_ratings_exception_handlers
from ratings.routers import router as ratings_router
from recommendations.routers import router as recommendations_router
from users.exception_handlers import register_users_exception_handlers
from users.routers import router as users_router

configure_logging()

app = FastAPI(
    title="Книжный рекомендательный сервис",
    description=(
        "Сервис принимает оценки пользователей и периодически (Celery beat) "
        "пересчитывает content-based рекомендации по жанрам. "
        "Все эндпоинты, кроме /docs, требуют заголовок X-API-Key."
    ),
    version="0.1.0",
)

register_books_exception_handlers(app)
register_genres_exception_handlers(app)
register_ratings_exception_handlers(app)
register_users_exception_handlers(app)


protected_dependencies = [Depends(verify_api_key)]

app.include_router(genres_router, dependencies=protected_dependencies)
app.include_router(books_router, dependencies=protected_dependencies)
app.include_router(users_router, dependencies=protected_dependencies)
app.include_router(ratings_router, dependencies=protected_dependencies)
app.include_router(recommendations_router, dependencies=protected_dependencies)
