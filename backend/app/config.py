import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_ANON_KEY: str = os.getenv("SUPABASE_ANON_KEY", "")
    SUPABASE_SERVICE_ROLE_KEY: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    SUPABASE_BUCKET_FOTOS: str = os.getenv("SUPABASE_BUCKET_FOTOS", "oficina-fotos")
    ALLOWED_ORIGINS: str = os.getenv("ALLOWED_ORIGINS", "*")
    API_PREFIX: str = "/api/v1"

    class Config:
        env_file = ".env"


settings = Settings()
