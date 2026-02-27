from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from pydantic import ValidationError
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.crud.user import user as crud_user
from app.models.user import RoleEnum, User
from app.schemas.user import TokenPayload

# OAuth2 şeması: Kullanıcıların token almak için hangi URL'ye gideceğini FastAPI'ye (ve Swagger UI'a) söyler
reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login"
)

# Python 3.12 standartlarına (Annotated) uygun, tekrar kullanılabilir bağımlılık tipleri
SessionDep = Annotated[AsyncSession, Depends(get_db)]
TokenDep = Annotated[str, Depends(reusable_oauth2)]


async def get_current_user(session: SessionDep, token: TokenDep) -> User:
    """
    Her istekte (Request) gelen Token'ı okur, içindeki kullanıcının ID'sini (sub) çıkarır
    ve veritabanından bu kullanıcıyı bulup geri döndürür. Token sahteyse veya süresi dolmuşsa HTTP 403 fırlatır.
    """
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        # TokenPayload şemamızla içindeki veriyi doğruluyoruz
        token_data = TokenPayload(**payload)
        
        # Token içinde ID yoksa geçersizdir
        if token_data.sub is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Token içinde kullanıcı kimliği bulunamadı.",
            )
            
    except (JWTError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Geçersiz kimlik doğrulama bilgileri.",
        )
        
    # Kullanıcıyı veritabanında ara
    user = await crud_user.get(db=session, id=token_data.sub)
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı.")
        
    return user


# Bağımlılık Zinciri 1: Geçerli ve giriş yapmış herhangi bir kullanıcı
CurrentUser = Annotated[User, Depends(get_current_user)]


def get_current_active_user(current_user: CurrentUser) -> User:
    """Kullanıcının hesabı silinmiş (is_active=False) veya dondurulmuş mu diye kontrol eder."""
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Pasif kullanıcı hesabı.")
    return current_user


# Bağımlılık Zinciri 2: Hesabı aktif olan standart bir kullanıcı
ActiveUser = Annotated[User, Depends(get_current_active_user)]


def get_current_active_admin(current_user: CurrentUser) -> User:
    """Sadece 'Admin' rolüne sahip olanların geçmesine izin verir (RBAC)."""
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Pasif kullanıcı hesabı.")
    if current_user.role != RoleEnum.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu işlem için yeterli yetkiniz (Admin) yok.",
        )
    return current_user


# Bağımlılık Zinciri 3: Hesabı aktif olan bir Admin
ActiveAdmin = Annotated[User, Depends(get_current_active_admin)]