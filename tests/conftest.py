import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.main import app

# Normal veritabanı ismimizi (_test) ekleyerek Test veritabanına çeviriyoruz
TEST_DATABASE_URL = settings.DATABASE_URL.replace("/taskmaster", "/taskmaster_test")

# ÇÖZÜM BURADA: poolclass=NullPool diyerek bağlantı havuzunu testler için iptal ediyoruz.
# Böylece her test yepyeni, bağımsız ve çakışmayan bir bağlantı alır.
engine = create_async_engine(TEST_DATABASE_URL, echo=False, poolclass=NullPool)
TestingSessionLocal = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_db():
    """Tüm testler başlamadan önce tabloları oluşturur, testler bitince her şeyi siler."""
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)
        await conn.run_sync(SQLModel.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def client():
    """Sistemimizi tarayıcı gibi test etmemizi sağlayan Sanal İstemci (Client)."""
    
    # Her API isteğinde sıfırdan yeni bir oturum açar
    async def override_get_db():
        async with TestingSessionLocal() as session:
            yield session
            
    app.dependency_overrides[get_db] = override_get_db
    
    # Test istemcisini oluştur
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
        
    app.dependency_overrides.clear()