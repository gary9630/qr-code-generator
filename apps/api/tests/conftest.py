import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

os.environ.setdefault("DATABASE_URL", "sqlite:///./test-catqr.db")
os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ.setdefault("IP_HASH_SECRET", "test-ip-secret")
os.environ.setdefault("ALLOW_INSECURE_TOKEN_MUTATIONS", "true")
os.environ.setdefault("PUBLIC_BASE_URL", "http://testserver")
os.environ.setdefault("ADMIN_SEED_EMAIL", "admin@example.com")
os.environ.setdefault("ADMIN_SEED_PASSWORD", "change-me")


@pytest.fixture()
def client():
    from app.db.base import Base
    from app.db.session import engine
    from app.main import app

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)

