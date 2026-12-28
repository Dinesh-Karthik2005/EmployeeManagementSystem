
import pytest
import mysql.connector

from app.extensions import get_db_connection


def test_get_db_connection_reraises_mysql_error(monkeypatch):
    database_error = mysql.connector.Error("Database connection failed")

    monkeypatch.setattr(
        "app.extensions.mysql.connector.connect",
        lambda **kwargs: (_ for _ in ()).throw(database_error)
    )

    with pytest.raises(
        mysql.connector.Error,
        match="Database connection failed"
    ):
        get_db_connection()
