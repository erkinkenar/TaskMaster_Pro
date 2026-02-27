import uuid
from enum import Enum

from sqlmodel import Field, SQLModel


class RoleEnum(str, Enum):
    """Sistemdeki RBAC (Role-Based Access Control) için yetki rolleri"""
    ADMIN = "admin"
    USER = "user"


class User(SQLModel, table=True):
    """PostgreSQL'deki 'users' tablomuzu temsil eden model"""
    __tablename__ = "users"

    # id: Güvenlik için sıralı sayılar yerine eşsiz bir UUID (Örn: 550e8400-e29b-41d4-a716-446655440000) kullanıyoruz
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, index=True)
    
    email: str = Field(unique=True, index=True, max_length=255)
    hashed_password: str = Field(max_length=255)
    full_name: str | None = Field(default=None, max_length=255)
    
    # Kullanıcı rolü (Varsayılan olarak herkes 'user' başlar)
    role: RoleEnum = Field(default=RoleEnum.USER)
    
    # Kullanıcı hesabını dondurmak/silmek yerine bu değeri False yapacağız (Soft delete mantığı)
    is_active: bool = Field(default=True)