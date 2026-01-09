import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration."""

    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql://digest:digest@localhost:5432/daily_digest'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # API Keys
    XAI_API_KEY = os.getenv('XAI_API_KEY', '')
    RESEND_API_KEY = os.getenv('RESEND_API_KEY', '')

    # App settings
    APP_URL = os.getenv('APP_URL', 'http://localhost:3000')
    FROM_EMAIL = os.getenv('FROM_EMAIL', 'Daily Digest <digest@yourdomain.com>')

    # Secret key for sessions (if needed)
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
