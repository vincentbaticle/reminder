# Good: the first bytes of each allowed type
SIGNATURES = {
    b"%PDF-": "application/pdf",
    b"\x89PNG\r\n\x1a\n": "image/png",
    b"\xff\xd8\xff": "image/jpeg",
}


# Good: the real type, read from the file
def detect_type(head: bytes) -> str | None:
    for signature, content_type in SIGNATURES.items():
        if head.startswith(signature):
            return content_type
    return None


# Good: refuse if the real type differs from the declared one
def is_acceptable(head: bytes, declared_type: str) -> bool:
    return detect_type(head) == declared_type
