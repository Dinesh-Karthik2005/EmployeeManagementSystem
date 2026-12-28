
import pytest
import app as app_module

from datetime import date
from werkzeug.exceptions import BadRequest
from werkzeug.security import generate_password_hash


# Common valid employee form data
def valid_employee_form():
    return {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com",
        "phone": "9876543210",
        "job_title": "Python Developer",
        "department_id": "1",
        "joining_date": "2026-01-01",
        "salary": "30000"
    }


def mock_departments(monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_all_departments",
        lambda: [(1, "Information Technology")]
    )


# 1. Dashboard loads successfully
def test_dashboard_loads_successfully(admin_client, monkeypatch):
    monkeypatch.setattr(app_module, "get_employee_count", lambda: 5)
    monkeypatch.setattr(app_module, "get_department_count", lambda: 3)
    monkeypatch.setattr(app_module, "get_pending_leave_count", lambda: 2)
    monkeypatch.setattr(app_module, "get_employee_distribution", lambda: [])
    monkeypatch.setattr(app_module, "get_attendance_summary", lambda: [])
    monkeypatch.setattr(app_module, "get_leave_summary", lambda: [])

    response = admin_client.get("/")

    assert response.status_code == 200


# 2. Dashboard handles data retrieval errors
def test_dashboard_database_error(admin_client, monkeypatch):
    def database_error():
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        app_module,
        "get_employee_count",
        database_error
    )

    response = admin_client.get("/")

    assert response.status_code == 500
    assert b"Something went wrong" in response.data


# 3. Authenticated user visiting login is redirected
def test_authenticated_user_redirected_from_login(admin_client):
    response = admin_client.get("/login")

    assert response.status_code == 302
    assert response.location.endswith("/")


# 4. Login succeeds with correct credentials
def test_login_success(client, monkeypatch):
    from app.models.user import User

    password_hash = generate_password_hash("CorrectPassword123")
    user = User(1, "dinesh", password_hash, "Admin")

    monkeypatch.setattr(
        app_module,
        "get_user_by_username",
        lambda username: user if username == "dinesh" else None
    )

    response = client.post(
        "/login",
        data={
            "username": "dinesh",
            "password": "CorrectPassword123"
        }
    )

    assert response.status_code == 302
    assert response.location.endswith("/")


# 5. Login handles database errors
def test_login_database_error(client, monkeypatch):
    def database_error(username):
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        app_module,
        "get_user_by_username",
        database_error
    )

    response = client.post(
        "/login",
        data={
            "username": "dinesh",
            "password": "password123"
        }
    )

    assert response.status_code == 503
    assert b"temporarily unavailable" in response.data


