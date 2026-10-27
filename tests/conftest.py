import pytest
from app import create_app


@pytest.fixture()
def app(tmp_path):
    database = tmp_path / "test.sqlite3"
    app = create_app({"TESTING": True, "DATABASE": str(database), "WTF_CSRF_ENABLED": False})
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()
