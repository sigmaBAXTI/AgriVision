import asyncio
import os
import urllib.request
from database_mongo import init_mongo, get_db, close_mongo
from dotenv import load_dotenv

load_dotenv()

IMAGES_TO_DOWNLOAD = [
    {
        "filename": "wheat.jpg",
        "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1b/Wheat_harvesting.jpg/640px-Wheat_harvesting.jpg",
        "title": "Bug'doy (Wheat) 2025 Hosili"
    },
    {
        "filename": "cotton.jpg",
        "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/69/Cotton_boll.jpg/640px-Cotton_boll.jpg",
        "title": "Paxta chigiti (Cotton seed)"
    },
    {
        "filename": "urea.jpg",
        "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ed/Urea_Fertilizer.jpg/640px-Urea_Fertilizer.jpg",
        "title": "Karbamid (Urea) O'g'it"
    },
    {
        "filename": "ammafos.jpg",
        "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/10/Superphosphate.jpg/640px-Superphosphate.jpg", 
        "title": "Ammafos (Fosforli O'g'it)"
    },
    {
        "filename": "topaz.jpg",
        "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e1/Farmer_spraying_pesticide.jpg/640px-Farmer_spraying_pesticide.jpg",
        "title": "Topaz 100 EC Fungitsidi"
    },
    {
        "filename": "corn.jpg",
        "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Corn_kernels_in_bowl.jpg/640px-Corn_kernels_in_bowl.jpg",
        "title": "Makkajo'xori urug'i (Pioner)"
    }
]

async def update_database():
    print("MongoDB'ga ulanilmoqda...")
    await init_mongo()
    db = get_db()
    if db is None:
        print("MongoDB ulanmadi!")
        return

    STATIC_DIR = "static/products"
    os.makedirs(STATIC_DIR, exist_ok=True)

    print("Rasmlar yuklab olinmoqda...")
    for img in IMAGES_TO_DOWNLOAD:
        filepath = os.path.join(STATIC_DIR, img["filename"])
        try:
            req = urllib.request.Request(img["url"], headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=10) as response, open(filepath, 'wb') as out_file:
                data = response.read()
                out_file.write(data)
            print(f"Yuklandi: {img['filename']}")
            
            # Baza yangilash
            local_url = f"/static/products/{img['filename']}"
            await db.products.update_one(
                {"title": img["title"]},
                {"$set": {"image_url": local_url}}
            )
            print(f"MongoDB yangilandi: {img['title']} -> {local_url}")
        except Exception as e:
            print(f"Xato {img['filename']} yuklashda:", e)

    print("Hammasi muvaffaqiyatli yakunlandi!")
    await close_mongo()

if __name__ == "__main__":
    asyncio.run(update_database())
