import requests
import base64
import json
import os

API_KEY = "GXdViwShHBdjVkwrrCN2"
WORKSPACE = "sigma-mkj0l"
WORKFLOW_ID = "detect-and-classify"
IMAGE_PATH = "sample_leaf.jpg"

def encode_image(image_path):
    if not os.path.exists(image_path):
        print(f"Error: {image_path} not found.")
        return None
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

base64_image = encode_image(IMAGE_PATH)
if not base64_image:
    exit(1)

# Constructing input for the workflow
# Roboflow Workflows typically accept inputs mapped by name.
# We'll assume the input node is named 'image' as per standard templates.

url = f"https://detect.roboflow.com/infer/workflows/{WORKSPACE}/{WORKFLOW_ID}"

payload = {
    "api_key": API_KEY,
    "inputs": {
        "image": {
            "type": "base64",
            "value": base64_image
        }
    }
}

print(f"Sending request to {url}...")
try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    print("Response Body:")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)
except Exception as e:
    print(f"Exception: {e}")
