from fastapi.testclient import TestClient
from main import app
from core.database import create_engine, sessionmaker, get_db, Base
from sqlalchemy import StaticPool
import pytest

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={
                       "check_same_thread": False}, poolclass=StaticPool)

TestSessinLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# module
@pytest.fixture(scope="module")
def db_session():
    db = TestSessinLocal()
    try:
        yield db
    finally:
        db.close()


# module
@pytest.fixture(scope="module", autouse=True)
def override_dependencies(db_session):
    app.dependency_overrides[get_db] = lambda: db_session
    yield
    app.dependency_overrides.pop(get_db, None)


# session
@pytest.fixture(scope="session", autouse=True)
def tear_up_and_down_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


# function
@pytest.fixture(scope="function")
def anon_client():
    client = TestClient(app)
    yield client
