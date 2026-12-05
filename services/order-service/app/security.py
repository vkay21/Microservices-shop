import os

import jwt

# The same JWT_SECRET as the User Service, so tokens it issues can be checked here.
# Comes from an environment variable (a Kubernetes Secret later). Never hard-code real secrets.
JWT_SECRET = os.getenv("JWT_SECRET")

if not JWT_SECRET or len(JWT_SECRET) < 32:
    raise RuntimeError(
        "JWT_SECRET must be configured and at least 32 characters long."
    )
JWT_ALGORITHM = "HS256"


def decode_token(token: str) -> int:
    """Return the user id inside a token issued by the User Service."""
    payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    return int(payload["sub"])
