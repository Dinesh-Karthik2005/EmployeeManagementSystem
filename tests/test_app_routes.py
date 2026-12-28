
import app as app_module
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


# 2. Authenticated user visiting login is redirected
def test_authenticated_user_redirected_from_login(admin_client):
    response = admin_client.get("/login")

    assert response.status_code == 302
    assert response.location.endswith("/")


# 3. Login succeeds with correct credentials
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


# 4. Login handles database errors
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


# 5. Logout successfully
def test_logout_success(admin_client):
    response = admin_client.post("/logout")

    assert response.status_code == 302
    assert "/login" in response.location


# 6. Employee add page loads
def test_add_employee_page_loads(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_all_departments",
        lambda: [(1, "Information Technology")]
    )

    response = admin_client.get("/employees/add")

    assert response.status_code == 200


# 7. Employee added successfully
def test_add_employee_success(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_all_departments",
        lambda: [(1, "Information Technology")]
    )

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


# 8. Employee form rejects invalid email
def test_add_employee_invalid_email(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_all_departments",
        lambda: [(1, "Information Technology")]
    )

    data = valid_employee_form()
    data["email"] = "invalid-email"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"valid email address" in response.data


# 9. Employee form rejects invalid phone
def test_add_employee_invalid_phone(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_all_departments",
        lambda: [(1, "Information Technology")]
    )

    data = valid_employee_form()
    data["phone"] = "12345"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"10 digits" in response.data


# 10. Employee form rejects missing required fields
def test_add_employee_missing_fields(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_all_departments",
        lambda: [(1, "Information Technology")]
    )

    response = admin_client.post(
        "/employees/add",
        data={"first_name": "John"}
    )

    assert response.status_code == 200
    assert b"required fields" in response.data


# 11. Employee form rejects invalid department
def test_add_employee_invalid_department(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_all_departments",
        lambda: [(1, "Information Technology")]
    )

    data = valid_employee_form()
    data["department_id"] = "99"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"department does not exist" in response.data


# 12. Employee form rejects invalid salary
def test_add_employee_invalid_salary(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_all_departments",
        lambda: [(1, "Information Technology")]
    )

    data = valid_employee_form()
    data["salary"] = "-500"

    response = admin_client.post("/employees/add", data=data)

    assert response.status_code == 200
    assert b"valid salary" in response.data


# 13. Employee form handles database error
def test_add_employee_database_error(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_all_departments",
        lambda: [(1, "Information Technology")]
    )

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


# 14. Edit employee returns 404 when employee does not exist
def test_edit_employee_not_found(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_employee_by_id",
        lambda employee_id: None
    )

    response = admin_client.get("/employees/999/edit")

    assert response.status_code == 404


# 15. Edit employee successfully
def test_edit_employee_success(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_employee_by_id",
        lambda employee_id: {"employee_id": employee_id}
    )

    monkeypatch.setattr(
        app_module,
        "get_all_departments",
        lambda: [(1, "Information Technology")]
    )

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


# 16. Delete employee successfully
def test_delete_employee_success(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "delete_employee",
        lambda employee_id: 1
    )

    response = admin_client.post("/employees/1/delete")

    assert response.status_code == 302
    assert response.location.endswith("/employees")


# 17. Delete employee handles database error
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
