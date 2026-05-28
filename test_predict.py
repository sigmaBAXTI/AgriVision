import requests

url = "http://127.0.0.1:8000/predict"
file_path = "C:/Users/user/.gemini/antigravity/brain/a9cc9b62-c563-4ce8-8d9c-a79fb18cec3c/test_leaf_jpg_1766243067996.png"

with open(file_path, "rb") as f:
    files = {"file": (file_path, f, "image/png")}
    response = requests.post(url, files=files)

print(f"Status Code: {response.status_code}")
print(f"Response: {response.json()}")
