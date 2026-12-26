
import mysql.connector
from mysql.connector import errorcode

from datetime import date, time, datetime

from app.extensions import get_db_connection


VALID_STATUSES = {"Present", "Absent", "Late", "Half Day"}


# Validate Attendance Details
def validate_attendance(employee_id, attendance_date,
                        check_in, check_out, status):

    if not employee_id:
        raise ValueError("Please select an employee.")

    try:
        employee_id = int(employee_id)
        if employee_id <= 0:
            raise ValueError
    except (ValueError, TypeError):
        raise ValueError("Please select a valid employee.")

    if not attendance_date:
        raise ValueError("Attendance date is required.")

    if isinstance(attendance_date, str):
        try:
            attendance_date = datetime.strptime(
                attendance_date, "%Y-%m-%d"
            ).date()
        except ValueError:
            raise ValueError("Please enter a valid attendance date.")

    if not isinstance(attendance_date, date):
        raise ValueError("Please enter a valid attendance date.")

    if status not in VALID_STATUSES:
        raise ValueError("Please select a valid attendance status.")

    if check_in and isinstance(check_in, str):
        try:
            check_in = datetime.strptime(check_in, "%H:%M").time()
        except ValueError:
            raise ValueError("Please enter a valid check-in time.")

    if check_out and isinstance(check_out, str):
        try:
            check_out = datetime.strptime(check_out, "%H:%M").time()
        except ValueError:
            raise ValueError("Please enter a valid check-out time.")

    if check_in and check_out and check_out < check_in:
        raise ValueError(
            "Check-out time cannot be earlier than check-in time."
        )

    return employee_id, attendance_date, check_in, check_out, status


# 1. MARK ATTENDANCE
def mark_attendance(employee_id, attendance_date,
                    check_in, check_out, status):

    employee_id, attendance_date, check_in, check_out, status = (
        validate_attendance(
            employee_id, attendance_date,
            check_in, check_out, status
        )
    )

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
        INSERT INTO attendance
        (employee_id, attendance_date, check_in, check_out, status)
        VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            employee_id,
            attendance_date,
            check_in,
            check_out,
            status
        )

        cursor.execute(query, values)
        connection.commit()

        return cursor.lastrowid

    except mysql.connector.IntegrityError as error:
        if error.errno == errorcode.ER_DUP_ENTRY:
            raise ValueError(
                "Attendance has already been marked for this employee "
                "on this date."
            ) from error
        if error.errno == errorcode.ER_NO_REFERENCED_ROW_2:
            raise ValueError("The selected employee does not exist.") from error
        raise

    finally:
        cursor.close()
        connection.close()


# 2. GET ALL ATTENDANCE RECORDS
def get_all_attendance():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT
            a.attendance_id,
            a.employee_id,
            e.first_name,
            e.last_name,
            a.attendance_date,
            a.check_in,
            a.check_out,
            a.status
        FROM attendance a
        INNER JOIN employees e
            ON a.employee_id = e.employee_id
        ORDER BY a.attendance_date DESC, a.attendance_id DESC
        """

        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# 3. GET ATTENDANCE BY ID
def get_attendance_by_id(attendance_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT
            a.attendance_id,
            a.employee_id,
            e.first_name,
            e.last_name,
            a.attendance_date,
            a.check_in,
            a.check_out,
            a.status
        FROM attendance a
        INNER JOIN employees e
            ON a.employee_id = e.employee_id
        WHERE a.attendance_id = %s
        """

        cursor.execute(query, (attendance_id,))
        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# 4. UPDATE ATTENDANCE
def update_attendance(attendance_id, check_in,
                      check_out, status):

    if status not in VALID_STATUSES:
        raise ValueError("Please select a valid attendance status.")

    if check_in and isinstance(check_in, str):
        try:
            check_in = datetime.strptime(check_in, "%H:%M").time()
        except ValueError:
            raise ValueError("Please enter a valid check-in time.")

    if check_out and isinstance(check_out, str):
        try:
            check_out = datetime.strptime(check_out, "%H:%M").time()
        except ValueError:
            raise ValueError("Please enter a valid check-out time.")

    if check_in and check_out and check_out < check_in:
        raise ValueError(
            "Check-out time cannot be earlier than check-in time."
        )

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
        UPDATE attendance
        SET check_in = %s,
            check_out = %s,
            status = %s
        WHERE attendance_id = %s
        """

        values = (
            check_in,
            check_out,
            status,
            attendance_id
        )

        cursor.execute(query, values)
        connection.commit()

        return cursor.rowcount

    finally:
        cursor.close()
        connection.close()


# 5. DELETE ATTENDANCE
def delete_attendance(attendance_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
        DELETE FROM attendance
        WHERE attendance_id = %s
        """

        cursor.execute(query, (attendance_id,))
        connection.commit()

        return cursor.rowcount

    finally:
        cursor.close()
        connection.close()


# 6. DASHBOARD - Attendance Summary
def get_attendance_summary():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT
            status,
            COUNT(*) AS attendance_count
        FROM attendance
        GROUP BY status
        ORDER BY status
        """

        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()
