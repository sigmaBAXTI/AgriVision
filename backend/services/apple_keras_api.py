import asyncio
import logging

from fastapi import APIRouter, File, HTTPException, UploadFile

from . import apple_disease_service


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/apple", tags=["Apple Keras Disease"])


def _validate_image_upload(file: UploadFile) -> None:
    content_type = (file.content_type or "").lower()
    if content_type and not content_type.startswith("image/"):
        raise HTTPException(status_code=415, detail="Only image files are supported")


@router.get("/health")
async def health_check() -> dict:
    info = await asyncio.to_thread(apple_disease_service.get_model_info)
    return {
        "status": "healthy",
        "model_loaded": info["model_loaded"],
        "model_path": info["model_path"],
        "confidence_threshold": info["confidence_threshold"],
    }


@router.get("/model-info")
async def model_info() -> dict:
    return await asyncio.to_thread(apple_disease_service.get_model_info)


@router.post("/predict")
async def predict(file: UploadFile = File(...)) -> dict:
    _validate_image_upload(file)

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty upload received")

    try:
        prediction = await asyncio.to_thread(apple_disease_service.predict_disease, image_bytes)
    except FileNotFoundError as exc:
        logger.exception("Apple Keras model file is missing")
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RuntimeError as exc:
        logger.exception("Apple Keras runtime is unavailable")
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Apple Keras prediction failed")
        raise HTTPException(status_code=500, detail="Prediction failed") from exc

    if prediction is None:
        raise HTTPException(status_code=500, detail="Prediction failed")

    return {
        "class": prediction["disease_name"],
        "confidence": float(prediction["confidence"]),
        "model_path": prediction.get("model_path", apple_disease_service.APPLE_MODEL_PATH),
        "is_unknown": bool(prediction.get("is_unknown", False)),
        "raw_class": prediction.get("raw_class_name"),
    }