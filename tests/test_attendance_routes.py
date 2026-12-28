
from unittest.mock import patch
from datetime import date


def employee_list():
    return [
        {
            "employee_id": 1,
            "first_name": "Dinesh",
            "last_name": "Karthik",
            "employee_name": "Dinesh Karthik"
        }
    ]


def attendance_record():
    return {
        "attendance_id": 1,
        "employee_id": 1,
        "employee_name": "Dinesh Karthik",
        "first_name": "Dinesh",
        "last_name": "Karthik",
        "attendance_date": date(2026, 12, 28),
        "check_in": "09:00",
        "check_out": "18:00",
        "status": "Present"
    }


def valid_attendance_form():
    return {
        "employee_id": "1",
        "attendance_date": "2026-12-28",
        "check_in": "09:00",
        "check_out": "18:00",
        "status": "Present"
    }


# ATTENDANCE DIRECTORY

def test_attendance_page_loads(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_attendance", lambda: [])

    response = admin_client.get("/attendance")

    assert response.status_code == 200


# MARK ATTENDANCE

def test_mark_attendance_page_loads(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    response = admin_client.get("/attendance/mark")

    assert response.status_code == 200


def test_mark_attendance_success(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    mark_mock = patch("app.mark_attendance")
    mock_mark = mark_mock.start()

    try:
        response = admin_client.post(
            "/attendance/mark",
            data=valid_attendance_form()
        )

        assert response.status_code == 302
        assert response.location.endswith("/attendance")
        mock_mark.assert_called_once()
    finally:
        mark_mock.stop()


def test_mark_attendance_invalid_employee(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    data = valid_attendance_form()
    data["employee_id"] = "999"

    response = admin_client.post("/attendance/mark", data=data)

    assert response.status_code == 200
    assert b"valid employee" in response.data


def test_mark_attendance_missing_date(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    data = valid_attendance_form()
    data["attendance_date"] = ""

    response = admin_client.post("/attendance/mark", data=data)

    assert response.status_code == 200
    assert b"attendance date" in response.data


def test_mark_attendance_invalid_date(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    data = valid_attendance_form()
    data["attendance_date"] = "invalid-date"

    response = admin_client.post("/attendance/mark", data=data)

    assert response.status_code == 200
    assert b"valid attendance date" in response.data


def test_mark_attendance_invalid_status(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    data = valid_attendance_form()
    data["status"] = "Unknown"

    response = admin_client.post("/attendance/mark", data=data)

    assert response.status_code == 200
    assert b"valid attendance status" in response.data


def test_mark_attendance_database_error(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    def raise_error(*args, **kwargs):
        raise Exception("Database error")

    monkeypatch.setattr("app.mark_attendance", raise_error)

    response = admin_client.post(
        "/attendance/mark",
        data=valid_attendance_form()
    )

    assert response.status_code == 200
    assert b"Unable to mark attendance" in response.data


# EDIT ATTENDANCE

def test_edit_attendance_not_found(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_attendance_by_id", lambda attendance_id: None)

    response = admin_client.get("/attendance/999/edit")

    assert response.status_code == 404


def test_edit_attendance_page_loads(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_attendance_by_id",
        lambda attendance_id: attendance_record()
    )

    response = admin_client.get("/attendance/1/edit")

    assert response.status_code == 200


def test_edit_attendance_success(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_attendance_by_id",
        lambda attendance_id: attendance_record()
    )

    update_mock = patch("app.update_attendance")
    mock_update = update_mock.start()

    try:
        response = admin_client.post(
            "/attendance/1/edit",
            data={
                "check_in": "09:15",
                "check_out": "18:00",
                "status": "Late"
            }
        )

        assert response.status_code == 302
        assert response.location.endswith("/attendance")
        mock_update.assert_called_once()
    finally:
        update_mock.stop()


def test_edit_attendance_invalid_status(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_attendance_by_id",
        lambda attendance_id: attendance_record()
    )

    response = admin_client.post(
        "/attendance/1/edit",
        data={
            "check_in": "09:00",
            "check_out": "18:00",
            "status": "Unknown"
        }
    )

    assert response.status_code == 200
    assert b"valid attendance status" in response.data


def test_edit_attendance_database_error(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_attendance_by_id",
        lambda attendance_id: attendance_record()
    )

    def raise_error(*args, **kwargs):
        raise Exception("Database error")

    monkeypatch.setattr("app.update_attendance", raise_error)

    response = admin_client.post(
        "/attendance/1/edit",
        data={
            "check_in": "09:00",
            "check_out": "18:00",
            "status": "Present"
        }
    )

    assert response.status_code == 200
    assert b"Unable to update attendance" in response.data


# DELETE ATTENDANCE

def test_delete_attendance_success(admin_client, monkeypatch):
    delete_mock = patch("app.delete_attendance")
    mock_delete = delete_mock.start()

    try:
        response = admin_client.post("/attendance/1/delete")

        assert response.status_code == 302
        assert response.location.endswith("/attendance")
        mock_delete.assert_called_once_with(1)
    finally:
        delete_mock.stop()


def test_delete_attendance_database_error(admin_client, monkeypatch):
    def raise_error(attendance_id):
        raise Exception("Database error")

    monkeypatch.setattr("app.delete_attendance", raise_error)

    response = admin_client.post("/attendance/1/delete")

    assert response.status_code == 400
    assert b"Unable to delete attendance" in response.data
