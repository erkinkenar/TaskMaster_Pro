from fastapi import APIRouter

# Yazdığımız API dosyalarını (endpoint'leri) içeri aktarıyoruz
from app.api.v1.endpoints import auth, tasks, users

# Ana bir router (yönlendirici) oluşturuyoruz
api_router = APIRouter()

# Alt router'ları kendi yolları (prefix) ve etiketleri (tags - Swagger UI için) ile ekliyoruz
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])

# Artık /api/v1/auth/login veya /api/v1/tasks gibi adreslerimiz çalışmaya hazır!