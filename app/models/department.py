
import mysql.connector
from mysql.connector import errorcode

from app.extensions import get_db_connection


# Validate Department Name
def validate_department_name(department_name):

    if not department_name or not department_name.strip():
        raise ValueError("Department name is required.")

    department_name = department_name.strip()

    if len(department_name) > 100:
        raise ValueError("Department name cannot exceed 100 characters.")

    return department_name


# 1. CREATE - Add Department
def add_department(department_name):

    department_name = validate_department_name(department_name)

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
        INSERT INTO departments (department_name)
        VALUES (%s)
        """

        cursor.execute(query, (department_name,))
        connection.commit()

        return cursor.lastrowid

    except mysql.connector.IntegrityError as error:
        if error.errno == errorcode.ER_DUP_ENTRY:
            raise ValueError(
                "This department already exists. "
                "Please use a different name."
            ) from error
        raise

    finally:
        cursor.close()
        connection.close()


# 2. READ - Get All Departments
def get_all_departments():

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT * FROM departments ORDER BY department_id"
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# 3. READ - Get Department By ID
def get_department_by_id(department_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT * FROM departments WHERE department_id = %s",
            (department_id,)
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# 4. UPDATE - Update Department
def update_department(department_id, department_name):

    department_name = validate_department_name(department_name)

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
        UPDATE departments
        SET department_name = %s
        WHERE department_id = %s
        """

        cursor.execute(query, (department_name, department_id))
        connection.commit()

        return cursor.rowcount

    except mysql.connector.IntegrityError as error:
        if error.errno == errorcode.ER_DUP_ENTRY:
            raise ValueError(
                "This department already exists. "
                "Please use a different name."
            ) from error
        raise

    finally:
        cursor.close()
        connection.close()


# 5. DELETE - Delete Department
def delete_department(department_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM departments WHERE department_id = %s",
            (department_id,)
        )

        connection.commit()

        return cursor.rowcount

    finally:
        cursor.close()
        connection.close()


# 6. DASHBOARD - Employee Distribution By Department
def get_employee_distribution():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT
            d.department_name,
            COUNT(e.employee_id) AS employee_count
        FROM departments d
        LEFT JOIN employees e
            ON d.department_id = e.department_id
        GROUP BY d.department_id, d.department_name
        ORDER BY d.department_name
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()
