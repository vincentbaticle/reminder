import json
import os
from pathlib import Path

import jsonschema
import psycopg
import pytest

HERE = Path(__file__).parent


# Exemple : une base vide à chaque test, remplie avec le schéma et les données de l'exercice
@pytest.fixture
def conn():
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as conn:
        conn.execute("DROP TABLE IF EXISTS products")
        conn.execute((HERE / "catalog.sql").read_text())
        conn.execute((HERE / "data.sql").read_text())
        yield conn


# Bien : @> garde les t-shirts rouges en M, même avec un attribut en plus
def test_containment_query_finds_red_m_tshirts(conn):
    rows = conn.execute((HERE / "red_m_tshirts.sql").read_text()).fetchall()
    assert sorted(product_id for product_id, _ in rows) == [1, 5]


# Bien : la requête peut passer par l'index GIN
def test_query_can_use_the_gin_index(conn):
    conn.execute("SET enable_seqscan = off")
    plan = conn.execute("EXPLAIN " + (HERE / "red_m_tshirts.sql").read_text()).fetchall()
    assert "products_attributes_gin" in "\n".join(line for (line,) in plan)


# Bien : la base refuse des attributs qui ne sont pas un objet JSON
def test_attributes_must_be_an_object(conn):
    with pytest.raises(psycopg.errors.CheckViolation):
        conn.execute(
            "INSERT INTO products (id, name, category, price_cents, attributes) "
            "VALUES (6, 'Casquette', 'cap', 1500, '[\"red\"]')"
        )


# Bien : la base refuse un prix négatif
def test_price_cannot_be_negative(conn):
    with pytest.raises(psycopg.errors.CheckViolation):
        conn.execute("INSERT INTO products (id, name, category, price_cents) VALUES (7, 'Sac', 'bag', -1)")


# Exemple : le JSON Schema de la catégorie tshirt, lu depuis son fichier
SCHEMA = json.loads((HERE / "tshirt.schema.json").read_text())


# Bien : des attributs valides passent
def test_valid_attributes_pass():
    jsonschema.validate({"color": "red", "size": "M"}, SCHEMA)


# Bien : une taille hors liste est refusée avec le message cité dans la page
def test_unknown_size_is_refused_with_a_clear_message():
    with pytest.raises(jsonschema.ValidationError) as error:
        jsonschema.validate({"color": "red", "size": "XXL"}, SCHEMA)
    assert error.value.message == "'XXL' is not one of ['S', 'M', 'L', 'XL']"


# Bien : une faute de frappe dans un nom d'attribut est refusée
def test_misspelled_attribute_is_refused():
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate({"colour": "red", "color": "red", "size": "M"}, SCHEMA)
