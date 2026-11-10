
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase


# Определяем путь к базе данных в корне проекта
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_URL = f"sqlite:///{BASE_DIR / 'app.db'}"


# Создаём движок SQLAlchemy
# check_same_thread=False позволяет использовать SQLite с FastAPI
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False
)


# Создаём фабрику сессий для работы с базой данных
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Базовый класс для всех моделей базы данных
class Base(DeclarativeBase):
    pass


# Dependency для получения сессии базы данных в FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        # Закрываем соединение после выполнения запроса
        db.close()


# Функция создания всех таблиц базы данных
def init_db():
    # Импортируем модели, чтобы SQLAlchemy зарегистрировал их
    from app import models

    # Создаём таблицы, которых ещё нет в базе данных
    Base.metadata.create_all(bind=engine)
