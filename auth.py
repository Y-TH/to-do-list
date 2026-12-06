"""
Vérifie le JWT émis par l'auth-service et renvoie l'utilisateur courant.
Toutes les routes passent par get_current_user : pas de jeton valide,
pas d'accès.
"""

import time

import httpx
import jwt
from fastapi import Depends, HTTPException, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.algorithms import RSAAlgorithm
from pydantic import BaseModel

import config

bearer_scheme = HTTPBearer(auto_error=False)

# kid -> clé publique, en cache pour ne pas requêter l'auth-service à chaque appel
_jwks_cache: dict = {"keys": {}, "fetched_at": 0.0}
_JWKS_CACHE_SECONDS = 300


class CurrentUser(BaseModel):
    id: str
    email: str | None = None
    role: str = "user"

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"


def _fetch_jwks() -> dict:
    response = httpx.get(config.AUTH_JWKS_URL, timeout=5)
    response.raise_for_status()

    keys_by_kid = {}
    for jwk in response.json()["keys"]:
        keys_by_kid[jwk["kid"]] = RSAAlgorithm.from_jwk(jwk)

    return keys_by_kid


def _get_signing_key(kid: str):
    now = time.time()
    stale = now - _jwks_cache["fetched_at"] > _JWKS_CACHE_SECONDS

    if not _jwks_cache["keys"] or stale:
        _jwks_cache["keys"] = _fetch_jwks()
        _jwks_cache["fetched_at"] = now

    key = _jwks_cache["keys"].get(kid)

    if key is None:
        # kid inconnu : la clé a peut-être tourné, on retente une fois
        # (pas à chaque requête, sinon un kid bidon = DoS sur l'auth-service)
        _jwks_cache["keys"] = _fetch_jwks()
        _jwks_cache["fetched_at"] = now
        key = _jwks_cache["keys"].get(kid)

    return key


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def _verify(token: str) -> CurrentUser:
    try:
        header = jwt.get_unverified_header(token)
        signing_key = _get_signing_key(header.get("kid"))

        if signing_key is None:
            raise _unauthorized("Unknown signing key")

        payload = jwt.decode(
            token,
            key=signing_key,
            algorithms=["RS256"],
            audience=config.AUTH_AUDIENCE,
            issuer=config.AUTH_ISSUER,
        )
    except jwt.ExpiredSignatureError:
        raise _unauthorized("Token expired")
    except jwt.InvalidTokenError:
        raise _unauthorized("Invalid token")
    except httpx.HTTPError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Cannot reach the auth service to verify the token",
        )

    return CurrentUser(
        id=str(payload["sub"]),
        email=payload.get("email"),
        role=payload.get("role", "user"),
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> CurrentUser:
    if credentials is None:
        raise _unauthorized("Missing bearer token")

    return _verify(credentials.credentials)


def get_current_user_from_query(
    access_token: str | None = Query(default=None),
) -> CurrentUser:
    # EventSource (le client SSE du navigateur) ne peut pas poser de
    # header Authorization, donc le jeton passe par la query string pour
    # cette route-là. Ça finit dans les logs/l'historique : jetons courts.
    if access_token is None:
        raise _unauthorized("Missing access_token")

    return _verify(access_token)
