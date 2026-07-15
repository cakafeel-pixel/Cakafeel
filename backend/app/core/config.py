"""
GST Notice Monitoring System
Core configuration and settings
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "GST Notice Monitor"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = "CHANGE-THIS-TO-A-RANDOM-SECRET-KEY-IN-PRODUCTION"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://gst_user:gst_pass@localhost:5432/gst_monitor"
    DATABASE_POOL_SIZE: int = 10

    # Encryption key for client passwords (32 bytes base64)
    ENCRYPTION_KEY: str = "CHANGE-THIS-32-BYTE-BASE64-KEY-FOR-PRODUCTION"

    # JWT
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    # GST Portal
    GST_PORTAL_URL: str = "https://services.gst.gov.in/services/login"
    CAPTCHA_WAIT_TIMEOUT: int = 120  # seconds to wait for human CAPTCHA entry
    BROWSER_TIMEOUT: int = 30000    # ms

    # Downloads
    DOWNLOADS_BASE_PATH: str = "./downloads"

    # AI Analysis
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    AI_PROVIDER: str = "anthropic"  # "openai" or "anthropic"

    # Email Alerts
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    ALERT_FROM_EMAIL: str = ""

    # Telegram Alerts
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""

    # Scheduler
    DAILY_SCAN_HOUR: int = 8         # 8 AM
    DAILY_SCAN_MINUTE: int = 0
    DIGEST_HOUR: int = 7             # 7 AM digest
    DIGEST_MINUTE: int = 30

    # Playwright
    CHROMIUM_EXECUTABLE: str = ""    # Leave empty to use playwright's bundled
    BROWSER_HEADLESS: bool = False   # False = visible browser for CAPTCHA

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()
