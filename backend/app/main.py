from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs once when the application starts
    and once when it shuts down.
    """
    print("=" * 60)
    print("🚀 StackZen API Starting...")
    print(f"Database : {settings.database_url}")
    print(f"Redis    : {settings.redis_url}")
    print("=" * 60)

    yield

    print("🛑 StackZen API Stopped")


app = FastAPI(
    title="StackZen API",
    description="AI-Powered Engineering Knowledge Platform",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to StackZen API 🚀",
        "version": "0.1.0",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "StackZen API",
    }