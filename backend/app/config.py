from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    """
    All application settings are read from environment variables.
    If a .env file exists in the backend directory, it is loaded automatically.
    """
    # Database
    DATABASE_TYPE: str = "sqlite"
    DATABASE_URL: str = "sqlite:///./placement.db"
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_NAME: str = "placement_db"
    DB_USER: str = "root"
    DB_PASSWORD: str = ""

    # JWT
    SECRET_KEY: str = "changeme"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # ML
    MODELS_DIR: str = "../models"
    PRODUCTION_MODEL_PATH: str = "../models/production/pipeline.joblib"

    # App
    APP_ENV: str = "development"
    DEBUG: bool = True
    ALLOWED_ORIGINS: list[str] = ["http://localhost:5173"]

    def get_database_url(self) -> str:
        if self.DATABASE_TYPE == "mysql" or self.DATABASE_URL.startswith("mysql"):
            return (
                f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            )
        return self.DATABASE_URL

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache()
def get_settings() -> Settings:
    """
    Return a cached Settings instance.
    Using lru_cache means Settings is only instantiated once per process.
    """
    return Settings()


settings = get_settings()

