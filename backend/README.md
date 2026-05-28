# Apple Leaf Disease Detection Backend

Production-oriented FastAPI backend for YOLO-based Apple Leaf Disease Detection.

## What it provides

- FastAPI backend
- Async prediction endpoint
- Startup-time model loading
- GPU-aware inference with CUDA fallback to CPU
- Uploaded image persistence in a temporary folder
- Annotated result image generation and retrieval
- Structured JSON responses with confidence and disease name
- CORS support
- Logging to console and rotating log file

## Project structure

- `main.py` - FastAPI entrypoint
- `apple_ai/core` - configuration and logging
- `apple_ai/services` - YOLO inference service
- `apple_ai/api` - API routes
- `apple_ai/schemas` - request and response schemas
- `temp/uploads` - uploaded image cache
- `temp/results` - annotated prediction images

## Model file

Place your model here:

`models/apple_leaf_disease_model.pt`

You can override the path with:

```bash
export APPLE_MODEL_PATH=/absolute/path/to/apple_leaf_disease_model.pt
```

## Supported classes

- Healthy
- Apple Scab
- Black Rot
- Cedar Apple Rust

## Run

From the `backend` folder:

```bash
python apple_main.py
```

or with Uvicorn:

```bash
uvicorn apple_main:app --host 0.0.0.0 --port 8001 --reload
```

## API endpoints

- `GET /api/v1/apple/health`
- `GET /api/v1/apple/model-info`
- `POST /api/v1/apple/predict`
- `GET /api/v1/apple/results/{file_name}`
- `GET /api/v1/apple/uploads/{file_name}`

## Example response

```json
{
  "success": true,
  "model_name": "apple_leaf_disease_model",
  "device": "cuda:0",
  "class_id": 1,
  "detected_disease_name": "Apple Scab",
  "confidence": 0.94,
  "result_image_url": "http://localhost:8001/api/v1/apple/results/result_example.jpg"
}
```

## Production notes

- Use a reverse proxy such as Nginx in front of Uvicorn/Gunicorn.
- Set `APPLE_DEVICE=cpu` to force CPU inference.
- Adjust `APPLE_CONFIDENCE_THRESHOLD` and `APPLE_IMG_SIZE` as needed.
- Keep `temp/` and `logs/` on writable storage.
