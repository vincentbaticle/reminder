# tests/test_users.py
import pytest


# Good: the happy path checks the response then reads the created resource again
def test_create_user_returns_201_and_can_be_read(api, unique_email):
    created = api.post("/users", json={"email": unique_email, "name": "Grace"})

    assert created.status_code == 201
    body = created.json()
    assert body["email"] == unique_email
    assert body["name"] == "Grace"
    assert api.get(f"/users/{body['id']}").json() == body


# Good: invalid inputs in a single parametrized test, one id per case
@pytest.mark.parametrize(
    ("payload_update", "reason"),
    [
        pytest.param({"email": None}, "missing email", id="missing-email"),
        pytest.param({"email": "not-an-email"}, "format", id="invalid-email"),
        pytest.param({"name": ""}, "empty name", id="empty-name"),
        pytest.param({"name": "a" * 51}, "name too long", id="name-51-characters"),
    ],
)
def test_create_user_rejects_invalid_payload(api, unique_email, payload_update, reason):
    payload = {"email": unique_email, "name": "Grace"} | payload_update
    payload = {key: value for key, value in payload.items() if value is not None}

    response = api.post("/users", json=payload)

    assert response.status_code == 422, reason


# Good: the upper boundary value accepted
def test_name_of_50_characters_is_accepted(api, unique_email):
    response = api.post("/users", json={"email": unique_email, "name": "a" * 50})

    assert response.status_code == 201


# Good: the uniqueness rule
def test_duplicate_email_is_rejected(api, unique_email):
    api.post("/users", json={"email": unique_email, "name": "Grace"})

    response = api.post("/users", json={"email": unique_email, "name": "Ada"})

    assert response.status_code == 409


# Good: the missing resource
def test_unknown_user_returns_404(api):
    assert api.get("/users/00000000-0000-0000-0000-000000000000").status_code == 404


# Good: authentication on both routes
@pytest.mark.parametrize(
    ("method", "path"), [("post", "/users"), ("get", "/users/any-id")]
)
def test_routes_require_a_token(anonymous_api, method, path):
    response = getattr(anonymous_api, method)(path)

    assert response.status_code == 401
