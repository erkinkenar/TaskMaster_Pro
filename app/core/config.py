from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Proje Bilgileri
    PROJECT_NAME: str = "TaskMaster Pro"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"

    # Güvenlik ve JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Veritabanı ve Redis Linkleri
    DATABASE_URL: str
    REDIS_URL: str

    # Pydantic v2 ile .env dosyasını okuma ayarı
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        case_sensitive=True,
        extra="ignore"
    )

# Bu nesneyi diğer dosyalardan çağırıp ayarları kullanacağız
settings = Settings()