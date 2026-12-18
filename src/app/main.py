from fastapi import FastAPI
from contextlib import asynccontextmanager
from .api import tasks
from .database import engine, Base

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Note: Table creation is handled by Alembic migrations.
    # Base.metadata.create_all(bind=engine) is removed to enforce migration usage.
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(tasks.router)

@app.get("/health")
def health_check():
    """
    Health check endpoint.
    """
    return {"status": "ok"}