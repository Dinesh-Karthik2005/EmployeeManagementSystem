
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