# 6. Login rejects invalid credentials
def test_login_invalid_credentials(client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_user_by_username",
        lambda username: None
    )

    response = client.post(
        "/login",
        data={
            "username": "unknown",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 200
    assert b"Invalid username or password" in response.data


# 7. Logout successfully
def test_logout_success(admin_client):
    response = admin_client.post("/logout")

    assert response.status_code == 302
    assert "/login" in response.location


# 8. Employee add page loads
def test_add_employee_page_loads(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    response = admin_client.get("/employees/add")

    assert response.status_code == 200


# 9. Employee added successfully
def test_add_employee_success(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    monkeypatch.setattr(
        app_module,
        "add_employee",
        lambda *args: "Employee added successfully!"
    )

    response = admin_client.post(
        "/employees/add",
        data=valid_employee_form()
    )

    assert response.status_code == 302
    assert response.location.endswith("/employees")


# 10. Employee form rejects invalid email
def test_add_employee_invalid_email(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["email"] = "invalid-email"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"valid email address" in response.data


# 11. Employee form rejects invalid phone
def test_add_employee_invalid_phone(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["phone"] = "12345"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"10 digits" in response.data


# 12. Employee form rejects missing required fields
def test_add_employee_missing_fields(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    response = admin_client.post(
        "/employees/add",
        data={"first_name": "John"}
    )

    assert response.status_code == 200
    assert b"required fields" in response.data


# 13. Employee form rejects invalid department
def test_add_employee_invalid_department(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["department_id"] = "99"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"department does not exist" in response.data


# 14. Employee form rejects invalid salary
def test_add_employee_invalid_salary(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["salary"] = "-500"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"valid salary" in response.data


# 15. Employee form handles database error
def test_add_employee_database_error(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    def database_error(*args):
        raise Exception("Database error")

    monkeypatch.setattr(
        app_module,
        "add_employee",
        database_error
    )

    response = admin_client.post(
        "/employees/add",
        data=valid_employee_form()
    )

    assert response.status_code == 200
    assert b"Unable to add employee" in response.data


# 16. Employee form rejects invalid first name
def test_add_employee_invalid_first_name(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["first_name"] = "J1"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"First name" in response.data


# 17. Employee form rejects invalid last name
def test_add_employee_invalid_last_name(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["last_name"] = "D0e"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"Last name" in response.data


# 18. Employee form rejects invalid department format
def test_add_employee_invalid_department_format(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["department_id"] = "invalid"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"valid department" in response.data


# 19. Employee form rejects invalid joining date
def test_add_employee_invalid_joining_date(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["joining_date"] = "invalid-date"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"valid joining date" in response.data


# 20. Employee form rejects non-numeric salary
def test_add_employee_non_numeric_salary(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["salary"] = "abc"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"valid salary" in response.data


# 21. Employee form rejects salary above maximum
def test_add_employee_salary_too_high(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["salary"] = "100000000"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"valid salary" in response.data


# 22. Employee form rejects job title over 100 characters
def test_add_employee_job_title_too_long(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["job_title"] = "A" * 101

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"Job title" in response.data


# 23. Employee form rejects email over 150 characters
def test_add_employee_email_too_long(admin_client, monkeypatch):
    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["email"] = ("a" * 140) + "@example.com"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"valid email address" in response.data


# 24. Edit employee returns 404 when employee does not exist
def test_edit_employee_not_found(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_employee_by_id",
        lambda employee_id: None
    )

    response = admin_client.get("/employees/999/edit")

    assert response.status_code == 404


# 25. Edit employee successfully
def test_edit_employee_success(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_employee_by_id",
        lambda employee_id: {"employee_id": employee_id}
    )

    mock_departments(monkeypatch)

    update_calls = []

    monkeypatch.setattr(
        app_module,
        "update_employee",
        lambda *args: update_calls.append(args)
    )

    response = admin_client.post(
        "/employees/1/edit",
        data=valid_employee_form()
    )

    assert response.status_code == 302
    assert response.location.endswith("/employees")
    assert len(update_calls) == 1


# 26. Edit employee page loads
def test_edit_employee_page_loads(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_employee_by_id",
        lambda employee_id: {"employee_id": employee_id}
    )

    mock_departments(monkeypatch)

    response = admin_client.get("/employees/1/edit")

    assert response.status_code == 200


# 27. Edit employee handles database error
def test_edit_employee_database_error(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_employee_by_id",
        lambda employee_id: {"employee_id": employee_id}
    )

    mock_departments(monkeypatch)

    def database_error(*args):
        raise Exception("Database error")

    monkeypatch.setattr(
        app_module,
        "update_employee",
        database_error
    )

    response = admin_client.post(
        "/employees/1/edit",
        data=valid_employee_form()
    )

    assert response.status_code == 200
    assert b"Unable to update employee" in response.data


# 28. Edit employee rejects invalid form data
def test_edit_employee_invalid_email(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_employee_by_id",
        lambda employee_id: {"employee_id": employee_id}
    )

    mock_departments(monkeypatch)

    data = valid_employee_form()
    data["email"] = "invalid"

    response = admin_client.post(
        "/employees/1/edit",
        data=data
    )

    assert response.status_code == 200
    assert b"valid email address" in response.data


# 29. Delete employee successfully
def test_delete_employee_success(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "delete_employee",
        lambda employee_id: 1
    )

    response = admin_client.post("/employees/1/delete")

    assert response.status_code == 302
    assert response.location.endswith("/employees")


# 30. Delete employee handles database error
def test_delete_employee_database_error(admin_client, monkeypatch):
    def database_error(employee_id):
        raise Exception("Delete failed")

    monkeypatch.setattr(
        app_module,
        "delete_employee",
        database_error
    )

    response = admin_client.post("/employees/1/delete")

    assert response.status_code == 400
    assert b"Unable to delete employee" in response.data


# 31. 404 error handler renders custom page
def test_not_found_error_handler(admin_client):
    response = admin_client.get("/this-page-does-not-exist")

    assert response.status_code == 404


# 32. Unexpected exception handler returns safe response
def test_unexpected_exception_handler(admin_client, monkeypatch):
    def database_error():
        raise RuntimeError("Internal test error")

    monkeypatch.setattr(
        app_module,
        "get_employee_count",
        database_error
    )

    response = admin_client.get("/")

    assert response.status_code == 500
    assert b"Something went wrong" in response.data
