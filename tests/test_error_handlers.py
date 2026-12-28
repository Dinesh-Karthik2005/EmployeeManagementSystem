
from werkzeug.exceptions import BadRequest, Forbidden, InternalServerError, NotFound


def test_forbidden_error_handler(app):
    with app.test_request_context("/"):
        response = app.handle_http_exception(Forbidden())

    assert response[1] == 403


def test_not_found_error_handler_directly(app):
    with app.test_request_context("/missing"):
        response = app.handle_http_exception(NotFound())

    assert response[1] == 404


def test_internal_server_error_handler(app):
    with app.test_request_context("/"):
        response = app.handle_http_exception(InternalServerError())

    assert response[1] == 500


def test_unexpected_handler_passes_http_exception(app):
    with app.test_request_context("/"):
        response = app.handle_user_exception(
            BadRequest("Invalid request")
        )

    assert response.code == 400
