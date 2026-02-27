from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config import settings

# Async motoru (engine) oluşturuyoruz
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=(settings.ENVIRONMENT == "development"), # Geliştirme ortamında SQL sorgularını terminale yazdırır
    future=True
)

# Async oturum fabrikası (Session factory)
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# FastAPI'nin veritabanına bağlanmak için kullanacağı Dependency fonksiyonu
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Her API isteğinde yeni bir veritabanı bağlantısı açar ve işlem bitince kapatır."""
    async with AsyncSessionLocal() as session:
        yield session