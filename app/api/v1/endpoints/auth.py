from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core import security
from app.crud.user import user as crud_user
from app.dependencies.deps import SessionDep
from app.schemas.user import Token

router = APIRouter()

@router.post("/login", response_model=Token)
async def login_access_token(
    session: SessionDep, 
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()]
) -> Any:
    """
    Kullanıcı girişi yapar. Email ve şifre doğrulanırsa Access Token ve Refresh Token döner.
    Swagger UI bu yapıyı (OAuth2PasswordRequestForm) otomatik olarak tanır ve "Authorize" butonu ekler.
    """
    # form_data.username aslında bizim email adresimizdir (OAuth2 standardı gereği adı username'dir)
    user = await crud_user.authenticate(
        session, email=form_data.username, password=form_data.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Hatalı email adresi veya şifre girdiniz."
        )
    elif not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Bu kullanıcının hesabı pasif durumdadır."
        )
        
    return {
        "access_token": security.create_access_token(user.id),
        "refresh_token": security.create_refresh_token(user.id),
        "token_type": "bearer",
    }