
import mysql.connector

from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from app.config import Config


login_manager = LoginManager()
csrf = CSRFProtect()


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
