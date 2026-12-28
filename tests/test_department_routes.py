
import app as app_module


# 1. Department directory loads
def test_departments_page_loads(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module, "get_all_departments", lambda: []
    )

    response = admin_client.get("/departments")

    assert response.status_code == 200


# 2. Add department page loads
def test_add_department_page_loads(admin_client):
    response = admin_client.get("/departments/add")

    assert response.status_code == 200


# 3. Add department successfully
def test_add_department_success(admin_client, monkeypatch):
    calls = []

    monkeypatch.setattr(
        app_module, "add_department",
        lambda name: calls.append(name)
    )

    response = admin_client.post(
        "/departments/add",
        data={"department_name": "Human Resources"}
    )

    assert response.status_code == 302
    assert response.location.endswith("/departments")
    assert calls == ["Human Resources"]


# 4. Reject empty department name
def test_add_department_empty_name(admin_client):
    response = admin_client.post(
        "/departments/add",
        data={"department_name": "   "}
    )

    assert response.status_code == 200
    assert b"Department name is required" in response.data


# 5. Reject department name exceeding 100 characters
def test_add_department_name_too_long(admin_client):
    response = admin_client.post(
        "/departments/add",
        data={"department_name": "A" * 101}
    )

    assert response.status_code == 200
    assert b"cannot exceed 100 characters" in response.data


# 6. Handle department creation database error
def test_add_department_database_error(admin_client, monkeypatch):
    def database_error(name):
        raise Exception("Database error")

    monkeypatch.setattr(
        app_module, "add_department", database_error
    )

    response = admin_client.post(
        "/departments/add",
        data={"department_name": "Finance"}
    )

    assert response.status_code == 200
    assert b"Unable to add department" in response.data


# 7. Edit department returns 404 when not found
def test_edit_department_not_found(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module, "get_department_by_id", lambda department_id: None
    )

    response = admin_client.get("/departments/999/edit")

    assert response.status_code == 404


# 8. Edit department page loads
def test_edit_department_page_loads(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_department_by_id",
        lambda department_id: (department_id, "Finance")
    )

    response = admin_client.get("/departments/1/edit")

    assert response.status_code == 200


# 9. Update department successfully
def test_edit_department_success(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_department_by_id",
        lambda department_id: (department_id, "Finance")
    )

    calls = []

    monkeypatch.setattr(
        app_module,
        "update_department",
        lambda department_id, name: calls.append((department_id, name))
    )

    response = admin_client.post(
        "/departments/1/edit",
        data={"department_name": "Human Resources"}
    )

    assert response.status_code == 302
    assert response.location.endswith("/departments")
    assert calls == [(1, "Human Resources")]


# 10. Reject empty department name while editing
def test_edit_department_empty_name(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_department_by_id",
        lambda department_id: (department_id, "Finance")
    )

    response = admin_client.post(
        "/departments/1/edit",
        data={"department_name": ""}
    )

    assert response.status_code == 200
    assert b"Department name is required" in response.data


# 11. Reject department name exceeding 100 characters while editing
def test_edit_department_name_too_long(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_department_by_id",
        lambda department_id: (department_id, "Finance")
    )

    response = admin_client.post(
        "/departments/1/edit",
        data={"department_name": "A" * 101}
    )

    assert response.status_code == 200
    assert b"cannot exceed 100 characters" in response.data


# 12. Handle update database error
def test_edit_department_database_error(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_department_by_id",
        lambda department_id: (department_id, "Finance")
    )

    def database_error(department_id, name):
        raise Exception("Database error")

    monkeypatch.setattr(
        app_module, "update_department", database_error
    )

    response = admin_client.post(
        "/departments/1/edit",
        data={"department_name": "Human Resources"}
    )

    assert response.status_code == 200
    assert b"Unable to update department" in response.data


# 13. Delete department successfully
def test_delete_department_success(admin_client, monkeypatch):
    monkeypatch.setattr(
        app_module, "delete_department", lambda department_id: 1
    )

    response = admin_client.post("/departments/1/delete")

    assert response.status_code == 302
    assert response.location.endswith("/departments")


# 14. Handle department deletion error
def test_delete_department_database_error(admin_client, monkeypatch):
    def database_error(department_id):
        raise Exception("Department is in use")

    monkeypatch.setattr(
        app_module, "delete_department", database_error
    )

    monkeypatch.setattr(
        app_module, "get_all_departments", lambda: []
    )

    response = admin_client.post("/departments/1/delete")

    assert response.status_code == 200
    assert b"Cannot delete this department" in response.data
