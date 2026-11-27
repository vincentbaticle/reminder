import json
import os
from pathlib import Path

import jsonschema
import psycopg
import pytest

HERE = Path(__file__).parent


# Example: an empty database for each test, filled with the schema and data of the exercise
@pytest.fixture
def conn():
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as conn:
        conn.execute("DROP TABLE IF EXISTS products")
        conn.execute((HERE / "catalog.sql").read_text())
        conn.execute((HERE / "data.sql").read_text())
        yield conn


# Good: @> keeps the red t-shirts in M, even with an extra attribute
def test_containment_query_finds_red_m_tshirts(conn):
    rows = conn.execute((HERE / "red_m_tshirts.sql").read_text()).fetchall()
    assert sorted(product_id for product_id, _ in rows) == [1, 5]


# Good: the query can go through the GIN index
def test_query_can_use_the_gin_index(conn):
    conn.execute("SET enable_seqscan = off")
    plan = conn.execute("EXPLAIN " + (HERE / "red_m_tshirts.sql").read_text()).fetchall()
    assert "products_attributes_gin" in "\n".join(line for (line,) in plan)


# Good: the database rejects attributes that are not a JSON object
def test_attributes_must_be_an_object(conn):
    with pytest.raises(psycopg.errors.CheckViolation):
        conn.execute(
            "INSERT INTO products (id, name, category, price_cents, attributes) "
            "VALUES (6, 'Cap', 'cap', 1500, '[\"red\"]')"
        )


# Good: the database rejects a negative price
def test_price_cannot_be_negative(conn):
    with pytest.raises(psycopg.errors.CheckViolation):
        conn.execute("INSERT INTO products (id, name, category, price_cents) VALUES (7, 'Bag', 'bag', -1)")


# Example: the JSON Schema of the tshirt category, read from its file
SCHEMA = json.loads((HERE / "tshirt.schema.json").read_text())


# Good: valid attributes pass
def test_valid_attributes_pass():
    jsonschema.validate({"color": "red", "size": "M"}, SCHEMA)


# Good: a size outside the list is refused with the message quoted in the page
def test_unknown_size_is_refused_with_a_clear_message():
    with pytest.raises(jsonschema.ValidationError) as error:
        jsonschema.validate({"color": "red", "size": "XXL"}, SCHEMA)
    assert error.value.message == "'XXL' is not one of ['S', 'M', 'L', 'XL']"


# Good: a typo in an attribute name is refused
def test_misspelled_attribute_is_refused():
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate({"colour": "red", "color": "red", "size": "M"}, SCHEMA)
