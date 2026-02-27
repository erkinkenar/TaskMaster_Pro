from datetime import datetime, timedelta, timezone
from typing import Any

from jose import jwt
from passlib.context import CryptContext

from app.core.config import settings

# Bcrypt algoritmasını kullanacağımızı belirtiyoruz
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_access_token(subject: str | Any, expires_delta: timedelta | None = None) -> str:
    """Kullanıcı giriş yaptığında ona verilecek anahtarı (JWT) üretir."""
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def create_refresh_token(subject: str | Any, expires_delta: timedelta | None = None) -> str:
    """Anahtarın süresi dolduğunda yenisini almak için kullanılacak uzun ömürlü anahtarı üretir."""
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Kullanıcının girdiği şifre ile veritabanındaki hashlenmiş şifreyi karşılaştırır."""
    # ÇÖZÜM: Bcrypt 72 byte limitini aşmamak için düz şifreyi [:72] ile kırpıyoruz
    return pwd_context.verify(plain_password[:72], hashed_password)

def get_password_hash(password: str) -> str:
    """Yeni kayıt olan kullanıcının şifresini geri döndürülemez şekilde kriptolar."""
    # ÇÖZÜM: Bcrypt 72 byte limitini aşmamak için gelen şifreyi [:72] ile kırpıyoruz
    return pwd_context.hash(password[:72])