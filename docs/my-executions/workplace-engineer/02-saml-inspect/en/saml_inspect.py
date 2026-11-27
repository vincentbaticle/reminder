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


# Good: a missing field shows as missing, instead of raising an error
def text(root, path: str) -> str:
    """Return the text of the first element matching path, or a marker."""
    node = root.find(path, NS)
    return node.text.strip() if node is not None and node.text else "(missing)"


# Good: the certificate fingerprint is compared with the one the application stored
def cert_fingerprint(root) -> str:
    """Return the SHA-256 fingerprint of the signing certificate in the response."""
    node = root.find(".//ds:X509Certificate", NS)
    if node is None or not node.text:
        return "(missing)"
    der = base64.b64decode("".join(node.text.split()))
    return hashlib.sha256(der).hexdigest()


# Example: decode, then print the fields to compare and the clock gap
def main(saml_response: str, now: datetime | None = None) -> None:
    """Decode a base64 SAMLResponse and print the fields to compare; now defaults to the clock."""
    root = fromstring(base64.b64decode(saml_response))
    conditions = root.find(".//saml:Conditions", NS)
    confirmation = root.find(".//saml:SubjectConfirmationData", NS)
    print("Issuer      ", text(root, ".//saml:Issuer"))
    print("Destination ", root.get("Destination", "(missing)"))
    print("Audience    ", text(root, ".//saml:Audience"))
    print("Recipient   ", confirmation.get("Recipient") if confirmation is not None else "(missing)")
    print("NameID      ", text(root, ".//saml:NameID"))
    dates = conditions.attrib if conditions is not None else {}
    print("NotBefore   ", dates.get("NotBefore", "(missing)"))
    print("NotOnOrAfter", dates.get("NotOnOrAfter", "(missing)"))
    if "NotBefore" in dates:
        not_before = datetime.fromisoformat(dates["NotBefore"])
        skew = ((now or datetime.now(UTC)) - not_before).total_seconds()
        print(f"Seconds since NotBefore on this machine: {skew:.0f}")
    print("Certificate ", cert_fingerprint(root))


if __name__ == "__main__":
    main(sys.argv[1])
