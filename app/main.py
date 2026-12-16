from fastapi import FastAPI

from app.api import health, webhook
from app.db.database import init_db

init_db()

app = FastAPI(title="PR Review Agent")
app.include_router(health.router)
app.include_router(webhook.router)