
import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:

    # Application security
    SECRET_KEY = os.getenv("SECRET_KEY")

    if not SECRET_KEY:
        raise RuntimeError(
            "SECRET_KEY is missing. Please configure it in your .env file."
        )

    # MySQL database configuration
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_USER = os.getenv("MYSQL_USER")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE")

    if not all([MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE]):
        raise RuntimeError(
            "Database configuration is incomplete. "
            "Check your .env file."
        )

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = (
        os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
    )

    # Session expires after 30 minutes
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)

    # Disable browser caching of sensitive responses
    SESSION_REFRESH_EACH_REQUEST = True
