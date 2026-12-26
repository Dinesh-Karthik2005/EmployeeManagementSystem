
import mysql.connector
from mysql.connector import errorcode
from datetime import date, datetime

from app.extensions import get_db_connection


VALID_LEAVE_STATUSES = {"Pending", "Approved", "Rejected"}


# Validate Leave Details
def validate_leave_details(employee_id, start_date, end_date, reason):

    if not employee_id:
        raise ValueError("Please select an employee.")

    try:
        employee_id = int(employee_id)
        if employee_id <= 0:
            raise ValueError
    except (ValueError, TypeError):
        raise ValueError("Please select a valid employee.")

    if not start_date or not end_date:
        raise ValueError("Both start date and end date are required.")

    if isinstance(start_date, str):
        try:
            start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("Please enter a valid start date.")

    if isinstance(end_date, str):
        try:
            end_date = datetime.strptime(end_date, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("Please enter a valid end date.")

    if not isinstance(start_date, date) or not isinstance(end_date, date):
        raise ValueError("Please enter valid leave dates.")

    if end_date < start_date:
        raise ValueError("End date cannot be earlier than start date.")

    if not reason or not reason.strip():
        raise ValueError("Leave reason is required.")

    reason = reason.strip()

    if len(reason) > 5000:
        raise ValueError("Leave reason is too long.")

    return employee_id, start_date, end_date, reason


# 1. APPLY FOR LEAVE
def add_leave_request(employee_id, start_date, end_date, reason):

    employee_id, start_date, end_date, reason = validate_leave_details(
        employee_id, start_date, end_date, reason
    )

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
        INSERT INTO leave_requests
        (employee_id, start_date, end_date, reason)
        VALUES (%s, %s, %s, %s)
        """

        values = (employee_id, start_date, end_date, reason)

        cursor.execute(query, values)
        connection.commit()

        return cursor.lastrowid

    except mysql.connector.IntegrityError as error:
        if error.errno == errorcode.ER_NO_REFERENCED_ROW_2:
            raise ValueError("The selected employee does not exist.") from error
        raise

    finally:
        cursor.close()
        connection.close()


# 2. GET ALL LEAVE REQUESTS
def get_all_leave_requests():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT
            l.leave_id,
            l.employee_id,
            e.first_name,
            e.last_name,
            l.start_date,
            l.end_date,
            l.reason,
            l.status,
            l.applied_at
        FROM leave_requests l
        INNER JOIN employees e
            ON l.employee_id = e.employee_id
        ORDER BY l.applied_at DESC
        """

        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# 3. GET LEAVE REQUEST BY ID
def get_leave_request_by_id(leave_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT
            l.leave_id,
            l.employee_id,
            e.first_name,
            e.last_name,
            l.start_date,
            l.end_date,
            l.reason,
            l.status
        FROM leave_requests l
        INNER JOIN employees e
            ON l.employee_id = e.employee_id
        WHERE l.leave_id = %s
        """

        cursor.execute(query, (leave_id,))
        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# 4. UPDATE LEAVE REQUEST
def update_leave_request(leave_id, start_date, end_date, reason):

    existing_leave = get_leave_request_by_id(leave_id)

    if not existing_leave:
        raise ValueError("Leave request not found.")

    employee_id, start_date, end_date, reason = validate_leave_details(
        existing_leave["employee_id"],
        start_date,
        end_date,
        reason
    )

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
        UPDATE leave_requests
        SET start_date = %s,
            end_date = %s,
            reason = %s
        WHERE leave_id = %s
        """

        values = (start_date, end_date, reason, leave_id)

        cursor.execute(query, values)
        connection.commit()

        return cursor.rowcount

    finally:
        cursor.close()
        connection.close()


# 5. APPROVE OR REJECT LEAVE
def update_leave_status(leave_id, status):

    if status not in VALID_LEAVE_STATUSES:
        raise ValueError("Invalid leave status.")

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
        UPDATE leave_requests
        SET status = %s
        WHERE leave_id = %s
        """

        cursor.execute(query, (status, leave_id))
        connection.commit()

        return cursor.rowcount

    finally:
        cursor.close()
        connection.close()


# 6. DELETE LEAVE REQUEST
def delete_leave_request(leave_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
        DELETE FROM leave_requests
        WHERE leave_id = %s
        """

        cursor.execute(query, (leave_id,))
        connection.commit()

        return cursor.rowcount

    finally:
        cursor.close()
        connection.close()


# 7. GET LEAVE ANALYTICS SUMMARY
def get_leave_summary():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT
            status,
            COUNT(*) AS leave_count
        FROM leave_requests
        GROUP BY status
        ORDER BY status
        """

        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()
