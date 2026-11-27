import pytest
from scanner import detect_type, is_acceptable

PDF = b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n"
PNG = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
JPEG = b"\xff\xd8\xff\xe0\x00\x10JFIF"
SVG = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'


# Bien : le type réel se lit dans les premiers octets
@pytest.mark.parametrize(
    ("head", "expected"),
    [
        pytest.param(PDF, "application/pdf", id="pdf"),
        pytest.param(PNG, "image/png", id="png"),
        pytest.param(JPEG, "image/jpeg", id="jpeg"),
        pytest.param(SVG, None, id="svg-not-allowed"),
        pytest.param(b"", None, id="empty"),
    ],
)
def test_detect_type(head, expected):
    assert detect_type(head) == expected


# Bien : un SVG piégé déclaré comme PNG est refusé
def test_svg_declared_as_png_is_refused():
    assert not is_acceptable(SVG, "image/png")


# Bien : un PDF déclaré comme image est refusé, même si le fichier est sain
def test_pdf_declared_as_image_is_refused():
    assert not is_acceptable(PDF, "image/jpeg")


# Bien : un fichier dont le contenu correspond au type déclaré est accepté
def test_matching_type_is_accepted():
    assert is_acceptable(PNG, "image/png")
