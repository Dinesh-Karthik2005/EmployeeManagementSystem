
import pytest
import mysql.connector
from mysql.connector import errorcode
from unittest.mock import MagicMock, patch

from app.models import department


# 1. VALIDATION TESTS

def test_validate_department_name_success():
    result = department.validate_department_name("  IT Department  ")
    assert result == "IT Department"


def test_validate_department_name_empty():
    with pytest.raises(ValueError, match="required"):
        department.validate_department_name("")


def test_validate_department_name_spaces():
    with pytest.raises(ValueError, match="required"):
        department.validate_department_name("   ")


def test_validate_department_name_too_long():
    name = "A" * 101

    with pytest.raises(ValueError, match="100 characters"):
        department.validate_department_name(name)


# 2. CREATE TESTS

@patch("app.models.department.get_db_connection")
def test_add_department_success(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.lastrowid = 5

    result = department.add_department("Information Technology")

    assert result == 5
    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.department.get_db_connection")
def test_add_department_duplicate(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    cursor.execute.side_effect = mysql.connector.IntegrityError(
        msg="Duplicate department",
        errno=errorcode.ER_DUP_ENTRY
    )

    with pytest.raises(ValueError, match="already exists"):
        department.add_department("Information Technology")

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.department.get_db_connection")
def test_add_department_reraises_unexpected_integrity_error(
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
        department.add_department("Information Technology")

    assert exc_info.value is database_error
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 3. READ TESTS

@patch("app.models.department.get_db_connection")
def test_get_all_departments(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    expected = [
        {"department_id": 1, "department_name": "IT"},
        {"department_id": 2, "department_name": "HR"}
    ]

    cursor.fetchall.return_value = expected

    result = department.get_all_departments()

    assert result == expected
    cursor.execute.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.department.get_db_connection")
def test_get_department_by_id(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    expected = {
        "department_id": 1,
        "department_name": "IT"
    }

    cursor.fetchone.return_value = expected

    result = department.get_department_by_id(1)

    assert result == expected
    cursor.execute.assert_called_once()
    assert cursor.execute.call_args.args[1] == (1,)
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 4. UPDATE TESTS

@patch("app.models.department.get_db_connection")
def test_update_department_success(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.rowcount = 1

    result = department.update_department(1, "Human Resources")

    assert result == 1
    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.department.get_db_connection")
def test_update_department_duplicate(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    cursor.execute.side_effect = mysql.connector.IntegrityError(
        msg="Duplicate department",
        errno=errorcode.ER_DUP_ENTRY
    )

    with pytest.raises(ValueError, match="already exists"):
        department.update_department(1, "Human Resources")

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.department.get_db_connection")
def test_update_department_reraises_unexpected_integrity_error(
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
        department.update_department(1, "Human Resources")

    assert exc_info.value is database_error
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 5. DELETE TEST

@patch("app.models.department.get_db_connection")
def test_delete_department(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.rowcount = 1

    result = department.delete_department(1)

    assert result == 1
    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 6. EMPLOYEE DISTRIBUTION TEST

@patch("app.models.department.get_db_connection")
def test_get_employee_distribution(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    expected = [
        {
            "department_name": "IT",
            "employee_count": 5
        },
        {
            "department_name": "HR",
            "employee_count": 2
        }
    ]

    cursor.fetchall.return_value = expected

    result = department.get_employee_distribution()

    assert result == expected
    connection.cursor.assert_called_once_with(dictionary=True)
    cursor.execute.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()
