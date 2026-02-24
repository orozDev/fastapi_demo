from typing import Optional

from pydantic import BaseModel, Field

from src.apps.user.models import UserRole
from src.utils import validators


class UserSchema(BaseModel):
    id: int = Field(description='ID of the user')
    avatar: Optional[str] = Field(description='Simple profile image, not required.')
    phone: str = Field(description='Unique phone number, only one unique phone can be registered for one user.')
    email: Optional[str] = Field(description='Unique email, not required')
    first_name: str = Field(description='User\'s first name')
    last_name: str = Field(description='User\'s last name')
    role: UserRole = Field(description='User\'s role. User and Admin roles are available.')
    is_active: bool = Field(description='Defines activity of the user, if it\'s false user aren\'t able log in.')


class CreateUserSchema(BaseModel):
    avatar: Optional[str] = Field(max_length=500, description='Simple profile image, not required.')
    phone: validators.PhoneField = Field(
        description='Unique phone number, only one unique phone can be registered for one user.')
    email: Optional[validators.EmailField] = Field(description='Unique email, not required')
    password: validators.PasswordField = Field(
        description='Make a password that contains at least one symbol, digit and upper letter. Min length 8 characters')
    first_name: str = Field(max_length=50, description='User\'s first name')
    last_name: str = Field(max_length=50, description='User\'s last name')
    role: UserRole = Field(max_length=20, description='User\'s role. User nad Admin roles are available.')


class UpdateUserSchema(BaseModel):
    avatar: Optional[str] = Field(max_length=500, description='Simple profile image, not required.')
    phone: Optional[validators.PhoneField] = Field(
        description='Unique phone number, only one unique phone can be registered for one user.')
    email: Optional[validators.EmailField] = Field(description='Unique email, not required')
    password: [validators.PasswordField] = Field(
        description='Make a password that contains at least one symbol, digit and upper letter. Min length 8 characters')
    first_name: Optional[str] = Field(max_length=50, description='User\'s first name')
    last_name: Optional[str] = Field(max_length=50, description='User\'s last name')
    role: Optional[UserRole] = Field(max_length=20, description='User\'s role. User nad Admin roles are available.')
