from pydantic_settings import BaseSettings
from pydantic import validator
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv(override=True)

class Settings(BaseSettings):
    """Application settings with validation."""

    # Database settings
    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB: str = "resume_analyzer"

    # Security settings
    SECRET_KEY: str = "replace_this_with_real_secret"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    GEMINI_API_KEY: Optional[str] = None

    # Email Settings
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_EMAIL: str = ""
    SMTP_APP_PASSWORD: str = ""

    # Application settings
    APP_NAME: str = "AI Resume Analyzer"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # File upload settings
    MAX_FILE_SIZE: int = 25 * 1024 * 1024  # 25MB
    ALLOWED_EXTENSIONS: str = ".pdf,.docx,.doc"

    # NLP settings
    SENTENCE_TRANSFORMER_MODEL: str = "all-MiniLM-L6-v2"
    SKILL_EXTRACTION_CONFIDENCE: float = 0.7

    # Rate limiting
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 100

    # Analytics settings
    ANALYTICS_RETENTION_DAYS: int = 365

    class Config:
        env_file = ".env"
        case_sensitive = True

    @validator('SECRET_KEY')
    def validate_secret_key(cls, v):
        """Warn if secret key is a placeholder."""
        if v in ("replace_this_with_real_secret", "super_secret_key_change_this"):
            import warnings
            warnings.warn(
                "Using a placeholder SECRET_KEY. Set a strong SECRET_KEY in .env for production.",
                UserWarning,
            )
        return v

    @validator('MONGO_URI')
    def validate_mongo_uri(cls, v):
        """Validate MongoDB URI format."""
        if not v.startswith(('mongodb://', 'mongodb+srv://')):
            raise ValueError('Invalid MongoDB URI format')
        return v

    @validator('ACCESS_TOKEN_EXPIRE_MINUTES')
    def validate_token_expiry(cls, v):
        """Validate token expiry is reasonable."""
        if v < 15:
            raise ValueError('Token expiry must be at least 15 minutes')
        if v > 60 * 24 * 7:  # 7 days
            raise ValueError('Token expiry cannot exceed 7 days')
        return v


# Create settings instance
settings = Settings()
