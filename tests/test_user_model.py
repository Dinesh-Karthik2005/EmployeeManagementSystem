
from unittest.mock import MagicMock, patch

from app.models.user import (
    User,
    get_user_by_id,
    get_user_by_username,
    create_user
)


# 1. Test User initialization
def test_user_initialization():
    user = User(1, "dinesh", "hashed_password", "Admin")

    assert user.id == 1
    assert user.username == "dinesh"
    assert user.password_hash == "hashed_password"
    assert user.role == "Admin"


# 2. Test correct password
def test_verify_password_success():
    user = User(
        1,
        "dinesh",
        "scrypt:32768:8:1$example$invalid_hash",
        "Admin"
    )

    from werkzeug.security import generate_password_hash
    user.password_hash = generate_password_hash("TestPassword123")

    assert user.verify_password("TestPassword123") is True


# 3. Test incorrect password
def test_verify_password_failure():
    from werkzeug.security import generate_password_hash

    password_hash = generate_password_hash("CorrectPassword123")
    user = User(1, "dinesh", password_hash, "Employee")

    assert user.verify_password("WrongPassword123") is False


# 4. Test admin role
def test_is_admin_true():
    user = User(1, "admin", "hash", "Admin")

    assert user.is_admin() is True


# 5. Test employee role
def test_is_admin_false():
    user = User(2, "employee", "hash", "Employee")

    assert user.is_admin() is False


# 6. Test get user by ID successfully
@patch("app.models.user.get_db_connection")
def test_get_user_by_id_success(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    cursor.fetchone.return_value = {
        "user_id": 1,
        "username": "dinesh",
        "password_hash": "hashed_password",
        "role": "Admin"
    }

    user = get_user_by_id(1)

    assert user is not None
    assert user.id == 1
    assert user.username == "dinesh"
    assert user.role == "Admin"

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 7. Test get user by ID when not found
@patch("app.models.user.get_db_connection")
def test_get_user_by_id_not_found(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.fetchone.return_value = None

    user = get_user_by_id(999)

    assert user is None

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 8. Test get user by username successfully
@patch("app.models.user.get_db_connection")
def test_get_user_by_username_success(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    cursor.fetchone.return_value = {
        "user_id": 1,
        "username": "dinesh",
        "password_hash": "hashed_password",
        "role": "Admin"
    }

    user = get_user_by_username("dinesh")

    assert user is not None
    assert user.id == 1
    assert user.username == "dinesh"
    assert user.role == "Admin"

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 9. Test get user by username when not found
@patch("app.models.user.get_db_connection")
def test_get_user_by_username_not_found(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.fetchone.return_value = None

    user = get_user_by_username("unknown_user")

    assert user is None

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 10. Test create user successfully
@patch("app.models.user.get_db_connection")
def test_create_user_success(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    create_user("dinesh", "TestPassword123", "Admin")

    cursor.execute.assert_called_once()

    query, values = cursor.execute.call_args.args

    assert "INSERT INTO users" in query
    assert values[0] == "dinesh"
    assert values[1] != "TestPassword123"
    assert values[2] == "Admin"

    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 11. Test create user with default Employee role
@patch("app.models.user.get_db_connection")
def test_create_user_default_role(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    create_user("new_employee", "TestPassword123")

    query, values = cursor.execute.call_args.args

    assert values[0] == "new_employee"
    assert values[2] == "Employee"
    assert values[1] != "TestPassword123"

    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()
