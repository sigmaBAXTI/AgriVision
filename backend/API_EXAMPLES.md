# Apple Leaf Disease API Examples

Base URL: `http://localhost:8001`

## 1. Health Check

```bash
curl http://localhost:8001/api/v1/apple/health
```

## 2. Model Info

```bash
curl http://localhost:8001/api/v1/apple/model-info
```

## 3. Prediction with Image Upload

```bash
curl -X POST "http://localhost:8001/api/v1/apple/predict" \
  -F "file=@/path/to/apple_leaf.jpg"
```

## 4. Python Requests Example

```python
import requests

url = "http://localhost:8001/api/v1/apple/predict"
with open("apple_leaf.jpg", "rb") as image_file:
    response = requests.post(url, files={"file": image_file})

print(response.status_code)
print(response.json())
```

## 5. Open Result Image

Prediction response contains `result_image_url`. Open it directly in a browser or fetch it with curl:

```bash
curl -o result.jpg http://localhost:8001/api/v1/apple/results/<result_image_name>
```
