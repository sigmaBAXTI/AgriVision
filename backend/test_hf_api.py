import requests
import os

API_URL = "https://api-inference.huggingface.co/models/Abuzaid01/plant-disease-classifier"
# The user might have a token in their env, or I can try without it for public models (though usually throttled)
headers = {} # {"Authorization": f"Bearer {os.getenv('HF_TOKEN')}"}

def test_inference_api():
    image_path = "sample_leaf.jpg"
    if not os.path.exists(image_path):
        print("Sample image not found.")
        return

    with open(image_path, "rb") as f:
        data = f.read()
    
    response = requests.post(API_URL, headers=headers, data=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

if __name__ == "__main__":
    test_inference_api()
