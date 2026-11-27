# tests/conftest.py
import os
import uuid

import httpx
import pytest

BASE_URL = os.environ["API_BASE_URL"]


# Good: one token per session, secrets read from the environment
@pytest.fixture(scope="session")
def token() -> str:
    response = httpx.post(
        f"{BASE_URL}/auth/token",
        data={
            "client_id": os.environ["TEST_CLIENT_ID"],
            "client_secret": os.environ["TEST_CLIENT_SECRET"],
        },
    )
    response.raise_for_status()
    return response.json()["access_token"]


# Good: an authenticated client, closed cleanly after the test
@pytest.fixture
def api(token):
    with httpx.Client(
        base_url=BASE_URL, headers={"Authorization": f"Bearer {token}"}, timeout=10
    ) as client:
        yield client


# Good: a client without a token for the authentication tests
@pytest.fixture
def anonymous_api():
    with httpx.Client(base_url=BASE_URL, timeout=10) as client:
        yield client


# Good: a unique email per test, to run in parallel without collisions
@pytest.fixture
def unique_email() -> str:
    return f"grace+{uuid.uuid4().hex[:8]}@example.test"
