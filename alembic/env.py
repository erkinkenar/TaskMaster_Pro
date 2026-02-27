import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config
from sqlmodel import SQLModel

from alembic import context
from app.core.config import settings

# COK ONEMLI: Alembic'in tablolari bulabilmesi icin modellerimizi buraya import etmeliyiz
from app.models import Task, User  # noqa

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# SQLAlchemy yerine SQLModel'in metadata'sini hedef gosteriyoruz
target_metadata = SQLModel.metadata

def run_migrations_offline() -> None:
    """Veritabanina baglanmadan, sadece SQL ciktilari uretmek icin (Offline Mod)"""
    url = settings.DATABASE_URL
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()

def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()

async def run_async_migrations() -> None:
    """Gercek veritabanina baglanip tablolari olusturacak olan Asenkron fonksiyon"""
    # Veritabani URL'imizi guvenlik icin .env dosyasindan cekip Alembic'e veriyoruz
    configuration = config.get_section(config.config_ini_section, {})
    configuration["sqlalchemy.url"] = settings.DATABASE_URL
    
    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()

def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()