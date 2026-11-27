# tests/test_users.py
import pytest


# Bien : le cas nominal vérifie la réponse puis relit la ressource créée
def test_create_user_returns_201_and_can_be_read(api, unique_email):
    created = api.post("/users", json={"email": unique_email, "name": "Grace"})

    assert created.status_code == 201
    body = created.json()
    assert body["email"] == unique_email
    assert body["name"] == "Grace"
    assert api.get(f"/users/{body['id']}").json() == body


# Bien : les entrées invalides dans un seul test paramétré, un id par cas
@pytest.mark.parametrize(
    ("payload_update", "reason"),
    [
        pytest.param({"email": None}, "email manquant", id="email-manquant"),
        pytest.param({"email": "pas-un-email"}, "format", id="email-invalide"),
        pytest.param({"name": ""}, "nom vide", id="nom-vide"),
        pytest.param({"name": "a" * 51}, "nom trop long", id="nom-51-caracteres"),
    ],
)
def test_create_user_rejects_invalid_payload(api, unique_email, payload_update, reason):
    payload = {"email": unique_email, "name": "Grace"} | payload_update
    payload = {key: value for key, value in payload.items() if value is not None}

    response = api.post("/users", json=payload)

    assert response.status_code == 422, reason


# Bien : la valeur limite haute acceptée
def test_name_of_50_characters_is_accepted(api, unique_email):
    response = api.post("/users", json={"email": unique_email, "name": "a" * 50})

    assert response.status_code == 201


# Bien : la règle d'unicité
def test_duplicate_email_is_rejected(api, unique_email):
    api.post("/users", json={"email": unique_email, "name": "Grace"})

    response = api.post("/users", json={"email": unique_email, "name": "Ada"})

    assert response.status_code == 409


# Bien : la ressource absente
def test_unknown_user_returns_404(api):
    assert api.get("/users/00000000-0000-0000-0000-000000000000").status_code == 404


# Bien : l'authentification sur les deux routes
@pytest.mark.parametrize(
    ("method", "path"), [("post", "/users"), ("get", "/users/any-id")]
)
def test_routes_require_a_token(anonymous_api, method, path):
    response = getattr(anonymous_api, method)(path)

    assert response.status_code == 401
