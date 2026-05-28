"""
Marketplace service - MongoDB version.
Provides product listing, search, categories, and price analytics.
"""
from fastapi import APIRouter, HTTPException
from typing import List, Optional
from pydantic import BaseModel
from datetime import date, datetime, timedelta
import json
import os
import random

router = APIRouter(prefix="/marketplace", tags=["Marketplace"])

# --- Dataset fallback (when DB is unavailable) ---

_DATASET_CACHE = None

def _load_dataset_json():
    global _DATASET_CACHE
    if _DATASET_CACHE is not None and _DATASET_CACHE.get("products"):
        return _DATASET_CACHE

    dataset_dir = os.getenv("DATASET_DIR")
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    alt_base_dir = os.path.dirname(base_dir)

    candidates = []
    if dataset_dir:
        candidates.append(os.path.join(dataset_dir, "agrivision_mock_data", "agrivision_mock_data.json"))
    candidates.append(os.path.join(base_dir, "dataset", "agrivision_mock_data", "agrivision_mock_data.json"))
    candidates.append(os.path.join(alt_base_dir, "dataset", "agrivision_mock_data", "agrivision_mock_data.json"))

    for json_path in candidates:
        if not os.path.exists(json_path):
            continue
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                _DATASET_CACHE = json.load(f)
            if _DATASET_CACHE.get("products"):
                return _DATASET_CACHE
        except Exception:
            continue

    return {"products": [], "categories": [], "sellers": []}

def _build_fallback_categories():
    data = _load_dataset_json()
    categories = data.get("categories", [])
    return [
        {"id": idx + 1, "name": c.get("name_uz", c.get("name", "")), "icon": "leaf"}
        for idx, c in enumerate(categories)
    ]

def _build_fallback_products():
    data = _load_dataset_json()
    categories = data.get("categories", [])
    sellers = data.get("sellers", [])

    cat_id_map = {c.get("id"): idx + 1 for idx, c in enumerate(categories)}
    cat_name_map = {c.get("id"): c.get("name_uz", c.get("name", "")) for c in categories}
    seller_name_map = {s.get("seller_id"): s.get("name", "") for s in sellers}

    def _coerce_int(value):
        if isinstance(value, int):
            return value
        if isinstance(value, str):
            digits = "".join(ch for ch in value if ch.isdigit())
            if digits:
                return int(digits)
        return 0

    products = []
    for p in data.get("products", []):
        raw_category_id = p.get("category_id")
        raw_seller_id = p.get("seller_id")
        products.append({
            "id": _coerce_int(p.get("product_id")),
            "name": p.get("title", ""),
            "description": p.get("description_uz", p.get("title", "")),
            "price": float(p.get("final_price_uzs", 0)),
            "unit": p.get("unit", "dona"),
            "image_url": p.get("image_url", "").replace("example.com/images", "via.placeholder.com/300?text=Product"),
            "category_id": cat_id_map.get(raw_category_id, 0),
            "seller_id": _coerce_int(raw_seller_id),
            "category_name": cat_name_map.get(raw_category_id, "Unknown"),
            "seller_name": seller_name_map.get(raw_seller_id, "Unknown")
        })

    return products

def _build_fallback_price_history(product_id: int, region: Optional[str] = None):
    # Simple mock history for 6 months
    products = _build_fallback_products()
    product = next((p for p in products if p["id"] == product_id), None)
    if not product:
        return None

    history = []
    current_price = float(product.get("price", 0))
    today = datetime.now()

    for i in range(6):
        date_point = today - timedelta(days=i * 30)
        hist_price = current_price * (1 + random.uniform(-0.1, 0.1))
        history.append({
            "date": date_point.date(),
            "price": round(hist_price, 2),
            "region": region or "Unknown"
        })

    return list(reversed(history))

# --- Pydantic Schemas ---

class CategorySchema(BaseModel):
    id: str
    name: str
    icon: str


class ProductSchema(BaseModel):
    id: str
    name: str
    description: str
    price: float
    final_price: float = 0
    discount_pct: int = 0
    unit: str = "dona"
    image_url: str = ""
    category_id: str = ""
    seller_id: str = ""
    category_name: Optional[str] = None
    seller_name: Optional[str] = None
    brand: Optional[str] = None
    region_name: Optional[str] = None
    rating_avg: Optional[float] = None
    reviews_count: Optional[int] = None
    stock_qty: Optional[int] = None
    interesting_fact: Optional[str] = None


