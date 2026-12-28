
from datetime import date
from unittest.mock import patch


def employee_list():
    return [
        {
            "employee_id": 1,
            "first_name": "Dinesh",
            "last_name": "Karthik",
            "employee_name": "Dinesh Karthik"
        }
    ]


def leave_record():
    return {
        "leave_id": 1,
        "employee_id": 1,
        "employee_name": "Dinesh Karthik",
        "start_date": date(2026, 12, 29),
        "end_date": date(2026, 12, 30),
        "reason": "Personal work",
        "status": "Pending"
    }


def valid_leave_form():
    return {
        "employee_id": "1",
        "start_date": "2026-12-29",
        "end_date": "2026-12-30",
        "reason": "Personal work"
    }


# LEAVE DIRECTORY

def test_leaves_page_loads(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_leave_requests", lambda: [])

    response = admin_client.get("/leaves")

    assert response.status_code == 200


# APPLY FOR LEAVE

def test_add_leave_page_loads(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    response = admin_client.get("/leaves/add")

    assert response.status_code == 200


def test_add_leave_success(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    add_mock = patch("app.add_leave_request")
    mock_add = add_mock.start()

    try:
        response = admin_client.post(
            "/leaves/add",
            data=valid_leave_form()
        )

        assert response.status_code == 302
        assert response.location.endswith("/leaves")
        mock_add.assert_called_once()
    finally:
        add_mock.stop()


def test_add_leave_invalid_employee(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    data = valid_leave_form()
    data["employee_id"] = "999"

    response = admin_client.post("/leaves/add", data=data)

    assert response.status_code == 200
    assert b"valid employee" in response.data


def test_add_leave_missing_dates(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    data = valid_leave_form()
    data["start_date"] = ""

    response = admin_client.post("/leaves/add", data=data)

    assert response.status_code == 200
    assert b"both leave dates" in response.data


def test_add_leave_invalid_dates(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    data = valid_leave_form()
    data["start_date"] = "invalid-date"

    response = admin_client.post("/leaves/add", data=data)

    assert response.status_code == 200
    assert b"valid leave dates" in response.data


def test_add_leave_end_date_before_start_date(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    data = valid_leave_form()
    data["start_date"] = "2026-12-30"
    data["end_date"] = "2026-12-29"

    response = admin_client.post("/leaves/add", data=data)

    assert response.status_code == 200
    assert b"End date cannot be before start date" in response.data


def test_add_leave_missing_reason(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    data = valid_leave_form()
    data["reason"] = ""

    response = admin_client.post("/leaves/add", data=data)

    assert response.status_code == 200
    assert b"reason for leave" in response.data


def test_add_leave_database_error(admin_client, monkeypatch):
    monkeypatch.setattr("app.get_all_employees", employee_list)

    def raise_error(*args, **kwargs):
        raise Exception("Database error")

    monkeypatch.setattr("app.add_leave_request", raise_error)

    response = admin_client.post(
        "/leaves/add",
        data=valid_leave_form()
    )

    assert response.status_code == 200
    assert b"Unable to submit leave request" in response.data


# EDIT LEAVE REQUEST

def test_edit_leave_not_found(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: None
    )

    response = admin_client.get("/leaves/999/edit")

    assert response.status_code == 404


def test_edit_leave_page_loads(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: leave_record()
    )

    response = admin_client.get("/leaves/1/edit")

    assert response.status_code == 200


def test_edit_leave_success(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: leave_record()
    )

    update_mock = patch("app.update_leave_request")
    mock_update = update_mock.start()

    try:
        response = admin_client.post(
            "/leaves/1/edit",
            data={
                "start_date": "2026-12-30",
                "end_date": "2026-12-31",
                "reason": "Updated personal work"
            }
        )

        assert response.status_code == 302
        assert response.location.endswith("/leaves")
        mock_update.assert_called_once()
    finally:
        update_mock.stop()


def test_edit_leave_missing_dates(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: leave_record()
    )

    response = admin_client.post(
        "/leaves/1/edit",
        data={
            "start_date": "",
            "end_date": "2026-12-30",
            "reason": "Personal work"
        }
    )

    assert response.status_code == 200
    assert b"both leave dates" in response.data


def test_edit_leave_invalid_dates(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: leave_record()
    )

    response = admin_client.post(
        "/leaves/1/edit",
        data={
            "start_date": "invalid-date",
            "end_date": "2026-12-30",
            "reason": "Personal work"
        }
    )

    assert response.status_code == 200
    assert b"valid leave dates" in response.data


def test_edit_leave_invalid_date_order(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: leave_record()
    )

    response = admin_client.post(
        "/leaves/1/edit",
        data={
            "start_date": "2026-12-31",
            "end_date": "2026-12-29",
            "reason": "Personal work"
        }
    )

    assert response.status_code == 200
    assert b"End date cannot be before start date" in response.data


def test_edit_leave_missing_reason(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: leave_record()
    )

    response = admin_client.post(
        "/leaves/1/edit",
        data={
            "start_date": "2026-12-29",
            "end_date": "2026-12-30",
            "reason": ""
        }
    )

    assert response.status_code == 200
    assert b"reason for leave" in response.data


def test_edit_leave_database_error(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: leave_record()
    )

    def raise_error(*args, **kwargs):
        raise Exception("Database error")

    monkeypatch.setattr("app.update_leave_request", raise_error)

    response = admin_client.post(
        "/leaves/1/edit",
        data={
            "start_date": "2026-12-29",
            "end_date": "2026-12-30",
            "reason": "Personal work"
        }
    )

    assert response.status_code == 200
    assert b"Unable to update leave request" in response.data


# APPROVE OR REJECT LEAVE

def test_update_leave_status_not_found(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: None
    )

    response = admin_client.post(
        "/leaves/999/status",
        data={"status": "Approved"}
    )

    assert response.status_code == 404


def test_approve_leave_success(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: leave_record()
    )

    status_mock = patch("app.update_leave_status")
    mock_status = status_mock.start()

    try:
        response = admin_client.post(
            "/leaves/1/status",
            data={"status": "Approved"}
        )

        assert response.status_code == 302
        assert response.location.endswith("/leaves")
        mock_status.assert_called_once_with(1, "Approved")
    finally:
        status_mock.stop()


def test_reject_leave_success(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: leave_record()
    )

    status_mock = patch("app.update_leave_status")
    mock_status = status_mock.start()

    try:
        response = admin_client.post(
            "/leaves/1/status",
            data={"status": "Rejected"}
        )

        assert response.status_code == 302
        assert response.location.endswith("/leaves")
        mock_status.assert_called_once_with(1, "Rejected")
    finally:
        status_mock.stop()


def test_update_leave_status_invalid(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: leave_record()
    )

    response = admin_client.post(
        "/leaves/1/status",
        data={"status": "Pending"}
    )

    assert response.status_code == 400
    assert b"Invalid leave status" in response.data


def test_update_leave_status_database_error(admin_client, monkeypatch):
    monkeypatch.setattr(
        "app.get_leave_request_by_id",
        lambda leave_id: leave_record()
    )

    def raise_error(*args, **kwargs):
        raise Exception("Database error")

    monkeypatch.setattr("app.update_leave_status", raise_error)

    response = admin_client.post(
        "/leaves/1/status",
        data={"status": "Approved"}
    )

    assert response.status_code == 500
    assert b"Unable to update leave status" in response.data


# DELETE LEAVE REQUEST

def test_delete_leave_success(admin_client, monkeypatch):
    delete_mock = patch("app.delete_leave_request")
    mock_delete = delete_mock.start()

    try:
        response = admin_client.post("/leaves/1/delete")

        assert response.status_code == 302
        assert response.location.endswith("/leaves")
        mock_delete.assert_called_once_with(1)
    finally:
        delete_mock.stop()


def test_delete_leave_database_error(admin_client, monkeypatch):
    def raise_error(leave_id):
        raise Exception("Database error")

    monkeypatch.setattr("app.delete_leave_request", raise_error)

    response = admin_client.post("/leaves/1/delete")

    assert response.status_code == 400
    assert b"Unable to delete leave request" in response.data
