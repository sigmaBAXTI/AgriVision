import os
import urllib.request
import json
import ssl

ssl._create_default_https_context = ssl._create_unverified_context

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

headers = {'User-Agent': 'AgriVisionBot/1.0 (test@example.com)'}

def fetch_images():
    title_str = "|".join(crops.values())
    # URL encode the titles correctly using urllib.parse
    import urllib.parse
    title_str_encoded = urllib.parse.quote(title_str)
    url = f"https://en.wikipedia.org/w/api.php?action=query&titles={title_str_encoded}&prop=pageimages&format=json&pithumbsize=800"
    
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read())
        
    pages = data['query']['pages']
    
    STATIC_DIR = "static/products"
    os.makedirs(STATIC_DIR, exist_ok=True)
    
    for page_id, page_data in pages.items():
        title = page_data.get('title')
        if 'thumbnail' in page_data:
            img_url = page_data['thumbnail']['source']
            # find corresponding filename
            filename = next((k for k, v in crops.items() if v == title), None)
            if filename:
                # Download image
                img_req = urllib.request.Request(img_url, headers=headers)
                try:
                    with urllib.request.urlopen(img_req) as img_resp, open(os.path.join(STATIC_DIR, filename), 'wb') as f:
                        f.write(img_resp.read())
                    print(f"Fixed {filename} with Wikipedia image of {title}.")
                except Exception as e:
                    print(f"Failed to download {img_url}: {e}")
        else:
            print(f"No thumbnail for {title}")

if __name__ == "__main__":
    fetch_images()
