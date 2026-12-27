from fastapi.testclient import TestClient
from main import app
from core.database import create_engine, sessionmaker, get_db, Base
from sqlalchemy import StaticPool
import pytest
from faker import Faker
from users.models import UserModel, UserType
from tasks.models import TaskModel


SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={
                       "check_same_thread": False}, poolclass=StaticPool)

TestSessinLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# module
@pytest.fixture(scope="package")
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


@pytest.fixture(scope="package", autouse=True)
def generate_mock_data(db_session):
    fake = Faker()

    user = UserModel(username="usertest",
                     email="user@test.com", usertype=UserType.User)
    user.set_password("1234")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    print(f"User created with username: {user.username} and ID: {user.id}")

    tasks_list = []

    for _ in range(10):
        tasks_list.append(
            TaskModel(
                user_id=user.id,
                title=fake.sentence(nb_words=6),
                description=fake.text(),
                is_completed=fake.boolean()
            )
        )

    db_session.add_all(tasks_list)
    db_session.commit()
    print(f"10 tasks created for user with ID: {user.id}")
