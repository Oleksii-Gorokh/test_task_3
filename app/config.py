from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    HOST: str = "0.0.0.0"
    PORT: int = 5000
    LOG_LEVEL: str = "INFO"
    HEADLESS: bool = True

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