def _doc_to_product(doc) -> ProductSchema:
    """Convert a MongoDB document to ProductSchema.
    Handles both old seed format (title/category_name/image_url)
    and new Mongoose format (name/category/imageUrl)."""
    price_val = doc.get("price", 0) or 0
    return ProductSchema(
        id=str(doc["_id"]),
        name=doc.get("title") or doc.get("name", "Nomsiz"),
        description=doc.get("description", ""),
        price=float(price_val),
        final_price=float(doc.get("final_price", price_val) or price_val),
        discount_pct=int(doc.get("discount_pct", 0) or 0),
        unit=doc.get("unit", "dona"),
        image_url=doc.get("image_url") or doc.get("imageUrl", ""),
        category_id=str(doc.get("category_id", "")),
        seller_id=str(doc.get("seller_id", "")),
        category_name=doc.get("category_name") or doc.get("category", ""),
        seller_name=doc.get("seller_name", ""),
        brand=doc.get("brand", ""),
        region_name=doc.get("region_name", ""),
        rating_avg=doc.get("rating_avg"),
        reviews_count=doc.get("reviews_count"),
        stock_qty=doc.get("stock_qty"),
        interesting_fact=doc.get("interestingFact") or doc.get("interesting_fact"),
    )


class PricePoint(BaseModel):
    date: date
    price: float
    region: str


def _filter_fallback_products(products, category_id=None, search=None, seller_id=None):
    filtered = products
    if category_id:
        filtered = [p for p in filtered if p.get("category_id") == category_id]
    if seller_id:
        filtered = [p for p in filtered if p.get("seller_id") == seller_id]
    if search:
        q = search.lower()
        filtered = [
            p for p in filtered
            if q in p.get("name", "").lower() or q in p.get("description", "").lower()
        ]
    return filtered


# --- Endpoints ---

@router.get("/products", response_model=List[ProductSchema])
async def get_products(
    category_id: Optional[str] = None,
    search: Optional[str] = None,
    seller_id: Optional[str] = None,
    region: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort_by: Optional[str] = "rating",  # rating, price_asc, price_desc, newest
    limit: int = 50,
    skip: int = 0,
):
    from database_mongo import db, mongo_available

    if not mongo_available or db is None:
        return _filter_fallback_products(
            _build_fallback_products(), search=search
        )

    try:
        query = {}
        if category_id:
            # Support both old format (category_id) and new Mongoose format (category)
            query["$or"] = [
                {"category_id": category_id},
                {"category": category_id},
                {"category": {"$regex": f"^{category_id}$", "$options": "i"}},
            ]
        if seller_id:
            query["seller_id"] = seller_id
        if region:
            query["region_code"] = region
        if search:
            search_conditions = [
                {"title": {"$regex": search, "$options": "i"}},
                {"name": {"$regex": search, "$options": "i"}},
                {"description": {"$regex": search, "$options": "i"}},
                {"brand": {"$regex": search, "$options": "i"}},
                {"category": {"$regex": search, "$options": "i"}},
            ]
            if "$or" in query:
                # Combine with existing $or using $and
                existing_or = query.pop("$or")
                query.setdefault("$and", []).append({"$or": existing_or})
                query["$and"].append({"$or": search_conditions})
            else:
                query["$or"] = search_conditions
        if min_price is not None or max_price is not None:
            price_filter = {}
            if min_price is not None:
                price_filter["$gte"] = min_price
            if max_price is not None:
                price_filter["$lte"] = max_price
            query["$or"] = query.get("$or", []) or []
            query.setdefault("$and", []).append(
                {"$or": [{"final_price": price_filter}, {"price": price_filter}]}
            )

        sort_map = {
            "rating": [("rating_avg", -1)],
            "price_asc": [("final_price", 1), ("price", 1)],
            "price_desc": [("final_price", -1), ("price", -1)],
            "newest": [("created_at", -1)],
        }
        sort_order = sort_map.get(sort_by, [("rating_avg", -1)])

        cursor = db.products.find(query).sort(sort_order).skip(skip).limit(limit)
        products = []
        async for doc in cursor:
            products.append(_doc_to_product(doc))

        if not products:
            return _filter_fallback_products(
                _build_fallback_products(), search=search
            )
        return products

    except Exception as e:
        print(f"MongoDB products error: {e}")
        return _filter_fallback_products(_build_fallback_products(), search=search)


