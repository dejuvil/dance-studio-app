
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routers.pages import router as pages_router

app = FastAPI(
    title="Dance Studio",
    description="Веб-приложение сети танцевальных студий",
    version="1.0.0"
)

# Подключение CSS, JavaScript и изображений
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

# Подключение маршрутов
app.include_router(pages_router)
