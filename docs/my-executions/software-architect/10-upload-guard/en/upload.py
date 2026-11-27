import uuid

# Good: 20 MB at most, three allowed types, URL valid 5 minutes
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
ALLOWED_TYPES = {"application/pdf", "image/png", "image/jpeg"}
UPLOAD_URL_TTL_SECONDS = 300


# Good: the maximum size enforced by the storage, not only by the API
def create_upload(s3, org_id: str, content_type: str) -> dict:
    if content_type not in ALLOWED_TYPES:
        raise ValueError(f"type refused: {content_type}")
    key = f"{org_id}/{uuid.uuid4()}"
    return s3.generate_presigned_post(
        Bucket="my-api-uploads-quarantine",
        Key=key,
        Fields={"Content-Type": content_type},
        Conditions=[
            {"Content-Type": content_type},
            ["content-length-range", 1, MAX_UPLOAD_BYTES],
        ],
        ExpiresIn=UPLOAD_URL_TTL_SECONDS,
    )
