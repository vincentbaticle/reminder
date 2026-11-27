# tests/conftest.py
import os
import uuid

import httpx
import pytest

BASE_URL = os.environ["API_BASE_URL"]


# Bien : un jeton par session, secrets lus dans l'environnement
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


# Bien : un client authentifié, fermé proprement après le test
@pytest.fixture
def api(token):
    with httpx.Client(
        base_url=BASE_URL, headers={"Authorization": f"Bearer {token}"}, timeout=10
    ) as client:
        yield client


# Bien : un client sans jeton pour les tests d'authentification
@pytest.fixture
def anonymous_api():
    with httpx.Client(base_url=BASE_URL, timeout=10) as client:
        yield client


# Bien : un e-mail unique par test, pour paralléliser sans collision
@pytest.fixture
def unique_email() -> str:
    return f"grace+{uuid.uuid4().hex[:8]}@example.test"
