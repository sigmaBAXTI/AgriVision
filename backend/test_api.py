import requests
import os

def test_predict():
    url = "http://localhost:8001/predict"
    
    # Check if a sample image exists, if not use a dummy or skip
    # For now, let's assume the user might have an image or we can just try to send a non-existent one to see if the server responds
    image_path = "sample_leaf.jpg" # You should place a sample leaf image here
    
    if not os.path.exists(image_path):
        print(f"Error: {image_path} not found. Please place a sample image in the backend directory.")
        return

    with open(image_path, "rb") as f:
        files = {"file": (image_path, f, "image/jpeg")}
        try:
            print(f"Sending request to {url}...")
            response = requests.post(url, files=files)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
        except Exception as e:
            print(f"Request failed: {e}")

if __name__ == "__main__":
    test_predict()
