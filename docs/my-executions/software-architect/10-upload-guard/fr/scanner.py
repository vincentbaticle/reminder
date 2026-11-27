# Bien : les premiers octets de chaque type permis
SIGNATURES = {
    b"%PDF-": "application/pdf",
    b"\x89PNG\r\n\x1a\n": "image/png",
    b"\xff\xd8\xff": "image/jpeg",
}


# Bien : le type réel, lu dans le fichier
def detect_type(head: bytes) -> str | None:
    for signature, content_type in SIGNATURES.items():
        if head.startswith(signature):
            return content_type
    return None


# Bien : refuser si le type réel diffère du type déclaré
def is_acceptable(head: bytes, declared_type: str) -> bool:
    return detect_type(head) == declared_type
