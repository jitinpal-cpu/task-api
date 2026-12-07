import os

os.environ.setdefault("SESSION_SECRET", "test-secret")
os.environ.setdefault("GITHUB_CLIENT_ID", "test-id")
os.environ.setdefault("GITHUB_CLIENT_SECRET", "test-secret")

import pytest
from itertools import count
from fastapi.testclient import TestClient

import main


@pytest.fixture(autouse=True)
def reset_state():
    main.tasks.clear()
    main.ids = count(1)
    yield
    main.app.dependency_overrides.clear()


@pytest.fixture
def client():
    return TestClient(main.app)


@pytest.fixture
def signed_in(client):
    main.app.dependency_overrides[main.current_user] = lambda: "testuser"
    return client