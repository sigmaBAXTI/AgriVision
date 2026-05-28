import asyncio
import os
import urllib.request
from dotenv import load_dotenv

load_dotenv()

from database_mongo import init_mongo, get_db, close_mongo

NEW_PLANT_PRODUCTS = [
    {
        "filename": "kartoshka.jpg",
        "keyword": "potato,vegetable",
        "title": "Kartoshka (Mahalliy)",
        "category_name": "Sabzavotlar",
        "final_price": 5000,
        "description": "O'zbekistonda yetishtirilgan yuqori sifatli, ekologik toza kartoshka. Narxi narxtahlil.uz ma'lumotlariga asoslangan (1 kg uchun)."
    },
    {
        "filename": "pomidor.jpg",
        "keyword": "tomato,fresh",
        "title": "Pomidor (Issiqxona)",
        "category_name": "Sabzavotlar",
        "final_price": 18000,
        "description": "Qizil, sersuv va shirin pomidor. Yangi uzilgan, turli xil pishiriq va salatlar uchun ajoyib tanlov."
    },
    {
        "filename": "olma.jpg",
        "keyword": "apple,fruit,red",
        "title": "Olma (Besh yulduz)",
        "category_name": "Mevalar",
        "final_price": 12000,
        "description": "Shirali qizil olma. Darmshtadt va mahalliy navlari. Vitaminlarga boy."
    },
    {
        "filename": "piyoz.jpg",
        "keyword": "onion,vegetable",
        "title": "Piyoz (Sariq)",
        "category_name": "Sabzavotlar",
        "final_price": 3500,
        "description": "Quruq ob-havoda saqlangan sara piyozlar. Zaxira uchun juda mos."
    },
    {
        "filename": "sabzi.jpg",
        "keyword": "carrot,vegetable",
        "title": "Sabzi (Qizil)",
        "category_name": "Sabzavotlar",
        "final_price": 4000,
        "description": "Osh va salatlar uchun maxsus ajratilgan mazali va so'qli sabzi."
    },
    {
        "filename": "bodring.jpg",
        "keyword": "cucumber,vegetable",
        "title": "Bodring (Orzu navi)",
        "category_name": "Sabzavotlar",
        "final_price": 16000,
        "description": "Shirin va qarsildoq mahalliy issiqxona bodringlari."
    },
    {
        "filename": "karam.jpg",
        "keyword": "cabbage,vegetable",
        "title": "Karam",
        "category_name": "Sabzavotlar",
        "final_price": 3000,
        "description": "Zich va yirik karam boshlari, vitamin C ga boy."
    },
    {
        "filename": "uzum.jpg",
        "keyword": "grape,fruit",
        "title": "Uzum (Kishmish)",
        "category_name": "Mevalar",
        "final_price": 25000,
        "description": "Urug'siz shirin kishmish uzum. Bog'dan yangi uzilgan."
    }
]

async def add_new_items():
    print("MongoDB'ga ulanilmoqda...")
    await init_mongo()
    db = get_db()
    if db is None:
        print("MongoDB ulanmadi!")
        return

    STATIC_DIR = "static/products"
    os.makedirs(STATIC_DIR, exist_ok=True)

    print("Yangi mahsulotlar rasmlari internetdan olinmoqda (loremflickr)...")
    
    products_to_insert = []
    
    for item in NEW_PLANT_PRODUCTS:
        filepath = os.path.join(STATIC_DIR, item["filename"])
        # Fetch the image to use it locally avoiding external blocks
        try:
            url = f"https://loremflickr.com/600/400/{item['keyword']}"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=10) as response, open(filepath, 'wb') as out_file:
                out_file.write(response.read())
            
            print(f"Rasm yuklandi: {item['filename']}")
            
            # Prepare for DB insertion
            product = {
                "title": item["title"],
                "category_name": item["category_name"],
                "final_price": item["final_price"],
                "description": item["description"],
                "image_url": f"/static/products/{item['filename']}"
            }
            products_to_insert.append(product)
            
        except Exception as e:
            print(f"Xato {item['filename']} yuklashda:", e)

    if products_to_insert:
        print(f"Bazaga yozilmoqda ({len(products_to_insert)} ta)...")
        # Biz ularni bazaga qo'shamiz (eskilariga qo'shiladi)
        await db.products.insert_many(products_to_insert)
        print("Muvaffaqiyatli yakunlandi!")
    
    await close_mongo()

if __name__ == "__main__":
    asyncio.run(add_new_items())
