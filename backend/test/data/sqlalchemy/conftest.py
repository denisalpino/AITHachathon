import sys

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, ".")

from core.settings import settings
from data.sqlalchemy.models.base import Base


@pytest.fixture(scope="session")
def engine():
    """Create database engine for tests."""
    db_url = settings.app.postgres.connection_string
    engine = create_engine(db_url, echo=False)
    return engine


@pytest.fixture(scope="session")
def tables(engine):
    """Create all tables."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session(engine, tables):
    """Create database session for tests."""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()