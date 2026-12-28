
import pytest
import mysql.connector
from mysql.connector import errorcode
from unittest.mock import MagicMock, patch
from datetime import date

from app.models import leave


# 1. VALIDATION TESTS

def test_validate_leave_details_success():
    result = leave.validate_leave_details(
        1, "2026-12-27", "2026-12-29", "Family function"
    )

    assert result == (
        1,
        date(2026, 12, 27),
        date(2026, 12, 29),
        "Family function"
    )


def test_validate_leave_missing_employee():
    with pytest.raises(ValueError, match="select an employee"):
        leave.validate_leave_details(
            None, "2026-12-27", "2026-12-29", "Family function"
        )


def test_validate_leave_invalid_employee():
    with pytest.raises(ValueError, match="valid employee"):
        leave.validate_leave_details(
            "abc", "2026-12-27", "2026-12-29", "Family function"
        )


def test_validate_leave_zero_employee_id():
    with pytest.raises(ValueError, match="valid employee"):
        leave.validate_leave_details(
            "0", "2026-12-27", "2026-12-29", "Family function"
        )


def test_validate_leave_missing_dates():
    with pytest.raises(ValueError, match="Both start date and end date"):
        leave.validate_leave_details(
            1, None, "2026-12-29", "Family function"
        )


def test_validate_leave_invalid_start_date():
    with pytest.raises(ValueError, match="valid start date"):
        leave.validate_leave_details(
            1, "27-12-2026", "2026-12-29", "Family function"
        )


def test_validate_leave_invalid_end_date():
    with pytest.raises(ValueError, match="valid end date"):
        leave.validate_leave_details(
            1, "2026-12-27", "29-12-2026", "Family function"
        )


def test_validate_leave_non_date_objects():
    with pytest.raises(ValueError, match="valid leave dates"):
        leave.validate_leave_details(
            1, 123, 456, "Family function"
        )


def test_validate_leave_end_date_before_start_date():
    with pytest.raises(ValueError, match="earlier than start date"):
        leave.validate_leave_details(
            1, "2026-12-29", "2026-12-27", "Family function"
        )


def test_validate_leave_missing_reason():
    with pytest.raises(ValueError, match="reason is required"):
        leave.validate_leave_details(
            1, "2026-12-27", "2026-12-29", "   "
        )


def test_validate_leave_reason_too_long():
    reason = "A" * 5001

    with pytest.raises(ValueError, match="reason is too long"):
        leave.validate_leave_details(
            1, "2026-12-27", "2026-12-29", reason
        )


def test_validate_leave_strips_reason():
    result = leave.validate_leave_details(
        1, "2026-12-27", "2026-12-29", "  Personal work  "
    )

    assert result[3] == "Personal work"


def test_validate_leave_accepts_date_objects():
    result = leave.validate_leave_details(
        1,
        date(2026, 12, 27),
        date(2026, 12, 29),
        "Family function"
    )

    assert result[1] == date(2026, 12, 27)
    assert result[2] == date(2026, 12, 29)


# 2. APPLY FOR LEAVE TESTS

@patch("app.models.leave.get_db_connection")
def test_add_leave_request_success(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.lastrowid = 10

    result = leave.add_leave_request(
        1, "2026-12-27", "2026-12-29", "Family function"
    )

    assert result == 10
    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.leave.get_db_connection")
def test_add_leave_request_employee_not_found(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    cursor.execute.side_effect = mysql.connector.IntegrityError(
        msg="Foreign key constraint",
        errno=errorcode.ER_NO_REFERENCED_ROW_2
    )

    with pytest.raises(ValueError, match="employee does not exist"):
        leave.add_leave_request(
            999, "2026-12-27", "2026-12-29", "Family function"
        )

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.leave.get_db_connection")
def test_add_leave_request_reraises_unexpected_integrity_error(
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
        leave.add_leave_request(
            1, "2026-12-27", "2026-12-29", "Family function"
        )

    assert exc_info.value is database_error
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 3. READ TESTS

@patch("app.models.leave.get_db_connection")
def test_get_all_leave_requests(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    expected = [
        {
            "leave_id": 1,
            "employee_id": 1,
            "status": "Pending"
        }
    ]

    cursor.fetchall.return_value = expected

    result = leave.get_all_leave_requests()

    assert result == expected
    connection.cursor.assert_called_once_with(dictionary=True)
    cursor.execute.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.leave.get_db_connection")
def test_get_leave_request_by_id(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    expected = {
        "leave_id": 1,
        "employee_id": 1,
        "status": "Pending"
    }

    cursor.fetchone.return_value = expected

    result = leave.get_leave_request_by_id(1)

    assert result == expected
    cursor.execute.assert_called_once()
    assert cursor.execute.call_args.args[1] == (1,)
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 4. UPDATE LEAVE REQUEST TESTS

@patch("app.models.leave.get_db_connection")
@patch("app.models.leave.get_leave_request_by_id")
def test_update_leave_request_success(mock_get_leave, mock_connection):
    mock_get_leave.return_value = {
        "leave_id": 1,
        "employee_id": 1
    }

    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.rowcount = 1

    result = leave.update_leave_request(
        1, "2026-12-28", "2026-12-30", "Personal work"
    )

    assert result == 1
    mock_get_leave.assert_called_once_with(1)
    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.leave.get_leave_request_by_id")
def test_update_leave_request_not_found(mock_get_leave):
    mock_get_leave.return_value = None

    with pytest.raises(ValueError, match="Leave request not found"):
        leave.update_leave_request(
            999, "2026-12-28", "2026-12-30", "Personal work"
        )


@patch("app.models.leave.get_leave_request_by_id")
def test_update_leave_request_invalid_dates(mock_get_leave):
    mock_get_leave.return_value = {
        "leave_id": 1,
        "employee_id": 1
    }

    with pytest.raises(ValueError, match="earlier than start date"):
        leave.update_leave_request(
            1, "2026-12-30", "2026-12-28", "Personal work"
        )


# 5. APPROVE OR REJECT LEAVE TESTS

@patch("app.models.leave.get_db_connection")
def test_update_leave_status_approved(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.rowcount = 1

    result = leave.update_leave_status(1, "Approved")

    assert result == 1
    cursor.execute.assert_called_once_with(
        """
        UPDATE leave_requests
        SET status = %s
        WHERE leave_id = %s
        """,
        ("Approved", 1)
    )
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


@patch("app.models.leave.get_db_connection")
def test_update_leave_status_rejected(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.rowcount = 1

    result = leave.update_leave_status(1, "Rejected")

    assert result == 1
    connection.commit.assert_called_once()


def test_update_leave_status_invalid():
    with pytest.raises(ValueError, match="Invalid leave status"):
        leave.update_leave_status(1, "Cancelled")


# 6. DELETE LEAVE REQUEST TEST

@patch("app.models.leave.get_db_connection")
def test_delete_leave_request(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.rowcount = 1

    result = leave.delete_leave_request(1)

    assert result == 1
    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# 7. LEAVE ANALYTICS SUMMARY TEST

@patch("app.models.leave.get_db_connection")
def test_get_leave_summary(mock_connection):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    expected = [
        {"status": "Approved", "leave_count": 3},
        {"status": "Pending", "leave_count": 2},
        {"status": "Rejected", "leave_count": 1}
    ]

    cursor.fetchall.return_value = expected

    result = leave.get_leave_summary()

    assert result == expected
    connection.cursor.assert_called_once_with(dictionary=True)
    cursor.execute.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()
