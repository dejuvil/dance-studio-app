from passlib.context import CryptContext


# Настройки хеширования паролей
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_password(password: str) -> str:
    """
    Преобразует пароль в безопасный хеш.
    """
    return pwd_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """
    Проверяет пароль пользователя.
    """
    return pwd_context.verify(
        plain_password,
        hashed_password
    )