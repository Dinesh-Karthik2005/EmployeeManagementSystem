
import importlib

import pytest
import app.config as config_module


def test_missing_secret_key_raises_runtime_error(monkeypatch):
    original_getenv = config_module.os.getenv

    def fake_getenv(key, default=None):
        values = {
            "SECRET_KEY": None,
            "MYSQL_USER": "test_user",
            "MYSQL_PASSWORD": "test_password",
            "MYSQL_DATABASE": "test_database",
        }

        return values.get(key, original_getenv(key, default))

    monkeypatch.setattr(config_module.os, "getenv", fake_getenv)

    with pytest.raises(RuntimeError, match="SECRET_KEY is missing"):
        importlib.reload(config_module)


def test_incomplete_database_configuration_raises_runtime_error(monkeypatch):
    original_getenv = config_module.os.getenv

    def fake_getenv(key, default=None):
        values = {
            "SECRET_KEY": "test-secret-key",
            "MYSQL_USER": "test_user",
            "MYSQL_PASSWORD": "test_password",
            "MYSQL_DATABASE": None,
        }

        return values.get(key, original_getenv(key, default))

    monkeypatch.setattr(config_module.os, "getenv", fake_getenv)

    with pytest.raises(
        RuntimeError,
        match="Database configuration is incomplete"
    ):
        importlib.reload(config_module)
