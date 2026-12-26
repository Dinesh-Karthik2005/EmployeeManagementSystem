
import mysql.connector
from mysql.connector import errorcode

from app.extensions import get_db_connection


# 1. CREATE - Add a new employee
def add_employee(first_name, last_name, email, phone,
                 job_title, department_id, joining_date, salary):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
        INSERT INTO employees
        (first_name, last_name, email, phone, job_title,
         department_id, joining_date, salary)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            first_name, last_name, email, phone,
            job_title, department_id, joining_date, salary
        )

        cursor.execute(query, values)
        connection.commit()

        return "Employee added successfully!"

    except mysql.connector.IntegrityError as error:
        if error.errno == errorcode.ER_DUP_ENTRY:
            raise ValueError(
                "This email address is already registered. "
                "Please use a different email."
            ) from error
        raise

    finally:
        cursor.close()
        connection.close()


# 2. READ - Get all employees with department names
def get_all_employees():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT
            e.*,
            d.department_name
        FROM employees e
        LEFT JOIN departments d
            ON e.department_id = d.department_id
        ORDER BY e.employee_id
        """

        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# 3. READ - Get employee by ID
def get_employee_by_id(employee_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT
            e.*,
            d.department_name
        FROM employees e
        LEFT JOIN departments d
            ON e.department_id = d.department_id
        WHERE e.employee_id = %s
        """

        cursor.execute(query, (employee_id,))
        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# 4. UPDATE - Update employee details
def update_employee(employee_id, first_name, last_name, email,
                    phone, job_title, department_id,
                    joining_date, salary):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
        UPDATE employees
        SET first_name = %s,
            last_name = %s,
            email = %s,
            phone = %s,
            job_title = %s,
            department_id = %s,
            joining_date = %s,
            salary = %s
        WHERE employee_id = %s
        """

        values = (
            first_name, last_name, email, phone,
            job_title, department_id, joining_date,
            salary, employee_id
        )

        cursor.execute(query, values)
        connection.commit()

        return cursor.rowcount

    except mysql.connector.IntegrityError as error:
        if error.errno == errorcode.ER_DUP_ENTRY:
            raise ValueError(
                "This email address is already registered. "
                "Please use a different email."
            ) from error
        raise

    finally:
        cursor.close()
        connection.close()


# 5. DELETE - Delete employee
def delete_employee(employee_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
        DELETE FROM employees
        WHERE employee_id = %s
        """

        cursor.execute(query, (employee_id,))
        connection.commit()

        return cursor.rowcount

    finally:
        cursor.close()
        connection.close()


# 6. Dashboard - Employee count
def get_employee_count():

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM employees")
        result = cursor.fetchone()
        return result[0]

    finally:
        cursor.close()
        connection.close()


# 7. Dashboard - Department count
def get_department_count():

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM departments")
        result = cursor.fetchone()
        return result[0]

    finally:
        cursor.close()
        connection.close()


# 8. Dashboard - Pending leave count
def get_pending_leave_count():

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT COUNT(*) FROM leave_requests WHERE status = 'Pending'"
        )
        result = cursor.fetchone()
        return result[0]

    finally:
        cursor.close()
        connection.close()
