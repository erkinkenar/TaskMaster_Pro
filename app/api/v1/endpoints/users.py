from typing import Any

from fastapi import APIRouter, HTTPException, status
from fastapi_pagination import Page
from fastapi_pagination.ext.sqlmodel import paginate
from sqlmodel import select

from app.crud.user import user as crud_user
from app.dependencies.deps import ActiveAdmin, ActiveUser, SessionDep
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse

router = APIRouter()

@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(session: SessionDep, user_in: UserCreate) -> Any:
    """
    Yeni bir kullanıcı kaydı (Sign Up) oluşturur. Sistem dışından herkese açıktır.
    """
    # Email daha önce alınmış mı kontrol et
    user = await crud_user.get_by_email(session, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bu email adresi ile zaten bir hesap mevcut.",
        )
        
    user = await crud_user.create(session, obj_in=user_in)
    return user


@router.get("/me", response_model=UserResponse)
async def read_user_me(current_user: ActiveUser) -> Any:
    """
    Giriş yapmış olan kullanıcının kendi profil bilgilerini getirir.
    'ActiveUser' bağımlılığı sayesinde token'ı olmayan kimse buraya giremez.
    """
    return current_user


@router.get("/", response_model=Page[UserResponse])
async def read_users(session: SessionDep, current_user: ActiveAdmin) -> Any:
    """
    (Sadece Admin) Sistemdeki tüm kullanıcıları sayfalanmış (Pagination) olarak getirir.
    'ActiveAdmin' bağımlılığı sayesinde sadece yetkili kişiler bu listeyi görebilir.
    """
    return await paginate(session, select(User))