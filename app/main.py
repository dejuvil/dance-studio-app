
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

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from starlette.middleware.sessions import SessionMiddleware

from sqlalchemy import select
from sqlalchemy.orm import Session

from passlib.context import CryptContext

from app.database import init_db, get_db
from app.models import User


# Определяем пути к папкам проекта
BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"


# Настройки хеширования паролей
pwd_context = CryptContext(
    schemes=["pbkdf2_sha256"],
    deprecated="auto"
)


# Секретный ключ для подписания cookie
# Для постоянного использования задайте SECRET_KEY в переменных окружения
SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "dev-secret-key-change-before-deployment"
)


# Создаём базу данных при запуске приложения
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Dance Studio App",
    description="Система управления сетью танцевальных студий",
    version="1.0.0",
    lifespan=lifespan
)


# Подключаем сессии через подписанную cookie
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    max_age=60 * 60 * 24 * 30,
    same_site="lax",
    https_only=False
)


# Подключаем статические файлы
app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)


# Подключаем HTML-шаблоны
templates = Jinja2Templates(directory=TEMPLATES_DIR)


# --------------------------------------------------
# Вспомогательные функции
# --------------------------------------------------

def get_current_user(request: Request, db: Session):
    """Получает текущего пользователя из сессии."""

    user_id = request.session.get("user_id")

    if user_id is None:
        return None

    return db.get(User, user_id)


def add_flash_message(request: Request, message: str):
    """Сохраняет сообщение для отображения на следующей странице."""

    messages = request.session.get("flash_messages", [])
    messages.append(message)

    request.session["flash_messages"] = messages


def get_flash_messages(request: Request):
    """Получает и удаляет сообщения из сессии."""

    messages = request.session.pop("flash_messages", [])

    return messages


def get_base_context(request: Request, db: Session):
    """Формирует общий контекст для HTML-шаблонов."""

    return {
        "request": request,
        "current_user": get_current_user(request, db),
        "flash_messages": get_flash_messages(request)
    }


def hash_password(password: str) -> str:
    """Создаёт хеш пароля."""

    return pwd_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Проверяет введённый пароль."""

    return pwd_context.verify(password, hashed_password)


# --------------------------------------------------
# Главная страница
# --------------------------------------------------

@app.get("/")
def index(
    request: Request,
    db: Session = Depends(get_db)
):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context=get_base_context(request, db)
    )


# --------------------------------------------------
# Регистрация и авторизация
# --------------------------------------------------

@app.get("/login")
def login_page(
    request: Request,
    db: Session = Depends(get_db)
):
    """Отображает страницу входа и регистрации."""

    # Если пользователь уже вошёл, открываем личный кабинет
    if get_current_user(request, db):
        return RedirectResponse(
            url="/guest",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context=get_base_context(request, db)
    )


@app.post("/register")
def register(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    full_name: str = Form(...),
    phone: str = Form(...),
    db: Session = Depends(get_db)
):
    """Регистрирует нового гостя."""

    email = email.strip().lower()
    full_name = full_name.strip()
    phone = phone.strip()

    # Проверяем заполнение обязательных полей
    if not email or not password or not full_name or not phone:
        add_flash_message(
            request,
            "Заполните все поля регистрации."
        )
        return RedirectResponse("/login?form=register", status_code=303)

    # Проверяем минимальную длину пароля
    if len(password) < 8:
        add_flash_message(
            request,
            "Пароль должен содержать не менее 8 символов."
        )
        return RedirectResponse("/login?form=register", status_code=303)

    # Проверяем, существует ли пользователь с таким email
    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        add_flash_message(
            request,
            "Пользователь с таким email уже зарегистрирован."
        )
        return RedirectResponse("/login?form=register", status_code=303)

    # Создаём нового пользователя
    new_user = User(
        email=email,
        hashed_password=hash_password(password),
        full_name=full_name,
        phone=phone,
        role="guest"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Авторизуем пользователя после регистрации
    request.session.clear()
    request.session["user_id"] = new_user.id

    add_flash_message(
        request,
        "Регистрация прошла успешно!"
    )

    return RedirectResponse(
        url="/guest",
        status_code=303
    )


@app.post("/login")
def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    """Выполняет вход пользователя."""

    email = email.strip().lower()

    # Ищем пользователя по email
    user = db.scalar(
        select(User).where(User.email == email)
    )

    # Проверяем пользователя и пароль
    if user is None or not verify_password(
        password,
        user.hashed_password
    ):
        add_flash_message(
            request,
            "Неверный email или пароль."
        )

        return RedirectResponse(
            url="/login?form=login",
            status_code=303
        )

    # Очищаем старую сессию и сохраняем ID пользователя
    request.session.clear()
    request.session["user_id"] = user.id

    add_flash_message(
        request,
        "Вы успешно вошли в систему."
    )

    return RedirectResponse(
        url="/guest",
        status_code=303
    )


@app.get("/logout")
def logout(request: Request):
    """Завершает пользовательскую сессию."""

    request.session.clear()

    add_flash_message(
        request,
        "Вы вышли из аккаунта."
    )

    return RedirectResponse(
        url="/",
        status_code=303
    )


# --------------------------------------------------
# Расписание
# --------------------------------------------------

@app.get("/schedule")
def schedule(
    request: Request,
    db: Session = Depends(get_db)
):
    return templates.TemplateResponse(
        request=request,
        name="schedule.html",
        context=get_base_context(request, db)
    )


# --------------------------------------------------
# Личный кабинет
# --------------------------------------------------

@app.get("/guest")
def guest(
    request: Request,
    db: Session = Depends(get_db)
):
    """Открывает личный кабинет авторизованного гостя."""

    current_user = get_current_user(request, db)

    if current_user is None:
        add_flash_message(
            request,
            "Для доступа к личному кабинету необходимо войти."
        )

        return RedirectResponse(
            url="/login",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="guest.html",
        context=get_base_context(request, db)
    )


# --------------------------------------------------
# Административная панель
# --------------------------------------------------

@app.get("/admin")
def admin(
    request: Request,
    db: Session = Depends(get_db)
):
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context=get_base_context(request, db)
    )


# --------------------------------------------------
# Отчёты
# --------------------------------------------------

@app.get("/reports")
def reports(
    request: Request,
    db: Session = Depends(get_db)
):
    return templates.TemplateResponse(
        request=request,
        name="reports.html",
        context=get_base_context(request, db)
    )
