import importlib
import os
import dotenv
import pytest

import flaskblog.config as config_module


@pytest.fixture(autouse=True)
def isolated_dotenv(monkeypatch):
    """Prevent reload_config() from re-reading .env during config tests."""
    monkeypatch.setattr(dotenv, "load_dotenv", lambda *a, **k: False)


def reload_config():
    return importlib.reload(config_module).Config


def test_default_sqlite_uri(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    cfg = reload_config()
    assert cfg.SQLALCHEMY_DATABASE_URI == "sqlite:///site.db"


def test_postgres_prefix_is_rewritten(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgres://user:pass@host:5432/db")
    cfg = reload_config()
    assert cfg.SQLALCHEMY_DATABASE_URI == "postgresql://user:pass@host:5432/db"


def test_postgresql_url_left_untouched(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@host:5432/db")
    cfg = reload_config()
    assert cfg.SQLALCHEMY_DATABASE_URI == "postgresql://user:pass@host:5432/db"


def test_secret_key_from_env(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "super-secret")
    cfg = reload_config()
    assert cfg.SECRET_KEY == "super-secret"


def test_secret_key_missing_raises_error(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SECRET_KEY environment variable is not set"):
        reload_config()


def test_mail_credentials_from_env(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "super-secret")
    monkeypatch.setenv("EMAIL_USER", "mailer@example.com")
    monkeypatch.setenv("EMAIL_PASS", "mailpass")
    cfg = reload_config()
    assert cfg.MAIL_USERNAME == "mailer@example.com"
    assert cfg.MAIL_PASSWORD == "mailpass"


def test_mail_static_settings(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "super-secret")
    monkeypatch.setenv("MAIL_SERVER", "smtp.gmail.com")
    monkeypatch.setenv("MAIL_PORT", "587")
    monkeypatch.setenv("MAIL_USE_TLS", "True")
    cfg = reload_config()
    assert cfg.MAIL_SERVER == "smtp.gmail.com"
    assert cfg.MAIL_PORT == 587
    assert cfg.MAIL_USE_TLS is True


def test_mail_defaults_without_env(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "super-secret")
    monkeypatch.delenv("MAIL_SERVER", raising=False)
    monkeypatch.delenv("MAIL_PORT", raising=False)
    monkeypatch.delenv("MAIL_USE_TLS", raising=False)
    cfg = reload_config()
    assert cfg.MAIL_SERVER == "sandbox.smtp.mailtrap.io"
    assert cfg.MAIL_PORT == 2525
    assert cfg.MAIL_USE_TLS is True


def test_session_cookie_secure_render(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "super-secret")
    monkeypatch.setenv("RENDER", "true")
    monkeypatch.delenv("SESSION_COOKIE_SECURE", raising=False)
    cfg = reload_config()
    assert cfg.SESSION_COOKIE_SECURE is True


def test_session_cookie_secure_local_dev(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "super-secret")
    monkeypatch.delenv("RENDER", raising=False)
    monkeypatch.delenv("SESSION_COOKIE_SECURE", raising=False)
    cfg = reload_config()
    assert cfg.SESSION_COOKIE_SECURE is False


def teardown_module(module):
    # Restore the module to its default (env-independent) state for other tests.
    os.environ.pop("DATABASE_URL", None)
    importlib.reload(config_module)
