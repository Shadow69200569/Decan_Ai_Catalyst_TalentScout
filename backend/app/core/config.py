"""Application configuration."""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    APP_NAME: str = "AI Talent Scout"
    APP_VERSION: str = "1.0.0"
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    MODE: str = os.getenv("MODE", "demo")  # "demo" or "llm"
    CORS_ORIGINS: list = ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]

    @property
    def is_demo(self) -> bool:
        return self.MODE == "demo" or not self.OPENAI_API_KEY or self.OPENAI_API_KEY == "your-api-key-here"


settings = Settings()
