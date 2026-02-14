import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.core.db import engine
from app.main import app


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def clean_db():
    """
    Авто-очистка таблиц перед каждым тестом.
    Так тесты независимы друг от друга.
    """
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE campaign_schedules RESTART IDENTITY CASCADE"))
        conn.execute(text("TRUNCATE TABLE rule_evaluation_logs RESTART IDENTITY CASCADE"))
        conn.execute(text("TRUNCATE TABLE campaigns RESTART IDENTITY CASCADE"))
    yield
