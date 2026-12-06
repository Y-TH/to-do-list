import json
import time

import jwt
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from jwt.algorithms import RSAAlgorithm

import config
import keys


def create_access_token(user_id: int, email: str, role: str) -> str:
    now = int(time.time())

    payload = {
        "iss": config.ISSUER,
        "sub": str(user_id),
        "aud": config.AUDIENCE,
        "iat": now,
        "exp": now + config.TOKEN_TTL_SECONDS,
        "email": email,
        "role": role,
    }

    return jwt.encode(
        payload,
        keys.load_private_key_pem(),
        algorithm="RS256",
        headers={"kid": keys.KID},
    )


def jwks() -> dict:
    public_key = load_pem_public_key(keys.load_public_key_pem().encode())
    jwk = json.loads(RSAAlgorithm.to_jwk(public_key))

    jwk.update({"kid": keys.KID, "use": "sig", "alg": "RS256"})

    return {"keys": [jwk]}
