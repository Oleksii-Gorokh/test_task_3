import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    HOST: str = "0.0.0.0"
    PORT: int = 5000
    LOG_LEVEL: str = "INFO"
    HEADLESS: bool = True

    class Config:
        env_file = ".env"

settings = Settings()
