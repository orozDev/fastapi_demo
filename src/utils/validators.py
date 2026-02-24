import re
from pydantic import AfterValidator
from pydantic_core import PydanticCustomError
from typing_extensions import Annotated


EMAIL_REGEX = re.compile(
    r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
)


def validate_email(value: str) -> str:
    if not EMAIL_REGEX.match(value):
        raise ValueError('Некорректный формат электронной почты')
    return value


EmailField = Annotated[str, AfterValidator(validate_email)]


PASSWORD_REGEX = re.compile(
    r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*()_\-+=]).{8,}$"
)


def validate_password(value: str) -> str:
    if len(value) < 8:
        raise PydanticCustomError(
            "password_too_short",
            "Пароль должен содержать минимум 8 символов"
        )

    if not PASSWORD_REGEX.match(value):
        raise PydanticCustomError(
            "password_weak",
            "Пароль должен содержать заглавную букву, строчную букву, цифру и специальный символ"
        )

    return value


PasswordField = Annotated[str, AfterValidator(validate_password)]


PHONE_REGEX = re.compile(
    r'^\+?996\s?(?:\(\d{3}\)\s?|\d{3})?\s?\d{3}\s?\d{3}$'
)


def validate_phone(value: str) -> str:
    value = value.strip()

    if not PHONE_REGEX.match(value):
        raise PydanticCustomError(
            "phone_invalid",
            "Некорректный формат номера телефона. Пример: +996700123456"
        )

    # Нормализация — приводим к формату +996XXXXXXXXX
    digits = re.sub(r"\D", "", value)

    if digits.startswith("996"):
        normalized = f"+{digits}"
    else:
        normalized = f"+996{digits}"

    return normalized


PhoneField = Annotated[str, AfterValidator(validate_phone)]


