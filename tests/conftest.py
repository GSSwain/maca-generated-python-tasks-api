import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from src.app.database import Base, get_db
from src.app.main import app

# Use a standard in-memory SQLite URL.
# StaticPool is required to keep the same connection open for the duration of the test session
# because SQLite :memory: databases are unique to each connection.
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    """
    Create a single engine and schema for the entire test session.
    """
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db_session(setup_test_db):
    """
    Provides a database session for unit tests.
    Ensures each test starts with a clean state by using a transaction.
    """
    engine = setup_test_db
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    
    # Start a transaction
    session.begin()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.rollback()
        session.close()

@pytest.fixture
def client(setup_test_db):
    """
    FastAPI TestClient with a mocked get_db dependency.
    Each request uses a fresh session to ensure isolation.
    """
    engine = setup_test_db
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    response = TestClient(app)
    yield response
    app.dependency_overrides.clear()