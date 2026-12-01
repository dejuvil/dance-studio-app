
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Integer,
    String
)

from app.database.database import Base


class User(Base):
    __tablename__ = "users"

    # Уникальный идентификатор пользователя
    id = Column(Integer, primary_key=True, index=True)

    # Логин для входа
    username = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    # Имя (для совместимости со старой базой)
    first_name = Column(
        String(100),
        nullable=False,
        default=""
    )

    # Фамилия (для совместимости со старой базой)
    last_name = Column(
        String(100),
        nullable=False,
        default=""
    )

    # Хеш пароля
    password_hash = Column(
        String(255),
        nullable=False
    )

    # Роль: admin или client
    role = Column(
        String(20),
        nullable=False,
        default="client"
    )

    # Полное имя пользователя
    full_name = Column(
        String(150),
        nullable=False,
        default=""
    )

    # Электронная почта
    email = Column(
        String(150),
        nullable=False,
        default=""
    )

    # Номер телефона
    phone = Column(
        String(30),
        nullable=True
    )

    # Активен ли аккаунт
    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    # Дата создания аккаунта
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    def __repr__(self):
        return (
            f"<User(id={self.id}, "
            f"username='{self.username}', "
            f"role='{self.role}')>"
        )
