import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app import models
from app.database import Base, get_db
from app.main import app
from app.security import hash_password
from tests.helpers import new_customer, new_driver, new_vehicle

TEST_DB_NAME = "dispatch_test"
PASSWORD = "password123"


def login(client, email, password=PASSWORD):
    res = client.post("/auth/login", data={"username": email, "password": password})
    assert res.status_code == 200, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture(scope="session")
def engine():
    """A separate database, so tests can never touch your development data."""
    url = make_url(os.environ["DATABASE_URL"]).set(database=TEST_DB_NAME)

    admin = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        exists = conn.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": TEST_DB_NAME},
        )
        if not exists:
            conn.execute(text(f'CREATE DATABASE "{TEST_DB_NAME}"'))
    admin.dispose()

    test_engine = create_engine(url)
    Base.metadata.create_all(test_engine)
    yield test_engine
    Base.metadata.drop_all(test_engine)
    test_engine.dispose()


@pytest.fixture(autouse=True)
def clean_tables(engine):
    """Empty every table after each test."""
    yield
    names = ", ".join(t.name for t in Base.metadata.sorted_tables)
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {names} RESTART IDENTITY CASCADE"))


@pytest.fixture
def db(engine):
    with sessionmaker(bind=engine)() as session:
        yield session


@pytest.fixture
def client(engine):
    """A test client whose requests use the test database."""
    testing_session = sessionmaker(bind=engine, autoflush=False)

    def override_get_db():
        session = testing_session()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def dispatcher_headers(client, db):
    db.add(
        models.User(
            email="boss@test.dev",
            hashed_password=hash_password(PASSWORD),
            role=models.Role.DISPATCHER,
        )
    )
    db.commit()
    return login(client, "boss@test.dev")


@pytest.fixture
def customer(client, dispatcher_headers):
    return new_customer(client, dispatcher_headers)


@pytest.fixture
def driver(client, dispatcher_headers):
    return new_driver(client, dispatcher_headers)


@pytest.fixture
def vehicle(client, dispatcher_headers):
    return new_vehicle(client, dispatcher_headers)


@pytest.fixture
def driver_with_login(client, db, dispatcher_headers):
    """Returns a function that creates a driver plus a login for them."""

    def _make(name, email):
        created = new_driver(client, dispatcher_headers, name=name)
        db.add(
            models.User(
                email=email,
                hashed_password=hash_password(PASSWORD),
                role=models.Role.DRIVER,
                driver_id=created["id"],
            )
        )
        db.commit()
        return created, login(client, email)

    return _make