@router.get("/categories", response_model=List[CategorySchema])
async def get_categories():
    from database_mongo import db, mongo_available

    if not mongo_available or db is None:
        return _build_fallback_categories()
    try:
        # First check dedicated categories collection
        cursor = db.categories.find().sort("sort_order", 1)
        categories = []
        async for doc in cursor:
            categories.append(CategorySchema(
                id=str(doc["_id"]),
                name=doc.get("name", ""),
                icon=doc.get("icon", "leaf"),
            ))

        if categories:
            return categories

        # Fallback: extract unique categories from products themselves
        icon_map = {
            "meva": "apple", "asbob": "wrench", "o'g'it": "fertilizer",
            "ko'chat": "seedling", "urug'lik": "seed", "sug'orish": "droplet",
            "texnika": "tractor", "agrokimyo": "flask",
        }
        pipeline = [
            {"$group": {
                "_id": {"$ifNull": ["$category", {"$ifNull": ["$category_name", "Boshqa"]}]},
                "count": {"$sum": 1}
            }},
            {"$sort": {"_id": 1}}
        ]
        agg_cursor = db.products.aggregate(pipeline)
        async for doc in agg_cursor:
            cat_name = doc["_id"]
            cat_lower = cat_name.lower()
            icon = "leaf"
            for key, val in icon_map.items():
                if key in cat_lower:
                    icon = val
                    break
            categories.append(CategorySchema(
                id=cat_name,
                name=cat_name,
                icon=icon,
            ))

        return categories if categories else _build_fallback_categories()
    except Exception:
        return _build_fallback_categories()


@router.get("/sellers")
async def get_sellers(region: Optional[str] = None):
    from database_mongo import db, mongo_available

    if not mongo_available or db is None:
        return []
    try:
        query = {}
        if region:
            query["region_code"] = region
        cursor = db.sellers.find(query).sort("rating", -1)
        sellers = []
        async for doc in cursor:
            sellers.append({
                "id": str(doc["_id"]),
                "name": doc.get("name", ""),
                "region": doc.get("region_code", ""),
                "phone": doc.get("phone", ""),
                "rating": doc.get("rating", 0),
                "verified": doc.get("verified", False),
            })
        return sellers
    except Exception:
        return []


@router.get("/products/{product_id}", response_model=ProductSchema)
async def get_product_detail(product_id: str):
    from database_mongo import db, mongo_available

    if not mongo_available or db is None:
        products = _build_fallback_products()
        product = next((p for p in products if str(p["id"]) == product_id), None)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product

    try:
        doc = await db.products.find_one({"_id": product_id})
        if not doc:
            # Mongoose uses ObjectId — try matching string _id via the products collection
            from bson import ObjectId
            if ObjectId.is_valid(product_id):
                doc = await db.products.find_one({"_id": ObjectId(product_id)})
        if not doc:
            raise HTTPException(status_code=404, detail="Product not found")
        return _doc_to_product(doc)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=404, detail="Product not found")


@router.get("/analytics/price-history/{product_id}")
async def get_price_history(product_id: str, region: Optional[str] = None):
    from database_mongo import db, mongo_available

    if not mongo_available or db is None:
        try:
            pid = int(product_id)
        except ValueError:
            pid = 0
        history = _build_fallback_price_history(pid, region)
        if history is None:
            raise HTTPException(status_code=404, detail="Product not found")
        return history

    try:
        query = {"product_id": product_id}
        if region:
            query["region"] = region

        cursor = db.price_history.find(query).sort("date", 1)
        history = []
        async for doc in cursor:
            d = doc.get("date")
            if isinstance(d, datetime):
                d = d.date()
            history.append({
                "date": d,
                "price": doc.get("price", 0),
                "region": doc.get("region", ""),
            })
        return history
    except Exception:
        raise HTTPException(status_code=404, detail="Price history not found")


@router.get("/analytics/regions")
async def get_available_regions():
    from database_mongo import db, mongo_available

    if not mongo_available or db is None:
        return []
    try:
        cursor = db.regions.find()
        regions = []
        async for doc in cursor:
            regions.append({
                "code": str(doc["_id"]),
                "name": doc.get("name", ""),
            })
        return regions
    except Exception:
        return []


@router.get("/stats")
async def get_marketplace_stats():
    """Get marketplace overview statistics."""
    from database_mongo import db, mongo_available

    if not mongo_available or db is None:
        return {"products": 0, "sellers": 0, "categories": 0, "regions": 0}

    try:
        products_count = await db.products.count_documents({})
        sellers_count = await db.sellers.count_documents({})
        categories_count = await db.categories.count_documents({})
        regions_count = await db.regions.count_documents({})

        return {
            "products": products_count,
            "sellers": sellers_count,
            "categories": categories_count,
            "regions": regions_count,
        }
    except Exception:
        return {"products": 0, "sellers": 0, "categories": 0, "regions": 0}
