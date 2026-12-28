
import mysql.connector

from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from app.config import Config


login_manager = LoginManager()
csrf = CSRFProtect()

# Rate limiter for protecting application endpoints.
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[],
    storage_uri="memory://"
)


def get_db_connection():

    try:
        connection = mysql.connector.connect(
            host=Config.MYSQL_HOST,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DATABASE,
            connection_timeout=10
        )

        return connection

    except mysql.connector.Error:
        # Allow the application layer to handle database errors.
        raise
