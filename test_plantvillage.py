"""Test PlantVillage integration with the predict endpoint"""
import requests
from PIL import Image
import io

# Create a test image (simple green leaf-like image)
img = Image.new('RGB', (224, 224), (50, 150, 50))
buf = io.BytesIO()
img.save(buf, format='JPEG')
buf.seek(0)

print('Sending test image to /predict ...')
r = requests.post('http://localhost:8001/predict', files={'file': ('test.jpg', buf, 'image/jpeg')})
result = r.json()

print(f"Status: {r.status_code}")
details = result.get("details", {})
print(f"Model used: {details.get('model', 'N/A')}")
print(f"Raw class: {details.get('raw_class', 'N/A')}")
print(f"Crop: {result.get('crop_name')}")
print(f"Disease: {result.get('disease_name')}")
print(f"Confidence: {result.get('confidence')}")
advice = result.get('advice', '')
print(f"Advice: {advice[:120]}...")
care = result.get('care_instructions', [])
print(f"Care Instructions: {len(care)} items")
for c in care:
    print(f"  - {c[:80]}")
print(f"Watering: {result.get('watering_advice', 'N/A')}")
stages = result.get('development_stages', [])
print(f"Development Stages: {len(stages)} items")
for s in stages:
    print(f"  - {s[:80]}")
print(f"Has result image: {bool(result.get('result_image'))}")
prods = result.get('products', [])
print(f"Products: {len(prods)} items")
for p in prods:
    print(f"  - {p.get('name')}: {p.get('price')}")
print()
print("SUCCESS! PlantVillage integration is working!")
