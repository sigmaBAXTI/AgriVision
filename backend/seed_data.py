from sqlalchemy.orm import Session
from models import Category, Product, Seller, PriceHistory
from datetime import datetime, timedelta
import random
import json
import os

def seed_marketplace(db: Session):
    """
    Populate the database with data from `agrivision_mock_data.json`.
    """
    # Clear existing data to ensure fresh JSON seed
    db.query(PriceHistory).delete()
    db.query(Product).delete()
    db.query(Seller).delete()
    db.query(Category).delete()
    db.commit()

    print("🌱 Seeding Marketplace Data from JSON...")
    
    # Path to dataset
    # Go up from backend/ to root, then to dataset/
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    JSON_PATH = os.path.join(BASE_DIR, "dataset", "agrivision_mock_data", "agrivision_mock_data.json")
    
    if not os.path.exists(JSON_PATH):
        print(f"❌ Dataset not found at {JSON_PATH}")
        return

    try:
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ Error reading dataset: {e}")
        return

    # 1. Categories
    print("  ↳ Seeding Categories...")
    cat_map = {} # map json_id -> db_obj
    
    # Icon mapping helper
    icon_map = {
        "seeds": "seed",
        "fertilizers": "fertilizer",
        "agrochem": "flask",
        "machinery": "tractor",
        "irrigation": "droplet",
        "tools": "tools"
    }

    for c in data.get("categories", []):
        cat_db = Category(
            name=c["name_uz"],
            icon=icon_map.get(c["id"], "leaf")
        )
        db.add(cat_db)
        db.commit()
        db.refresh(cat_db)
        cat_map[c["id"]] = cat_db

    # 2. Sellers
    print("  ↳ Seeding Sellers...")
    seller_map = {} # map seller_id -> db_obj
    
    for s in data.get("sellers", []):
        sel_db = Seller(
            name=s["name"],
            region=s["region_code"], # Using code like 'TOS' for now
            contact_info=s["phone"]
        )
        db.add(sel_db)
        db.commit()
        db.refresh(sel_db)
        seller_map[s["seller_id"]] = sel_db

    # 3. Products
    print("  ↳ Seeding Products...")
    products_list = data.get("products", [])
    
    for p in products_list:
        # Resolve foreign keys
        cat_obj = cat_map.get(p["category_id"])
        sel_obj = seller_map.get(p["seller_id"])
        
        if not cat_obj or not sel_obj:
            continue
            
        prod_db = Product(
            name=p["title"],
            description=p.get("description_uz", p["title"]),
            price=float(p["final_price_uzs"]),
            unit=p.get("unit", "dona"),
            image_url=p.get("image_url", "").replace("example.com/images", "via.placeholder.com/300?text=Product"), # Fallback image
            category_id=cat_obj.id,
            seller_id=sel_obj.id
        )
        db.add(prod_db)
        db.commit()
        db.refresh(prod_db)
        
        # 4. Generate Price History (Mock based on current price)
        # In a real scenario, we'd read `price_history.csv` but for speed/simplicity we generate realistic history
        current_price = prod_db.price
        today = datetime.now()
        
        for i in range(6): # 6 months
            date_point = today - timedelta(days=i*30)
            # Random variation
            hist_price = current_price * (1 + (random.uniform(-0.1, 0.1)))
            
            ph = PriceHistory(
                product_id=prod_db.id,
                price=round(hist_price, 2),
                date=date_point.date(),
                region=sel_obj.region
            )
            db.add(ph)
        
    db.commit()
    print(f"✅ Seeding Complete! Added {len(products_list)} products.")
