"""Print the SAML response fields that usually explain a refused login."""

import base64
import hashlib
import sys
from datetime import UTC, datetime

from defusedxml.ElementTree import fromstring

NS = {
    "saml": "urn:oasis:names:tc:SAML:2.0:assertion",
    "samlp": "urn:oasis:names:tc:SAML:2.0:protocol",
    "ds": "http://www.w3.org/2000/09/xmldsig#",
}


# Bien : un champ absent s'affiche comme absent, au lieu de lever une erreur
def text(root, path: str) -> str:
    """Return the text of the first element matching path, or a marker."""
    node = root.find(path, NS)
    return node.text.strip() if node is not None and node.text else "(absent)"


# Bien : l'empreinte du certificat se compare à celle que l'application a enregistrée
def cert_fingerprint(root) -> str:
    """Return the SHA-256 fingerprint of the signing certificate in the response."""
    node = root.find(".//ds:X509Certificate", NS)
    if node is None or not node.text:
        return "(absent)"
    der = base64.b64decode("".join(node.text.split()))
    return hashlib.sha256(der).hexdigest()


# Exemple : décoder, puis afficher les champs à comparer et l'écart d'horloge
def main(saml_response: str, now: datetime | None = None) -> None:
    """Decode a base64 SAMLResponse and print the fields to compare; now defaults to the clock."""
    root = fromstring(base64.b64decode(saml_response))
    conditions = root.find(".//saml:Conditions", NS)
    confirmation = root.find(".//saml:SubjectConfirmationData", NS)
    print("Issuer      ", text(root, ".//saml:Issuer"))
    print("Destination ", root.get("Destination", "(absent)"))
    print("Audience    ", text(root, ".//saml:Audience"))
    print("Recipient   ", confirmation.get("Recipient") if confirmation is not None else "(absent)")
    print("NameID      ", text(root, ".//saml:NameID"))
    dates = conditions.attrib if conditions is not None else {}
    print("NotBefore   ", dates.get("NotBefore", "(absent)"))
    print("NotOnOrAfter", dates.get("NotOnOrAfter", "(absent)"))
    if "NotBefore" in dates:
        not_before = datetime.fromisoformat(dates["NotBefore"])
        skew = ((now or datetime.now(UTC)) - not_before).total_seconds()
        print(f"Secondes depuis NotBefore sur ce poste : {skew:.0f}")
    print("Certificat  ", cert_fingerprint(root))


if __name__ == "__main__":
    main(sys.argv[1])
