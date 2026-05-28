from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class PredictionItem(BaseModel):
    class_id: int
    class_name: str
    confidence: float


class ModelInfoResponse(BaseModel):
    model_path: str
    loaded: bool
    device: str
    task: str
    input_size: int
    class_names: List[str]
    cuda_available: bool


class PredictionResponse(BaseModel):
    success: bool = True
    model_name: str
    model_path: str
    device: str
    class_id: int
    detected_disease_name: str
    confidence: float = Field(ge=0.0, le=1.0)
    top_predictions: List[PredictionItem] = Field(default_factory=list)
    uploaded_image_name: str
    uploaded_image_url: Optional[str] = None
    result_image_name: str
    result_image_url: str
    inference_time_ms: float
    message: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ErrorResponse(BaseModel):
    success: bool = False
    detail: str
