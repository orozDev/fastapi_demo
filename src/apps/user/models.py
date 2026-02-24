from typing import List, Tuple, Optional
from sqlalchemy import String, Boolean, Enum
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column
from enum import Enum as PyEnum

from src.packages.models import BaseWithTimeStamps


class UserRole(str, PyEnum):
    ADMIN = 'admin'
    USER = 'user'

    @classmethod
    def choices(cls) -> List[Tuple[str, str]]:
        return [(role.value, role.name.title()) for role in cls]

    @classmethod
    def values(cls) -> List[str]:
        return [role.value for role in cls]


class User(BaseWithTimeStamps):
    avatar: Mapped[Optional[str]] = mapped_column(String(500))

    phone: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    email: Mapped[Optional[str]] = mapped_column(String(50), unique=True)

    password: Mapped[str] = mapped_column(String(255))

    first_name: Mapped[str] = mapped_column(String(50))
    last_name: Mapped[str] = mapped_column(String(50))

    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole),
        default=UserRole.USER,
        server_default=UserRole.USER.value
    )

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")

    @hybrid_property
    def full_name(self) -> str:
        return f'{self.first_name} {self.last_name}'


    def __repr__(self) -> str:
        return f'<User(id={self.id}, phone={self.phone}, name={self.full_name})>'
