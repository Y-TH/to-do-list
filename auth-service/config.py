import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

ISSUER = os.environ.get("AUTH_ISSUER", "http://localhost:8001")
AUDIENCE = os.environ.get("AUTH_AUDIENCE", "todo-api")
TOKEN_TTL_SECONDS = int(os.environ.get("AUTH_TOKEN_TTL_SECONDS", "900"))

# à couper (ENABLE_DEV_LOGIN=false) une fois la vraie connexion Google en place
ENABLE_DEV_LOGIN = os.environ.get("ENABLE_DEV_LOGIN", "true").lower() == "true"

GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "")
GOOGLE_REDIRECT_URI = os.environ.get(
    "GOOGLE_REDIRECT_URI", "http://localhost:8001/callback"
)

GOOGLE_AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"
