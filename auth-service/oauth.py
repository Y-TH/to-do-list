"""Flow authorization code + PKCE, client Google, écrit à la main (pas de lib type authlib)."""

import base64
import hashlib
import secrets
import time
from urllib.parse import urlencode

import httpx

import config

# state -> (code_verifier, created_at), en mémoire (ok tant qu'il n'y a qu'une instance)
_pending_states: dict[str, tuple[str, float]] = {}
_STATE_TTL_SECONDS = 600


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _cleanup_expired_states() -> None:
    now = time.time()
    expired = [
        state
        for state, (_, created_at) in _pending_states.items()
        if now - created_at > _STATE_TTL_SECONDS
    ]
    for state in expired:
        _pending_states.pop(state, None)


def build_authorize_url() -> str:
    _cleanup_expired_states()

    code_verifier = _b64url(secrets.token_bytes(32))
    code_challenge = _b64url(hashlib.sha256(code_verifier.encode()).digest())
    state = _b64url(secrets.token_bytes(16))

    _pending_states[state] = (code_verifier, time.time())

    params = {
        "response_type": "code",
        "client_id": config.GOOGLE_CLIENT_ID,
        "redirect_uri": config.GOOGLE_REDIRECT_URI,
        "scope": "openid email profile",
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
    }

    return f"{config.GOOGLE_AUTHORIZE_URL}?{urlencode(params)}"


def pop_code_verifier(state: str) -> str | None:
    _cleanup_expired_states()
    entry = _pending_states.pop(state, None)
    return entry[0] if entry else None


def exchange_code(code: str, code_verifier: str) -> dict:
    response = httpx.post(
        config.GOOGLE_TOKEN_URL,
        data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": config.GOOGLE_REDIRECT_URI,
            "client_id": config.GOOGLE_CLIENT_ID,
            "client_secret": config.GOOGLE_CLIENT_SECRET,
            "code_verifier": code_verifier,
        },
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def fetch_userinfo(access_token: str) -> dict:
    response = httpx.get(
        config.GOOGLE_USERINFO_URL,
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()
