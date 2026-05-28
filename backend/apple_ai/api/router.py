import asyncio
import logging

from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse

from ..core.config import API_PREFIX, MODEL_PATH, RESULT_DIR, UPLOAD_DIR, ensure_runtime_directories
from ..schemas.prediction import ModelInfoResponse, PredictionItem, PredictionResponse
from ..services.apple_yolo_service import apple_leaf_service


logger = logging.getLogger(__name__)
router = APIRouter(prefix=API_PREFIX, tags=["Apple Leaf Disease"])


def _validate_image_upload(file: UploadFile) -> None:
    content_type = (file.content_type or "").lower()
    if content_type and not content_type.startswith("image/"):
        raise HTTPException(status_code=415, detail="Only image files are supported")


@router.on_event("startup")
async def _prepare_directories() -> None:
    ensure_runtime_directories()


@router.get("/health")
async def health_check() -> dict:
    info = apple_leaf_service.model_info() if apple_leaf_service.is_ready() else {
        "model_path": str(MODEL_PATH),
        "loaded": False,
        "device": apple_leaf_service.device,
        "task": "unknown",
        "input_size": 640,
        "class_names": apple_leaf_service.class_names,
        "cuda_available": False,
    }
    return {
        "status": "healthy",
        "service": "apple-leaf-disease",
        "model_loaded": info["loaded"],
        "device": info["device"],
        "model_path": info["model_path"],
    }


@router.get("/model-info", response_model=ModelInfoResponse)
async def get_model_info() -> ModelInfoResponse:
    info = await asyncio.to_thread(apple_leaf_service.model_info)
    return ModelInfoResponse(**info)


@router.post("/predict", response_model=PredictionResponse)
async def predict_disease(request: Request, file: UploadFile = File(...)) -> PredictionResponse:
    _validate_image_upload(file)
    ensure_runtime_directories()

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty upload received")

    try:
        outcome = await asyncio.to_thread(
            apple_leaf_service.predict,
            image_bytes,
            file.filename or "image.jpg",
        )
    except FileNotFoundError as exc:
        logger.exception("Model file missing")
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RuntimeError as exc:
        logger.exception("Model runtime is unavailable")
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Inference failed")
        raise HTTPException(status_code=500, detail="Prediction failed") from exc

    uploaded_url = None
    if outcome.uploaded_image_name:
        uploaded_url = f"/api/v1/apple/uploads/{outcome.uploaded_image_name}"

    result_image_url = str(request.url_for("get_prediction_result_image", file_name=outcome.result_image_name))

    return PredictionResponse(
        model_name=outcome.model_name,
        model_path=outcome.model_path,
        device=outcome.device,
        class_id=outcome.class_id,
        detected_disease_name=outcome.disease_name,
        confidence=outcome.confidence,
        top_predictions=[PredictionItem(**item) for item in outcome.top_predictions],
        uploaded_image_name=outcome.uploaded_image_name,
        uploaded_image_url=uploaded_url,
        result_image_name=outcome.result_image_name,
        result_image_url=result_image_url,
        inference_time_ms=outcome.inference_time_ms,
        message="Prediction completed successfully",
        metadata=outcome.metadata,
    )


@router.get("/results/{file_name}", name="get_prediction_result_image")
async def get_prediction_result_image(file_name: str) -> FileResponse:
    file_path = RESULT_DIR / file_name
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Result image not found")
    return FileResponse(file_path, media_type="image/jpeg", filename=file_name)


@router.get("/uploads/{file_name}")
async def get_uploaded_image(file_name: str) -> FileResponse:
    file_path = UPLOAD_DIR / file_name
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Uploaded image not found")
    return FileResponse(file_path, media_type="image/jpeg", filename=file_name)


@router.get("/classes")
async def get_supported_classes() -> dict:
    return {
        "classes": apple_leaf_service.class_names,
        "model_path": str(MODEL_PATH),
    }
