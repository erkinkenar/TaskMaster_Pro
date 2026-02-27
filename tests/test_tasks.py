import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio

async def test_task_crud_operations(client: AsyncClient):
    """Kullanıcının görev oluşturma, okuma ve silme işlemlerini test eder."""
    # 1. Kullanıcı oluştur ve Token al
    await client.post("/api/v1/users/signup", json={"email": "crud@example.com", "password": "testpassword"})
    login_res = await client.post("/api/v1/auth/login", data={"username": "crud@example.com", "password": "testpassword"})
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Yeni Görev Oluştur
    create_res = await client.post(
        "/api/v1/tasks/",
        json={"title": "Almanya Mülakatına Hazırlan", "priority": "high"},
        headers=headers
    )
    assert create_res.status_code == 201
    task_id = create_res.json()["id"]

    # 3. Görevleri Listele
    list_res = await client.get("/api/v1/tasks/", headers=headers)
    assert list_res.status_code == 200
    assert list_res.json()["items"][0]["title"] == "Almanya Mülakatına Hazırlan"

    # 4. Görevi Sil
    del_res = await client.delete(f"/api/v1/tasks/{task_id}", headers=headers)
    assert del_res.status_code == 204


async def test_task_security_others_task(client: AsyncClient):
    """Bir kullanıcının başkasının görevine erişemediğini test eder."""
    # 1. Birinci kullanıcıyı oluştur ve görev ekle
    await client.post("/api/v1/users/signup", json={"email": "user1@example.com", "password": "password1"})
    login1 = await client.post("/api/v1/auth/login", data={"username": "user1@example.com", "password": "password1"})
    headers1 = {"Authorization": f"Bearer {login1.json().get('access_token')}"}
    
    task_res = await client.post("/api/v1/tasks/", json={"title": "Gizli Görev"}, headers=headers1)
    task_id = task_res.json()["id"]

    # 2. İkinci kullanıcıyı oluştur ve onun adına giriş yap
    await client.post("/api/v1/users/signup", json={"email": "hacker@example.com", "password": "password2"})
    login2 = await client.post("/api/v1/auth/login", data={"username": "hacker@example.com", "password": "password2"})
    headers2 = {"Authorization": f"Bearer {login2.json().get('access_token')}"}

    # 3. Hacker (İkinci kullanıcı), birinci kullanıcının görevini silmeye çalışsın
    steal_res = await client.delete(f"/api/v1/tasks/{task_id}", headers=headers2)
    
    # Güvenlik duvarımız işe yaramalı ve 403 (Yasak) dönmeli!
    assert steal_res.status_code == 403