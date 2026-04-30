import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os
import logging

from app.db.mongo import connect_db, disconnect_db
from app.routes import generate, inspiration, regenerate, edit, history
from app.core.config import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up — connecting to MongoDB...")
    await connect_db()
    os.makedirs(settings.TEMP_IMAGE_DIR, exist_ok=True)
    yield
    logger.info("Shutting down — disconnecting from MongoDB...")
    await disconnect_db()


app = FastAPI(
    title="AI Thumbnail Generator API",
    description="Generate YouTube thumbnails using Gemini AI",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure temp_images directory exists before mounting static files
os.makedirs(settings.TEMP_IMAGE_DIR, exist_ok=True)

# Serve generated thumbnails as static files
app.mount("/thumbnails", StaticFiles(directory=settings.TEMP_IMAGE_DIR), name="thumbnails")

# Register routers
app.include_router(generate.router, prefix="/api/v1", tags=["Generate"])
app.include_router(inspiration.router, prefix="/api/v1", tags=["Inspiration"])
app.include_router(regenerate.router, prefix="/api/v1", tags=["Regenerate"])
app.include_router(edit.router, prefix="/api/v1", tags=["Edit"])
app.include_router(history.router, prefix="/api/v1", tags=["History"])


@app.get("/", tags=["Health"])
async def root():
    return {
        "status": "ok",
        "message": "AI Thumbnail Generator API is running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
