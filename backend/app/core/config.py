from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    # App
    APP_NAME: str = "AI Thumbnail Generator"
    DEBUG: bool = False

    # MongoDB
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "thumbnail_generator"

    # Gemini
    GEMINI_API_KEY: str

    # Image settings
    TEMP_IMAGE_DIR: str = "temp_images"
    MAX_IMAGES_PER_REQUEST: int = 4

    # YouTube
    YOUTUBE_API_KEY: Optional[str] = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
