import base64
import json

from conftest import ADA, ADA_HEADERS, GRACE

URL = f"/customers/{ADA}/orders"


# Good: test 1, three pages with no duplicate and no gap, even if an order arrives between two calls
def test_pages_cover_every_order_once_even_when_a_new_order_arrives(client, db):
    first = client.get(URL, params={"limit": 3}, headers=ADA_HEADERS).json()
    db.execute(
        "INSERT INTO orders (id, customer_id, status, total_cents, created_at) "
        "VALUES (10, %s, 'pending', 500, now())",
        (ADA,),
    )
    second = client.get(URL, params={"limit": 3, "cursor": first["next_cursor"]}, headers=ADA_HEADERS).json()
    third = client.get(URL, params={"limit": 3, "cursor": second["next_cursor"]}, headers=ADA_HEADERS).json()

    ids = [item["id"] for page in (first, second, third) for item in page["items"]]
    assert ids == [7, 6, 5, 4, 3, 2, 1]


# Good: test 2, the last page returns a null next_cursor
def test_last_page_has_no_next_cursor(client):
    body = client.get(URL, params={"limit": 7}, headers=ADA_HEADERS).json()

    assert len(body["items"]) == 7
    assert body["next_cursor"] is None


# Good: test 3, ada asking for grace's orders gets a 404 in Problem Details format
def test_another_customer_gets_404(client):
    response = client.get(f"/customers/{GRACE}/orders", headers=ADA_HEADERS)

    assert response.status_code == 404
    assert response.headers["content-type"] == "application/problem+json"


# Good: test 4, limit=500 is rejected and a missing limit defaults to 20
def test_limit_is_capped_and_defaults_to_20(client, db):
    for order_id in range(100, 130):
        db.execute(
            "INSERT INTO orders (id, customer_id, status, total_cents, created_at) "
            "VALUES (%s, %s, 'paid', 100, '2026-01-01T00:00:00Z')",
            (order_id, ADA),
        )

    assert client.get(URL, params={"limit": 500}, headers=ADA_HEADERS).status_code == 422
    assert len(client.get(URL, headers=ADA_HEADERS).json()["items"]) == 20


# Good: test 5, a cursor edited by hand returns 400 as application/problem+json, never 500
def test_tampered_cursor_gives_400(client):
    bad_date = base64.urlsafe_b64encode(json.dumps({"c": "yesterday", "i": 3}).encode()).decode()

    for cursor in ("not-a-cursor", bad_date):
        response = client.get(URL, params={"cursor": cursor}, headers=ADA_HEADERS)
        assert response.status_code == 400
        assert response.headers["content-type"] == "application/problem+json"
        assert response.json()["type"] == "https://my-api.example.com/problems/invalid-cursor"


# Good: test 6, the status=shipped filter only returns shipped orders
def test_status_filter(client):
    body = client.get(URL, params={"status": "shipped"}, headers=ADA_HEADERS).json()

    assert [item["id"] for item in body["items"]] == [6, 3, 2]
    assert {item["status"] for item in body["items"]} == {"shipped"}


# Good: an unknown status is rejected with 422, and without a token the answer is 401
def test_unknown_status_and_missing_token(client):
    assert client.get(URL, params={"status": "lost"}, headers=ADA_HEADERS).status_code == 422
    assert client.get(URL).status_code == 401
