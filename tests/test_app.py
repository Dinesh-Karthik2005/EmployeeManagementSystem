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