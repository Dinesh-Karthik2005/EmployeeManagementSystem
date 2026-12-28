
import pytest
from unittest.mock import MagicMock, patch

import mysql.connector
from mysql.connector import errorcode

from app.models import employee


# 1. CREATE TESTS

@patch("app.models.employee.get_db_connection")
def test_add_employee_success(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    result = employee.add_employee(
        "John", "Doe", "john@example.com", "9876543210",
        "Developer", 2, "2026-01-01", 30000
    )

    assert result == "Employee added successfully!"
    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.employee.get_db_connection")
def test_add_employee_duplicate_email(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    cursor.execute.side_effect = mysql.connector.IntegrityError(
        msg="Duplicate email",
        errno=errorcode.ER_DUP_ENTRY
    )

    with pytest.raises(ValueError, match="already registered"):
        employee.add_employee(
            "John", "Doe", "john@example.com", "9876543210",
            "Developer", 2, "2026-01-01", 30000
        )

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.employee.get_db_connection")
def test_add_employee_reraises_unexpected_integrity_error(
    mock_connection
):
    connection = MagicMock()
    cursor = MagicMock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    database_error = mysql.connector.IntegrityError(
        msg="Unexpected integrity error",
        errno=9999
    )

    cursor.execute.side_effect = database_error

    with pytest.raises(mysql.connector.IntegrityError) as exc_info:
        employee.add_employee(
            "John", "Doe", "john@example.com", "9876543210",
            "Developer", 2, "2026-01-01", 30000
        )

    assert exc_info.value is database_error
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 2. READ TESTS

@patch("app.models.employee.get_db_connection")
def test_get_all_employees(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    expected = [
        {"employee_id": 1, "first_name": "John"}
    ]
    cursor.fetchall.return_value = expected

    result = employee.get_all_employees()

    assert result == expected
    connection.cursor.assert_called_once_with(dictionary=True)
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.employee.get_db_connection")
def test_get_employee_by_id(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    expected = {"employee_id": 1, "first_name": "John"}
    cursor.fetchone.return_value = expected

    result = employee.get_employee_by_id(1)

    assert result == expected
    cursor.execute.assert_called_once()
    assert cursor.execute.call_args.args[1] == (1,)
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 3. UPDATE TESTS

@patch("app.models.employee.get_db_connection")
def test_update_employee_success(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.rowcount = 1

    result = employee.update_employee(
        1, "John", "Doe", "john@example.com",
        "9876543210", "Developer", 2,
        "2026-01-01", 35000
    )

    assert result == 1
    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.employee.get_db_connection")
def test_update_employee_duplicate_email(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    cursor.execute.side_effect = mysql.connector.IntegrityError(
        msg="Duplicate email",
        errno=errorcode.ER_DUP_ENTRY
    )

    with pytest.raises(ValueError, match="already registered"):
        employee.update_employee(
            1, "John", "Doe", "john@example.com",
            "9876543210", "Developer", 2,
            "2026-01-01", 35000
        )

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.employee.get_db_connection")
def test_update_employee_reraises_unexpected_integrity_error(
    mock_connection
):
    connection = MagicMock()
    cursor = MagicMock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    database_error = mysql.connector.IntegrityError(
        msg="Unexpected integrity error",
        errno=9999
    )

    cursor.execute.side_effect = database_error

    with pytest.raises(mysql.connector.IntegrityError) as exc_info:
        employee.update_employee(
            1, "John", "Doe", "john@example.com",
            "9876543210", "Developer", 2,
            "2026-01-01", 35000
        )

    assert exc_info.value is database_error
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 4. DELETE TEST

@patch("app.models.employee.get_db_connection")
def test_delete_employee(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.rowcount = 1

    result = employee.delete_employee(1)

    assert result == 1
    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 5. DASHBOARD COUNT TESTS

@patch("app.models.employee.get_db_connection")
def test_get_employee_count(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.fetchone.return_value = (5,)

    result = employee.get_employee_count()

    assert result == 5
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.employee.get_db_connection")
def test_get_department_count(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.fetchone.return_value = (4,)

    result = employee.get_department_count()

    assert result == 4
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.employee.get_db_connection")
def test_get_pending_leave_count(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.fetchone.return_value = (2,)

    result = employee.get_pending_leave_count()

    assert result == 2
    cursor.close.assert_called_once()
    connection.close.assert_called_once()
