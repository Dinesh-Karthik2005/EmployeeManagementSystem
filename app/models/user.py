
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import get_db_connection


class User(UserMixin):

    def __init__(self, user_id, username, password_hash, role):
        self.id = user_id
        self.username = username
        self.password_hash = password_hash
        self.role = role

    def verify_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        return self.role == "Admin"


def get_user_by_id(user_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT user_id, username, password_hash, role
            FROM users
            WHERE user_id = %s
            """,
            (user_id,)
        )

        user_data = cursor.fetchone()

        if user_data:
            return User(
                user_data["user_id"],
                user_data["username"],
                user_data["password_hash"],
                user_data["role"]
            )

        return None

    finally:
        cursor.close()
        connection.close()


def get_user_by_username(username):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT user_id, username, password_hash, role
            FROM users
            WHERE username = %s
            """,
            (username,)
        )

        user_data = cursor.fetchone()

        if user_data:
            return User(
                user_data["user_id"],
                user_data["username"],
                user_data["password_hash"],
                user_data["role"]
            )

        return None

    finally:
        cursor.close()
        connection.close()


def create_user(username, password, role="Employee"):

    password_hash = generate_password_hash(password)

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO users (username, password_hash, role)
            VALUES (%s, %s, %s)
            """,
            (username, password_hash, role)
        )

        connection.commit()

    finally:
        cursor.close()
        connection.close()
