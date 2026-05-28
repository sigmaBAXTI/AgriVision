"""
Seed AgriVision data into MongoDB from agrivision_mock_data.json.
Run: python seed_mongo.py
"""
import os
import json
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load .env from backend directory
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

from database_mongo import get_sync_client

def seed_mongodb():
    """Populate MongoDB with AgriVision marketplace data."""
    db = get_sync_client()
    
    # Path to dataset
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    JSON_PATH = os.path.join(BASE_DIR, "dataset", "agrivision_mock_data", "agrivision_mock_data.json")
    
    if not os.path.exists(JSON_PATH):
        print(f"❌ Dataset not found at {JSON_PATH}")
        return False
    
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    print("🌱 Seeding MongoDB with AgriVision data...")
    
    # Clear existing collections
    for col_name in ["categories", "sellers", "products", "price_history", "scan_history", "users"]:
        db[col_name].delete_many({})
    print("  ↳ Cleared existing data")
    
    # --- Icon mapping ---
    icon_map = {
        "seeds": "seed",
        "fertilizers": "fertilizer",
        "agrochem": "flask",
        "machinery": "tractor",
        "irrigation": "droplet",
        "tools": "tools"
    }
    
    # 1. Categories
    print("  ↳ Seeding categories...")
    categories = []
    for idx, c in enumerate(data.get("categories", []), 1):
        cat_doc = {
            "_id": c["id"],  # Use JSON id as _id (e.g., "seeds", "fertilizers")
            "name": c["name_uz"],
            "icon": icon_map.get(c["id"], "leaf"),
            "sort_order": idx
        }
        categories.append(cat_doc)
    
    if categories:
        db.categories.insert_many(categories)
        print(f"    ✓ {len(categories)} categories")
    
    # 2. Regions
    print("  ↳ Seeding regions...")
    regions = []
    for r in data.get("regions", []):
        regions.append({
            "_id": r["code"],
            "name": r["name"]
        })
    if regions:
        db.regions.insert_many(regions)
        print(f"    ✓ {len(regions)} regions")
    
    # 3. Sellers
    print("  ↳ Seeding sellers...")
    sellers = []
    for s in data.get("sellers", []):
        sellers.append({
            "_id": s["seller_id"],
            "name": s["name"],
            "region_code": s["region_code"],
            "phone": s["phone"],
            "rating": s.get("rating", 4.0),
            "verified": s.get("verified", False),
            "created_at": datetime.fromisoformat(s["created_at"]) if isinstance(s.get("created_at"), str) else datetime.utcnow()
        })
    if sellers:
        db.sellers.insert_many(sellers)
        print(f"    ✓ {len(sellers)} sellers")
    
    # 4. Products
    print("  ↳ Seeding products...")
    products = []
    for p in data.get("products", []):
        # Parse specs_json if it's a string
        specs = p.get("specs_json", {})
        if isinstance(specs, str):
            try:
                specs = json.loads(specs)
            except:
                specs = {}
        
        prod_doc = {
            "_id": p["product_id"],
            "title": p["title"],
            "description": p.get("description_uz", p["title"]),
            "brand": p.get("brand", ""),
            "category_id": p["category_id"],
            "category_name": p.get("category_name_uz", ""),
            "seller_id": p["seller_id"],
            "seller_name": p.get("seller_name", ""),
            "region_code": p.get("region_code", ""),
            "region_name": p.get("region_name", ""),
            "unit": p.get("unit", "dona"),
            "price": float(p.get("price_uzs", 0)),
            "discount_pct": int(p.get("discount_pct", 0)),
            "final_price": float(p.get("final_price_uzs", 0)),
            "stock_qty": int(p.get("stock_qty", 0)),
            "rating_avg": float(p.get("rating_avg", 0)),
            "reviews_count": int(p.get("reviews_count", 0)),
            "image_url": p.get("image_url", "").replace(
                "example.com/images", "via.placeholder.com/300?text=Product"
            ),
            "specs": specs,
            "created_at": datetime.fromisoformat(p["created_at"]) if isinstance(p.get("created_at"), str) else datetime.utcnow()
        }
        products.append(prod_doc)
    
    if products:
        db.products.insert_many(products)
        print(f"    ✓ {len(products)} products")
    
    # 5. Price History (generate mock for each product)
    print("  ↳ Generating price history...")
    price_history_docs = []
    today = datetime.now()
    
    for p in products:
        current_price = p["final_price"]
        for i in range(6):  # 6 months
            date_point = today - timedelta(days=i * 30)
            hist_price = current_price * (1 + random.uniform(-0.1, 0.1))
            price_history_docs.append({
                "product_id": p["_id"],
                "price": round(hist_price, 2),
                "date": date_point,
                "region": p["region_code"]
            })
    
    if price_history_docs:
        db.price_history.insert_many(price_history_docs)
        print(f"    ✓ {len(price_history_docs)} price history records")
    
    # 6. Users (from JSON if available)
    print("  ↳ Seeding users...")
    users = []
    for u in data.get("users", []):
        users.append({
            "_id": u.get("user_id", u.get("id")),
            "full_name": u.get("full_name", ""),
            "region_code": u.get("region_code", ""),
            "created_at": datetime.fromisoformat(u["created_at"]) if isinstance(u.get("created_at"), str) else datetime.utcnow()
        })
    if users:
        db.users.insert_many(users)
        print(f"    ✓ {len(users)} users")
    
    # 7. Create indexes for performance
    print("  ↳ Creating indexes...")
    db.products.create_index("category_id")
    db.products.create_index("seller_id")
    db.products.create_index("region_code")
    db.products.create_index([("title", "text"), ("description", "text")])
    db.products.create_index("final_price")
    db.products.create_index("rating_avg")
    db.price_history.create_index("product_id")
    db.price_history.create_index("region")
    db.scan_history.create_index("created_at")
    print("    ✓ Indexes created")
    
    print(f"\n✅ MongoDB seeding complete!")
    print(f"   Database: agrivision")
    print(f"   Collections: categories({len(categories)}), regions({len(regions)}), "
          f"sellers({len(sellers)}), products({len(products)}), "
          f"price_history({len(price_history_docs)}), users({len(users)})")
    
    return True


if __name__ == "__main__":
    seed_mongodb()
