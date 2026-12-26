
import pytest
from unittest.mock import MagicMock

import app as app_module
from app import create_app


@pytest.fixture
def admin_user():
    user = MagicMock()
    user.get_id.return_value = "1"
    user.is_authenticated = True
    user.is_active = True
    user.is_anonymous = False
    user.role = "Admin"
    return user


@pytest.fixture
def employee_user():
    user = MagicMock()
    user.get_id.return_value = "2"
    user.is_authenticated = True
    user.is_active = True
    user.is_anonymous = False
    user.role = "Employee"
    return user


@pytest.fixture
def app(monkeypatch, admin_user, employee_user):
    users = {
        "1": admin_user,
        "2": employee_user
    }

    monkeypatch.setattr(
        app_module,
        "get_user_by_id",
        lambda user_id: users.get(str(user_id))
    )

    application = create_app()

    application.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        SECRET_KEY="test-secret-key"
    )

    yield application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def admin_client(app, admin_user):
    client = app.test_client()

    with client.session_transaction() as session:
        session["_user_id"] = admin_user.get_id()
        session["_fresh"] = True

    return client


@pytest.fixture
def employee_client(app, employee_user):
    client = app.test_client()

    with client.session_transaction() as session:
        session["_user_id"] = employee_user.get_id()
        session["_fresh"] = True

    return client
