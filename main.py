from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import Response

import db
from api import router

app = FastAPI(
    title="Todo API",
    description=(
        "REST API for managing todos. Every route requires a JWT "
        "issued by the auth service; a todo belongs to the user "
        "named in that token."
    ),
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enregistrement des routes
app.include_router(router)


@app.on_event("startup")
def startup():
    db.init_db()


@app.get("/", tags=["Health"])
def health_check():
    return {
        "message": "Todo API is running"
    }


@app.get("/openapi.yaml", include_in_schema=False)
def openapi_yaml():
    yaml_path = Path(__file__).parent / "openapi.yaml"

    return Response(
        content=yaml_path.read_text(encoding="utf-8"),
        media_type="application/yaml"
    )
