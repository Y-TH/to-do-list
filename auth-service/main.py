from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import RedirectResponse

import config
import db
import jwt_utils
import oauth

app = FastAPI(
    title="Auth service",
    description=(
        "OAuth 2 client of Google. Keeps the users and their rights, "
        "and issues a signed JWT that the task service verifies."
    ),
    version="1.0.0",
)


@app.on_event("startup")
def startup():
    db.init_db()


@app.get("/", tags=["Health"])
def health_check():
    return {"message": "Auth service is running"}


@app.get("/login", tags=["Auth"])
def login():
    """Démarre le flow authorization code + PKCE, redirige vers Google."""
    if not config.GOOGLE_CLIENT_ID or not config.GOOGLE_CLIENT_SECRET:
        raise HTTPException(
            status_code=500,
            detail=(
                "GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET pas configurés "
                "(voir .env.example). Utilise /dev-login en attendant."
            ),
        )

    return RedirectResponse(oauth.build_authorize_url())


@app.get("/callback", tags=["Auth"])
def callback(code: str, state: str):
    code_verifier = oauth.pop_code_verifier(state)

    if code_verifier is None:
        raise HTTPException(status_code=400, detail="Unknown or expired state")

    tokens = oauth.exchange_code(code, code_verifier)
    userinfo = oauth.fetch_userinfo(tokens["access_token"])

    user = db.get_or_create_google_user(
        google_sub=userinfo["sub"],
        email=userinfo["email"],
        name=userinfo.get("name", userinfo["email"]),
    )

    token = jwt_utils.create_access_token(user["id"], user["email"], user["role"])

    return {
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": config.TOKEN_TTL_SECONDS,
    }


@app.get("/dev-login", tags=["Auth"])
def dev_login(as_: str = Query(alias="as", description="N'importe quel nom, ex: ana")):
    """
    Connexion factice pour dev, pas besoin de Google.
    Coupée via ENABLE_DEV_LOGIN=false une fois /login opérationnel.
    """
    if not config.ENABLE_DEV_LOGIN:
        raise HTTPException(status_code=404)

    user = db.get_or_create_dev_user(as_)
    token = jwt_utils.create_access_token(user["id"], user["email"], user["role"])

    return {
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": config.TOKEN_TTL_SECONDS,
    }


@app.get("/.well-known/jwks.json", tags=["Auth"])
def jwks():
    return jwt_utils.jwks()
