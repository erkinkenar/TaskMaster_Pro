import pytest
from httpx import AsyncClient

# Bu dosyadaki tüm testlerin asenkron çalışacağını belirtiyoruz
pytestmark = pytest.mark.asyncio


async def test_user_signup(client: AsyncClient):
    """Kullanıcı kayıt (Sign Up) test senaryosu"""
    response = await client.post(
        "/api/v1/users/signup",
        json={
            "email": "test@example.com",
            "full_name": "Test Kullanici",
            "password": "secretpassword123"
        },
    )
    assert response.status_code == 201
    
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data
    # Güvenlik Testi: Pydantic şemamızın şifreyi dışarı sızdırmadığından emin oluyoruz!
    assert "password" not in data  


async def test_user_login(client: AsyncClient):
    """Kullanıcı giriş (Login) ve Token alma test senaryosu"""
    # 1. Önce kullanıcıyı oluştur
    await client.post(
        "/api/v1/users/signup",
        json={
            "email": "login@example.com",
            "full_name": "Login Test",
            "password": "loginpassword123"
        },
    )

    # 2. Aynı bilgilerle giriş yapmayı dene
    response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "login@example.com",
            "password": "loginpassword123"
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    # 3. Giriş başarılı mı ve Token geldi mi kontrol et
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"