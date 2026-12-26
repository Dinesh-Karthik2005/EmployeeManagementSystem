
def test_app_exists(app):
    assert app is not None


def test_app_is_testing(app):
    assert app.config["TESTING"] is True


def test_login_page_loads(client):
    response = client.get("/login")
    assert response.status_code == 200


def test_dashboard_requires_login(client):
    response = client.get("/")
    assert response.status_code == 302
    assert "/login" in response.location


def test_invalid_login_rejected(client):
    response = client.post(
        "/login",
        data={
            "username": "wrong_user",
            "password": "wrong_password"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Invalid" in response.data or b"invalid" in response.data


def test_login_page_does_not_accept_get_as_login(client):
    response = client.get("/login")
    assert response.status_code == 200


def test_employee_cannot_access_admin_department_page(employee_client):
    response = employee_client.get("/departments")
    assert response.status_code == 403


def test_employee_cannot_access_admin_attendance_page(employee_client):
    response = employee_client.get("/attendance")
    assert response.status_code == 403


def test_employee_cannot_access_admin_leave_page(employee_client):
    response = employee_client.get("/leaves")
    assert response.status_code == 403


def test_admin_can_access_admin_department_page(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_departments", lambda: [])
    response = admin_client.get("/departments")
    assert response.status_code == 200


def test_admin_can_access_employee_directory(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", lambda: [])
    response = admin_client.get("/employees")
    assert response.status_code == 200


def test_admin_can_access_attendance_page(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_attendance", lambda: [])
    response = admin_client.get("/attendance")
    assert response.status_code == 200


def test_admin_can_access_leave_page(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_leave_requests", lambda: [])
    response = admin_client.get("/leaves")
    assert response.status_code == 200


def test_employee_cannot_add_employee(employee_client):
    response = employee_client.get("/employees/add")
    assert response.status_code == 403


def test_employee_cannot_edit_employee(employee_client):
    response = employee_client.get("/employees/1/edit")
    assert response.status_code == 403


def test_employee_cannot_delete_employee(employee_client):
    response = employee_client.post("/employees/1/delete")
    assert response.status_code == 403
