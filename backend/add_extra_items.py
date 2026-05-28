import asyncio
import os
import urllib.request
from database_mongo import init_mongo, get_db, close_mongo
from dotenv import load_dotenv

load_dotenv()

EXTRA_PRODUCTS = [
    {
        "filename": "qovun.jpg",
        "keyword": "melon,fruit,yellow",
        "title": "Qovun (Mirzacho'l)",
        "category_name": "Mevalar",
        "final_price": 10000,
        "description": "Juda shirin va sersuv Xorazm va Mirzacho'l navli qovunlar (dona narxi)."
    },
    {
        "filename": "tarvuz.jpg",
        "keyword": "watermelon,farm",
        "title": "Tarvuz (Bahoriy)",
        "category_name": "Mevalar",
        "final_price": 15000,
        "description": "Qizil-qizil va shakar kabi shirin katta tarvuzlar (dona narxi)."
    },
    {
        "filename": "qulupnay.jpg",
        "keyword": "strawberry,fresh",
        "title": "Qulupnay (Toshkent)",
        "category_name": "Mevalar",
        "final_price": 35000,
        "description": "Dala sharoitida yetishtirilgan toza va mazali qulupnaylar."
    },
    {
        "filename": "gilos.jpg",
        "keyword": "cherry,fruit,red",
        "title": "Gilos (Qora)",
        "category_name": "Mevalar",
        "final_price": 45000,
        "description": "Eng yirik va qop-qora giloslar. Qo'qon navi."
    }
]

async def add_extra_items():
    await init_mongo()
    db = get_db()
    if db is None:
        return

    STATIC_DIR = "static/products"
    os.makedirs(STATIC_DIR, exist_ok=True)
    
    products_to_insert = []
    
    for item in EXTRA_PRODUCTS:
        filepath = os.path.join(STATIC_DIR, item["filename"])
        try:
            url = f"https://loremflickr.com/600/400/{item['keyword']}"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=10) as response, open(filepath, 'wb') as out_file:
                out_file.write(response.read())
            
            product = {
                "title": item["title"],
                "category_name": item["category_name"],
                "final_price": item["final_price"],
                "description": item["description"],
                "image_url": f"/static/products/{item['filename']}"
            }
            products_to_insert.append(product)
        except Exception:
            pass

    if products_to_insert:
        await db.products.insert_many(products_to_insert)
    
    await close_mongo()

if __name__ == "__main__":
    asyncio.run(add_extra_items())
