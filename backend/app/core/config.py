import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "Resume Genius"
    PROJECT_VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./resume_genius.db")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
    
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # AI Provider: Local provider (no API keys required)
    DEFAULT_AI_PROVIDER = "local"


settings = Settings()
