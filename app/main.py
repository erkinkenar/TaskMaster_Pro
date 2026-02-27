from contextlib import asynccontextmanager

import redis.asyncio as redis
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi_pagination import add_pagination

from app.api.v1.api import api_router
from app.core.config import settings
from app.core.logger import setup_logging

# Lifespan: Uygulama açılırken ve kapanırken çalışacak işlemler
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Loglama sistemini başlat
    setup_logging()
    
    # 2. Redis'e bağlan (İleride arka plan görevleri için açık tutuyoruz)
    redis_connection = redis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)
    
    yield # Uygulama bu satırda çalışmaya başlar
    
    # Uygulama kapanırken (Shutdown) yapılacaklar
    await redis_connection.close()


# FastAPI Ana Uygulama Tanımı
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS (Cross-Origin Resource Sharing) Ayarları
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Yazdığımız API yönlendiricilerini (Router) ana uygulamaya dahil et
app.include_router(api_router, prefix=settings.API_V1_STR)

# Pagination (Sayfalama) eklentisini aktif et
add_pagination(app)


# Basit bir "Sistem Çalışıyor mu?" kontrol noktası (Health Check)
@app.get("/health", tags=["System"])
async def health_check():
    """Load Balancer'lar ve Docker/Railway için sistemin ayakta olduğunu bildirir."""
    return {"status": "ok", "version": settings.VERSION, "environment": settings.ENVIRONMENT}