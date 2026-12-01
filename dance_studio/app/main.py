
from sqlalchemy import inspect, text
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.database.database import Base, engine
from app.models import LessonType, Studio, WeeklySchedule, User, Booking
from app.services.seed import seed_database
from app.routers.pages import router as pages_router
from app.routers.auth import router as auth_router
from app.routers.bookings import router as bookings_router
from app.routers.admin import router as admin_router
from app.routers import auth, pages, admin, legal


app = FastAPI(
    title="Dance Studio",
    description="Танцевальная студия на Октябрьской",
    version="2.0.0"
)


app.add_middleware(
    SessionMiddleware,
    secret_key="dance-studio-change-this-secret-key-before-deployment",
    session_cookie="dance_studio_session",
    max_age=60 * 60 * 24 * 7,
    same_site="lax",
    https_only=False
)


def update_database():
    """
    Добавляет недостающие столбцы в существующую таблицу users.
    Старые данные не удаляются.
    """
    inspector = inspect(engine)

    if "users" not in inspector.get_table_names():
        return

    existing_columns = {
        column["name"]
        for column in inspector.get_columns("users")
    }

    migrations = {
        "full_name": "ALTER TABLE users ADD COLUMN full_name VARCHAR(150) NOT NULL DEFAULT ''",
        "email": "ALTER TABLE users ADD COLUMN email VARCHAR(150)",
        "phone": "ALTER TABLE users ADD COLUMN phone VARCHAR(30)",
        "is_active": "ALTER TABLE users ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1",
        "created_at": "ALTER TABLE users ADD COLUMN created_at DATETIME"
    }

    with engine.begin() as connection:
        for column_name, sql in migrations.items():
            if column_name not in existing_columns:
                connection.execute(text(sql))


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

    update_database()

    seed_database()


app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)


app.include_router(pages_router)
app.include_router(auth_router)
app.include_router(bookings_router)
app.include_router(admin_router)
app.include_router(legal.router)
