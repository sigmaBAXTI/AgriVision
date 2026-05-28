import asyncio
import os
from dotenv import load_dotenv
load_dotenv()
from datetime import datetime
from database_mongo import init_mongo, get_db, close_mongo

NEW_PRODUCTS = [
    {
        "title": "Bug'doy (Wheat) 2025 Hosili",
        "category_name": "Don mahsulotlari",
        "final_price": 3400,
        "description": "2025-yil hosili uchun belgilangan kafolatli davlat xarid narxi darajasidagi mahalliy yuqori sifatli bug'doy.",
        "image_url": "/static/products/wheat.png"
    },
    {
        "title": "Paxta chigiti (Cotton seed)",
        "category_name": "Xomashyo",
        "final_price": 5000,
        "description": "Oliy navli paxta chigiti. 2025-2026 yillari uchun bozor narxi darajasida yetkazib berish.",
        "image_url": "/static/products/cotton.png"
    },
    {
        "title": "Karbamid (Urea) O'g'it",
        "category_name": "O'g'itlar",
        "final_price": 8900,
        "description": "Yuqori ta'sirga ega azotli o'g'it. 1 kilo uchun joriy bozor (narxtahlil.uz / xalqaro standart) narxida.",
        "image_url": "/static/products/urea.png"
    },
    {
        "title": "Ammafos (Fosforli O'g'it)",
        "category_name": "O'g'itlar",
        "final_price": 10500,
        "description": "O'simlik ildiz tizimini tez rivojlantiruvchi samarali fosforli o'g'it.",
        "image_url": "/static/products/ammafos.png"
    },
    {
        "title": "Topaz 100 EC Fungitsidi",
        "category_name": "Fungitsidlar",
        "final_price": 55000,
        "description": "Zamburug'li kasalliklarni, ayniqsa un-shudringni davolash uchun tizimli dori.",
        "image_url": "/static/products/topaz.png"
    },
    {
        "title": "Makkajo'xori urug'i (Pioner)",
        "category_name": "Urug'lar",
        "final_price": 120000,
        "description": "Hosildorligi yuqori, kasalliklarga chidamli Makkajo'xori urug'i (1 qop narxi).",
        "image_url": "/static/products/corn.png"
    }
]

async def seed():
    print("MongoDB'ga ulanilmoqda...")
    await init_mongo()
    db = get_db()
    if db is None:
        print("MongoDB ulanmadi!")
        return

    print("Eski mahsulotlar o'chirilmoqda...")
    await db.products.delete_many({})
    
    print("Yangi 2025-2026 narxlariga asoslangan mahsulotlar kiritilmoqda...")
    
    # Insert new products
    await db.products.insert_many(NEW_PRODUCTS)
    
    # If the user has scan_history containing 'products', that depends on recommend endpoint.
    
    print("Muvaffaqiyatli yakunlandi! Yozilgan mahsulotlar soni:", len(NEW_PRODUCTS))
    await close_mongo()

if __name__ == "__main__":
    asyncio.run(seed())
