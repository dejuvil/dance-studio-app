
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database.database import Base, engine
from app.models import LessonType, Studio, WeeklySchedule
from app.services.seed import seed_database
from app.routers.pages import router as pages_router


app = FastAPI(
    title="Dance Studio",
    description="Танцевальная студия на Октябрьской",
    version="2.0.0"
)


# Создание таблиц базы данных
@app.on_event("startup")
def startup():

    Base.metadata.create_all(bind=engine)

    seed_database()


# Подключение CSS, JavaScript и изображений
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)


# Подключение маршрутов
app.include_router(pages_router)
