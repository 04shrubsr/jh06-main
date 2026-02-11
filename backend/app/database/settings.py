import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    secret_key: str

    class Config:
        # Absolute path to .env relative to this file
        env_file = os.path.join(os.path.dirname(__file__), "..", "..", ".env")


settings = Settings()
