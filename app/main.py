from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import select
from app import api_router
from app.database.connection import init_db, close_db, AsyncSessionLocal


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(
    title="Async Bank API",
    description="RESTful API for managing banking operations with JWT authentication",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(api_router)


@app.get("/", tags=["Health"])
async def root():
    return {"status": "healthy"}


@app.get("/health", tags=["Health"])
async def health_check():
    db_status = "disconnected"
    try:
        async with AsyncSessionLocal() as session:
            await session.execute(select(1))
        db_status = "connected"
    except Exception:
        pass

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "version": "1.0.0",
        "database": db_status
    }
