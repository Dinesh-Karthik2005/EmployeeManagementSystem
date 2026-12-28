
from unittest.mock import MagicMock, patch

import pytest

from app.models.user import (
    User,
    get_user_by_id,
    get_user_by_username,
    create_user,
    validate_user_details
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
    from werkzeug.security import generate_password_hash

    password_hash = generate_password_hash("TestPassword123")
    user = User(1, "dinesh", password_hash, "Admin")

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


# 12. Test valid user details
def test_validate_user_details_success():
    username = validate_user_details(
        "dinesh_123",
        "StrongPassword123",
        "Employee"
    )

    assert username == "dinesh_123"


# 13. Test username is stripped
def test_validate_user_details_strips_username():
    username = validate_user_details(
        "  dinesh  ",
        "StrongPassword123",
        "Employee"
    )

    assert username == "dinesh"


# 14. Test username too short
def test_validate_username_too_short():
    with pytest.raises(ValueError):
        validate_user_details("ab", "StrongPassword123", "Employee")


# 15. Test username too long
def test_validate_username_too_long():
    with pytest.raises(ValueError):
        validate_user_details("a" * 51, "StrongPassword123", "Employee")


# 16. Test invalid username characters
def test_validate_username_invalid_characters():
    with pytest.raises(ValueError):
        validate_user_details("dinesh@123", "StrongPassword123", "Employee")


# 17. Test non-string username
def test_validate_username_non_string():
    with pytest.raises(ValueError):
        validate_user_details(None, "StrongPassword123", "Employee")


# 18. Test short password
def test_validate_password_too_short():
    with pytest.raises(ValueError):
        validate_user_details("dinesh", "Short123", "Employee")


# 19. Test password without uppercase
def test_validate_password_missing_uppercase():
    with pytest.raises(ValueError):
        validate_user_details("dinesh", "strongpassword123", "Employee")


# 20. Test password without lowercase
def test_validate_password_missing_lowercase():
    with pytest.raises(ValueError):
        validate_user_details("dinesh", "STRONGPASSWORD123", "Employee")


# 21. Test password without number
def test_validate_password_missing_number():
    with pytest.raises(ValueError):
        validate_user_details("dinesh", "StrongPasswordABC", "Employee")


# 22. Test password too long
def test_validate_password_too_long():
    with pytest.raises(ValueError):
        validate_user_details("dinesh", "A" + "a" * 127 + "1", "Employee")


# 23. Test invalid role
def test_validate_user_invalid_role():
    with pytest.raises(ValueError):
        validate_user_details("dinesh", "StrongPassword123", "Manager")


# 24. Test non-string password
def test_validate_password_non_string():
    with pytest.raises(ValueError):
        validate_user_details("dinesh", None, "Employee")


# 25. Test invalid role type
def test_validate_user_role_non_string():
    with pytest.raises(ValueError):
        validate_user_details("dinesh", "StrongPassword123", None)
