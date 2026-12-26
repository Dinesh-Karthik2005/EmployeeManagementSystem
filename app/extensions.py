
import mysql.connector

from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from app.config import Config

login_manager = LoginManager()
csrf = CSRFProtect()


def get_db_connection():

    connection = mysql.connector.connect(
        host=Config.MYSQL_HOST,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE
    )

    return connection
