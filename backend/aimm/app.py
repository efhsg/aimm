"""De server van AIMM."""

import os

import psycopg
from fastapi import FastAPI

from .toegang import beveilig

app = FastAPI(title="AIMM")
beveilig(app)


@app.get("/api/gezond")
def gezond() -> dict[str, str]:
    with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3) as database:
        database.execute("SELECT 1")
    return {"status": "in orde"}
