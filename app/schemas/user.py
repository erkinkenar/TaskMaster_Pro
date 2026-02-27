import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.user import RoleEnum


# 1. Ortak Özellikler (Hem veri alırken hem de verirken ortak olanlar)
class UserBase(BaseModel):
    # EmailStr sayesinde kullanıcı "test" yazarsa API otomatik hata fırlatır, gerçekten email olmasını zorunlu kılarız.
    email: EmailStr
    full_name: str | None = Field(default=None, max_length=255)


# 2. Kullanıcı Kayıt Olurken (Client'tan Bize Gelen Veri)
class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=40, description="Şifre en az 8 karakter olmalıdır.")


# 3. API'den Dışarıya Dönen Kullanıcı Verisi (BİZDEN Client'a Giden Veri)
class UserResponse(UserBase):
    id: uuid.UUID
    role: RoleEnum
    is_active: bool
    
    # model_config = ConfigDict(from_attributes=True) ayarı, SQLAlchemy (SQLModel) 
    # veritabanı objelerini Pydantic'in sorunsuzca okuyabilmesini sağlar.
    model_config = ConfigDict(from_attributes=True)


# 4. JWT Token Şemaları (Giriş yapıldığında dönecek veri)
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenPayload(BaseModel):
    sub: str | None = None
    type: str | None = None