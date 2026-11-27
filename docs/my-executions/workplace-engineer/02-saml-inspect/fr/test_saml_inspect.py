"""Tests for saml_inspect, on SAML responses built by the test."""

import base64
import hashlib
from datetime import UTC, datetime

import pytest
from defusedxml import EntitiesForbidden
from saml_inspect import main

OLD_CERT = b"certificat de signature 2025, enregistre dans l'application"
NEW_CERT = b"certificat de signature 2026, active dimanche par le fournisseur"
ENTITY_BOMB = b"""<?xml version="1.0"?>
<!DOCTYPE bomb [
  <!ENTITY a "aaaaaaaaaa">
  <!ENTITY b "&a;&a;&a;&a;&a;&a;&a;&a;&a;&a;">
  <!ENTITY c "&b;&b;&b;&b;&b;&b;&b;&b;&b;&b;">
]>
<samlp:Response xmlns:samlp="urn:oasis:names:tc:SAML:2.0:protocol">&c;</samlp:Response>"""


def saml_response(cert: bytes, conditions: str = 'NotBefore="2026-11-30T09:04:58Z" NotOnOrAfter="2026-11-30T09:09:58Z"',
                  name_id: str = "ada@acme.example") -> str:
    """Build a base64 SAMLResponse like the one captured in the browser."""
    xml = f"""<samlp:Response xmlns:samlp="urn:oasis:names:tc:SAML:2.0:protocol"
    xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion" xmlns:ds="http://www.w3.org/2000/09/xmldsig#"
    Destination="https://expenses.acme.example/saml/acs">
  <saml:Issuer>https://idp.acme.example</saml:Issuer>
  <saml:Assertion>
    <ds:Signature><ds:KeyInfo><ds:X509Data>
      <ds:X509Certificate>{base64.encodebytes(cert).decode()}</ds:X509Certificate>
    </ds:X509Data></ds:KeyInfo></ds:Signature>
    <saml:Subject>
      <saml:NameID>{name_id}</saml:NameID>
      <saml:SubjectConfirmation>
        <saml:SubjectConfirmationData Recipient="https://expenses.acme.example/saml/acs"/>
      </saml:SubjectConfirmation>
    </saml:Subject>
    <saml:Conditions {conditions}>
      <saml:AudienceRestriction><saml:Audience>expenses</saml:Audience></saml:AudienceRestriction>
    </saml:Conditions>
  </saml:Assertion>
</samlp:Response>"""
    return base64.b64encode(xml.encode()).decode()


def fields(output: str) -> dict[str, str]:
    """Turn the printed lines into a dict keyed by the first word."""
    return {line.split()[0]: line.split(maxsplit=1)[1] for line in output.splitlines() if line.strip()}


# Bien : le cas de l'énoncé, l'empreinte affichée n'est plus celle que l'application a enregistrée
def test_renewed_certificate_shows_a_different_fingerprint(capsys: pytest.CaptureFixture[str]) -> None:
    main(saml_response(NEW_CERT), now=datetime(2026, 11, 30, 9, 5, 30, tzinfo=UTC))
    printed = fields(capsys.readouterr().out)
    assert printed["Certificat"] == hashlib.sha256(NEW_CERT).hexdigest()
    assert printed["Certificat"] != hashlib.sha256(OLD_CERT).hexdigest()
    assert printed["Issuer"] == "https://idp.acme.example"
    assert printed["Audience"] == "expenses"
    assert printed["Recipient"] == printed["Destination"] == "https://expenses.acme.example/saml/acs"


# Bien : variante A, un serveur qui retarde de près de trois minutes voit un écart négatif
def test_clock_behind_shows_a_negative_gap(capsys: pytest.CaptureFixture[str]) -> None:
    main(saml_response(OLD_CERT), now=datetime(2026, 11, 30, 9, 2, 11, tzinfo=UTC))
    assert "Secondes depuis NotBefore sur ce poste : -167" in capsys.readouterr().out


# Bien : variante B, l'identifiant envoyé s'affiche tel quel, majuscules comprises
def test_name_id_is_shown_as_sent(capsys: pytest.CaptureFixture[str]) -> None:
    main(saml_response(OLD_CERT, name_id="Ada.Lovelace@acme.example"), now=datetime(2026, 11, 30, 9, 5, tzinfo=UTC))
    assert fields(capsys.readouterr().out)["NameID"] == "Ada.Lovelace@acme.example"


# Bien : des dates absentes s'affichent comme absentes, le script ne plante pas
def test_missing_dates_are_shown_as_missing(capsys: pytest.CaptureFixture[str]) -> None:
    main(saml_response(OLD_CERT, conditions=""))
    printed = fields(capsys.readouterr().out)
    assert printed["NotBefore"] == printed["NotOnOrAfter"] == "(absent)"


# Bien : un document piégé par expansion d'entités est refusé avant d'être lu
def test_entity_expansion_is_refused() -> None:
    with pytest.raises(EntitiesForbidden):
        main(base64.b64encode(ENTITY_BOMB).decode())
