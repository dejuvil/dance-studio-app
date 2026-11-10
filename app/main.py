
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import init_db


# Определяем пути к папкам приложения
BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"


# Инициализация базы данных при запуске приложения
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


# Создаём FastAPI-приложение
app = FastAPI(
    title="Dance Studio App",
    description="Система управления сетью танцевальных студий",
    version="1.0.0",
    lifespan=lifespan
)


# Подключаем статические файлы CSS, JavaScript и иконки
app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)


# Настраиваем работу с HTML-шаблонами
templates = Jinja2Templates(directory=TEMPLATES_DIR)


# Временная функция получения текущего пользователя
# Позже здесь будет реализована проверка сессии авторизации
def current_user(request: Request):
    return None


# Формируем общий контекст для HTML-шаблонов
def base_template(request: Request):
    return {
        "request": request,
        "current_user": current_user(request)
    }


# Главная страница
@app.get("/")
def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context=base_template(request)
    )


# Страница расписания занятий
@app.get("/schedule")
def schedule(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="schedule.html",
        context=base_template(request)
    )


# Личный кабинет гостя
@app.get("/guest")
def guest(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="guest.html",
        context=base_template(request)
    )


# Панель администратора
@app.get("/admin")
def admin(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context=base_template(request)
    )


# Отчёты для руководства
@app.get("/reports")
def reports(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="reports.html",
        context=base_template(request)
    )
