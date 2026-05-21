from pydantic import BaseSettings

import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "Resume Genius"
    PROJECT_VERSION: str = "1.0.0"

    DATABASE_URL = os.getenv("DATABASE_URL")
    SECRET_KEY = os.getenv("SECRET_KEY")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
    
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # AI Provider Settings
    # Set the default provider. Can be "openai", "claude", "gemini", or "local".
    DEFAULT_AI_PROVIDER = os.getenv("DEFAULT_AI_PROVIDER", "local")
    
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


settings = Settings()
