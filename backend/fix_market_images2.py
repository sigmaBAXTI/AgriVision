import os
import json
import urllib.request
import subprocess

crops = {
    "kartoshka.jpg": "Potato",
    "pomidor.jpg": "Tomato",
    "olma.jpg": "Apple",
    "piyoz.jpg": "Onion",
    "sabzi.jpg": "Carrot",
    "bodring.jpg": "Cucumber",
    "karam.jpg": "Cabbage",
    "uzum.jpg": "Grape",
    "qovun.jpg": "Melon",
    "tarvuz.jpg": "Watermelon",
    "qulupnay.jpg": "Strawberry",
    "gilos.jpg": "Cherry"
}

STATIC_DIR = "static/products"
os.makedirs(STATIC_DIR, exist_ok=True)

for filename, title in crops.items():
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read())
        
        if 'originalimage' in data:
            img_url = data['originalimage']['source']
            filepath = os.path.join(STATIC_DIR, filename)
            # Use curl.exe so we do not get blocked by Python's UA
            result = subprocess.run(["curl.exe", "-L", "-s", "-o", filepath, img_url])
            if result.returncode == 0:
                print(f"Fixed {filename} with REAL photo of {title}")
            else:
                print(f"Curl failed for {filename}")
        else:
            print(f"No originalimage for {title}")
    except Exception as e:
        print(f"Failed {title}: {e}")
