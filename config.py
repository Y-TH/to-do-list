import os

# JWKS + iss/aud de l'auth-service, overridable par env var
AUTH_JWKS_URL = os.environ.get(
    "AUTH_JWKS_URL", "http://localhost:8001/.well-known/jwks.json"
)
AUTH_ISSUER = os.environ.get("AUTH_ISSUER", "http://localhost:8001")
AUTH_AUDIENCE = os.environ.get("AUTH_AUDIENCE", "todo-api")
