import asyncio
import logging
import os

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apple_ai.api.router import router as apple_router
from apple_ai.core.config import API_TITLE, API_VERSION, ensure_runtime_directories
from apple_ai.core.logging import setup_logging
from apple_ai.services.apple_yolo_service import apple_leaf_service


setup_logging()
logger = logging.getLogger(__name__)

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

ensure_runtime_directories()

app = FastAPI(title=API_TITLE, version=API_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(apple_router)


@app.on_event("startup")
async def startup_event() -> None:
    logger.info("=" * 60)
    logger.info("Apple Leaf Disease API starting")
    logger.info("=" * 60)
    ensure_runtime_directories()
    try:
        await asyncio.to_thread(apple_leaf_service.load_model)
        logger.info("Apple YOLO model loaded at startup")
    except Exception as exc:
        logger.warning("Apple YOLO model could not be loaded at startup: %s", exc)


@app.on_event("shutdown")
async def shutdown_event() -> None:
    logger.info("Apple Leaf Disease API shutdown complete")


@app.get("/")
async def root() -> dict:
    return {
        "message": "Apple Leaf Disease Detection API",
        "version": API_VERSION,
        "status": "ready",
    }


@app.get("/health")
async def health() -> dict:
    return {
        "status": "healthy",
        "model_loaded": apple_leaf_service.is_ready(),
        "device": apple_leaf_service.device,
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8001")))
