from review import Comment, parse_review

CHANGED = {("src/cart.py", 12), ("src/cart.py", 13)}

# Exemple : réponses réelles enregistrées une fois (cassettes), dont les formes abîmées
CASSETTE_TEXT_BEFORE_JSON = """Here is my review:
[{"file": "src/cart.py", "line": 12, "message": "Empty cart returns 404"}]"""
CASSETTE_INVENTED_LINE = """[{"file": "src/cart.py", "line": 99, "message": "Not in the diff"},
 {"file": "src/cart.py", "line": 13, "message": "Missing test for qty=0"}]"""
CASSETTE_BAD_TYPES = """[{"file": "src/cart.py", "line": "12", "message": "line is a string"},
 {"file": "src/cart.py", "line": 12}]"""
CASSETTE_DUPLICATE = """[{"file": "src/cart.py", "line": 12, "message": "Empty cart returns 404"},
 {"file": "src/cart.py", "line": 12, "message": "Empty cart returns 404"}]"""
CASSETTE_NO_JSON = "I could not review this diff."
CASSETTE_BRACKET_IN_PROSE = """Checked [3] files.
[{"file": "src/cart.py", "line": 13, "message": "Missing test for qty=0"}]"""


# Bien : chaque test rejoue une cassette, aucun appel au modèle
def test_tolerates_text_before_json():
    assert parse_review(CASSETTE_TEXT_BEFORE_JSON, CHANGED) == [
        Comment("src/cart.py", 12, "Empty cart returns 404")
    ]


def test_drops_comment_on_line_outside_the_diff():
    assert parse_review(CASSETTE_INVENTED_LINE, CHANGED) == [
        Comment("src/cart.py", 13, "Missing test for qty=0")
    ]


def test_drops_items_with_wrong_types_or_missing_fields():
    assert parse_review(CASSETTE_BAD_TYPES, CHANGED) == []


def test_posts_a_duplicate_only_once():
    assert len(parse_review(CASSETTE_DUPLICATE, CHANGED)) == 1


def test_no_json_gives_no_comment_instead_of_a_crash():
    assert parse_review(CASSETTE_NO_JSON, CHANGED) == []


def test_skips_a_bracket_that_is_not_json():
    assert parse_review(CASSETTE_BRACKET_IN_PROSE, CHANGED) == [
        Comment("src/cart.py", 13, "Missing test for qty=0")
    ]
