from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = Field("RiskPulse", env="APP_NAME")
    APP_VERSION: str = Field("0.1.0", env="APP_VERSION")
    ENV: str = Field("development", env="APP_ENV")

    # App host/port
    APP_HOST: str = Field("0.0.0.0", env="APP_HOST")
    APP_PORT: int = Field(8000, env="APP_PORT")
    # Comma-separated list or '*' for all
    ALLOWED_ORIGINS: str = Field("*", env="ALLOWED_ORIGINS")

    # Postgres
    POSTGRES_USER: str = Field("riskpulse", env="POSTGRES_USER")
    POSTGRES_PASSWORD: str = Field("riskpulse", env="POSTGRES_PASSWORD")
    POSTGRES_DB: str = Field("riskpulse", env="POSTGRES_DB")
    POSTGRES_HOST: str = Field("postgres", env="POSTGRES_HOST")
    POSTGRES_PORT: int = Field(5432, env="POSTGRES_PORT")

    # Redis
    REDIS_URL: str = Field("redis://redis:6379/0", env="REDIS_URL")

    class Config:
        env_file = ".env"


def get_settings() -> Settings:
    return Settings()
