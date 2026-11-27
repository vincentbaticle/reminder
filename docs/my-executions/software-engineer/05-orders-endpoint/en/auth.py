from fastapi import HTTPException, Request

TOKENS = {"token-ada": 42, "token-grace": 7}


# Example: the authentication that already exists, reduced here to a table of made-up tokens
def current_customer_id(request: Request) -> int:
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    if scheme != "Bearer" or token not in TOKENS:
        raise HTTPException(status_code=401, detail="Missing or invalid token.")
    return TOKENS[token]
