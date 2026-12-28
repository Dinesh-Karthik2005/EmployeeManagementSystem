
import pytest
import mysql.connector
from mysql.connector import errorcode
from unittest.mock import MagicMock, patch
from datetime import date, time

from app.models import attendance


# 1. VALIDATION TESTS

def test_validate_attendance_success():
    result = attendance.validate_attendance(
        1, "2026-12-26", "09:00", "18:00", "Present"
    )

    assert result == (
        1,
        date(2026, 12, 26),
        time(9, 0),
        time(18, 0),
        "Present"
    )


def test_validate_attendance_missing_employee():
    with pytest.raises(ValueError, match="select an employee"):
        attendance.validate_attendance(
            None, "2026-12-26", "09:00", "18:00", "Present"
        )


def test_validate_attendance_invalid_employee():
    with pytest.raises(ValueError, match="valid employee"):
        attendance.validate_attendance(
            "abc", "2026-12-26", "09:00", "18:00", "Present"
        )


def test_validate_attendance_zero_employee_id():
    with pytest.raises(ValueError, match="valid employee"):
        attendance.validate_attendance(
            "0", "2026-12-26", "09:00", "18:00", "Present"
        )


def test_validate_attendance_missing_date():
    with pytest.raises(ValueError, match="date is required"):
        attendance.validate_attendance(
            1, None, "09:00", "18:00", "Present"
        )


def test_validate_attendance_invalid_date():
    with pytest.raises(ValueError, match="valid attendance date"):
        attendance.validate_attendance(
            1, "26-12-2026", "09:00", "18:00", "Present"
        )


def test_validate_attendance_non_date_object():
    with pytest.raises(ValueError, match="valid attendance date"):
        attendance.validate_attendance(
            1, 123, "09:00", "18:00", "Present"
        )


def test_validate_attendance_invalid_status():
    with pytest.raises(ValueError, match="valid attendance status"):
        attendance.validate_attendance(
            1, "2026-12-26", "09:00", "18:00", "Holiday"
        )


def test_validate_attendance_invalid_check_in():
    with pytest.raises(ValueError, match="valid check-in time"):
        attendance.validate_attendance(
            1, "2026-12-26", "invalid", "18:00", "Present"
        )


def test_validate_attendance_invalid_check_out():
    with pytest.raises(ValueError, match="valid check-out time"):
        attendance.validate_attendance(
            1, "2026-12-26", "09:00", "invalid", "Present"
        )


def test_validate_attendance_checkout_before_checkin():
    with pytest.raises(ValueError, match="earlier than check-in"):
        attendance.validate_attendance(
            1, "2026-12-26", "18:00", "09:00", "Present"
        )


def test_validate_attendance_accepts_date_and_time_objects():
    result = attendance.validate_attendance(
        1,
        date(2026, 12, 26),
        time(9, 0),
        time(18, 0),
        "Present"
    )

    assert result[0] == 1
    assert result[1] == date(2026, 12, 26)


# 2. MARK ATTENDANCE TESTS

@patch("app.models.attendance.get_db_connection")
def test_mark_attendance_success(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.lastrowid = 10

    result = attendance.mark_attendance(
        1, "2026-12-26", "09:00", "18:00", "Present"
    )

    assert result == 10
    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.attendance.get_db_connection")
def test_mark_attendance_duplicate(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    cursor.execute.side_effect = mysql.connector.IntegrityError(
        msg="Duplicate attendance",
        errno=errorcode.ER_DUP_ENTRY
    )

    with pytest.raises(ValueError, match="already been marked"):
        attendance.mark_attendance(
            1, "2026-12-26", "09:00", "18:00", "Present"
        )

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.attendance.get_db_connection")
def test_mark_attendance_employee_not_found(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    cursor.execute.side_effect = mysql.connector.IntegrityError(
        msg="Foreign key constraint",
        errno=errorcode.ER_NO_REFERENCED_ROW_2
    )

    with pytest.raises(ValueError, match="employee does not exist"):
        attendance.mark_attendance(
            999, "2026-12-26", "09:00", "18:00", "Present"
        )

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.attendance.get_db_connection")
def test_mark_attendance_reraises_unexpected_integrity_error(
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
        attendance.mark_attendance(
            1, "2026-12-26", "09:00", "18:00", "Present"
        )

    assert exc_info.value is database_error
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 3. READ TESTS

@patch("app.models.attendance.get_db_connection")
def test_get_all_attendance(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    expected = [
        {
            "attendance_id": 1,
            "employee_id": 1,
            "status": "Present"
        }
    ]

    cursor.fetchall.return_value = expected

    result = attendance.get_all_attendance()

    assert result == expected
    connection.cursor.assert_called_once_with(dictionary=True)
    cursor.execute.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.attendance.get_db_connection")
def test_get_attendance_by_id(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    expected = {
        "attendance_id": 1,
        "employee_id": 1,
        "status": "Present"
    }

    cursor.fetchone.return_value = expected

    result = attendance.get_attendance_by_id(1)

    assert result == expected
    cursor.execute.assert_called_once()
    assert cursor.execute.call_args.args[1] == (1,)
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 4. UPDATE TESTS

@patch("app.models.attendance.get_db_connection")
def test_update_attendance_success(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.rowcount = 1

    result = attendance.update_attendance(
        1, "09:00", "18:00", "Present"
    )

    assert result == 1
    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


def test_update_attendance_invalid_status():
    with pytest.raises(ValueError, match="valid attendance status"):
        attendance.update_attendance(
            1, "09:00", "18:00", "Holiday"
        )


def test_update_attendance_invalid_check_in():
    with pytest.raises(ValueError, match="valid check-in time"):
        attendance.update_attendance(
            1, "invalid", "18:00", "Present"
        )


def test_update_attendance_invalid_check_out():
    with pytest.raises(ValueError, match="valid check-out time"):
        attendance.update_attendance(
            1, "09:00", "invalid", "Present"
        )


def test_update_attendance_checkout_before_checkin():
    with pytest.raises(ValueError, match="earlier than check-in"):
        attendance.update_attendance(
            1, "18:00", "09:00", "Present"
        )


# 5. DELETE TEST

@patch("app.models.attendance.get_db_connection")
def test_delete_attendance(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.rowcount = 1

    result = attendance.delete_attendance(1)

    assert result == 1
    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 6. DASHBOARD SUMMARY TEST

@patch("app.models.attendance.get_db_connection")
def test_get_attendance_summary(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    expected = [
        {"status": "Absent", "attendance_count": 2},
        {"status": "Present", "attendance_count": 5}
    ]

    cursor.fetchall.return_value = expected

    result = attendance.get_attendance_summary()

    assert result == expected
    connection.cursor.assert_called_once_with(dictionary=True)
    cursor.execute.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()
