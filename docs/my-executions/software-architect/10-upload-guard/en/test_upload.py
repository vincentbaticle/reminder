import pytest
from upload import ALLOWED_TYPES, MAX_UPLOAD_BYTES, UPLOAD_URL_TTL_SECONDS, create_upload


# Example: a fake S3 client that keeps the arguments of generate_presigned_post
class FakeS3:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def generate_presigned_post(self, **kwargs) -> dict:
        self.calls.append(kwargs)
        return {"url": "https://storage.example.com/my-api-uploads-quarantine", "fields": {"key": kwargs["Key"]}}


# Good: the size range and the type are part of the signed policy
def test_size_range_and_type_are_signed_conditions():
    s3 = FakeS3()
    create_upload(s3, "org-ada", "application/pdf")
    call = s3.calls[0]
    assert ["content-length-range", 1, MAX_UPLOAD_BYTES] in call["Conditions"]
    assert {"Content-Type": "application/pdf"} in call["Conditions"]
    assert call["ExpiresIn"] == UPLOAD_URL_TTL_SECONDS == 300
    assert MAX_UPLOAD_BYTES == 20 * 1024 * 1024


# Good: the key starts with the organization and never reuses a name chosen by the client
def test_key_is_scoped_to_the_organization_and_unique():
    s3 = FakeS3()
    first = create_upload(s3, "org-ada", "image/png")["fields"]["key"]
    second = create_upload(s3, "org-ada", "image/png")["fields"]["key"]
    assert first.startswith("org-ada/")
    assert first != second


# Good: a type outside the list is refused before signing anything
def test_unknown_type_is_refused_before_signing():
    s3 = FakeS3()
    with pytest.raises(ValueError):
        create_upload(s3, "org-ada", "image/svg+xml")
    assert s3.calls == []
    assert "image/svg+xml" not in ALLOWED_TYPES
