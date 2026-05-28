"""
MongoDB database connection module for AgriVision.
Uses motor (async) for FastAPI and pymongo (sync) for seeding.
"""
import os
import logging
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

logger = logging.getLogger(__name__)

# MongoDB connection string
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "agrivision")

# Global async client & database (for FastAPI endpoints)
mongo_client: AsyncIOMotorClient = None
db = None

# Global flag
mongo_available = False


async def init_mongo():
    """Initialize async MongoDB connection for FastAPI."""
    global mongo_client, db, mongo_available
    try:
        mongo_client = AsyncIOMotorClient(MONGODB_URI)
        db = mongo_client[MONGODB_DB_NAME]
        # Ping to verify connection
        await mongo_client.admin.command("ping")
        mongo_available = True
        logger.info(f"✓ MongoDB connected: {MONGODB_DB_NAME}")
        return True
    except Exception as e:
        logger.warning(f"⚠ MongoDB connection failed: {e}")
        logger.warning("⚠ Application will run in fallback mode (JSON dataset)")
        mongo_available = False
        return False


async def close_mongo():
    """Close MongoDB connection."""
    global mongo_client, mongo_available
    if mongo_client:
        mongo_client.close()
        mongo_available = False
        logger.info("MongoDB connection closed")


def get_sync_client():
    """Get a synchronous pymongo client (used for seeding)."""
    client = MongoClient(MONGODB_URI)
    return client[MONGODB_DB_NAME]


def get_db():
    """Get the async database instance."""
    return db


# --- MVP Hardcoded Products (fallback when MongoDB is unavailable) ---
MVP_PRODUCTS = [
    {
        "id": 1,
        "name": "Mis Kuparosi",
        "category": "Fungitsid",
        "price": "25,000 so'm",
        "description": "Zamburug'li kasalliklarga qarshi samarali vosita. Un-shudring va chirishga qarshi.",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2e/Copper%28II%29-sulfate-pentahydrate-sample.jpg/440px-Copper%28II%29-sulfate-pentahydrate-sample.jpg"
    },
    {
        "id": 2,
        "name": "Karbamid (Mochevina)",
        "category": "O'g'it",
        "price": "12,000 so'm/kg",
        "description": "Azotli o'g'it, o'simlikni o'sishini tezlashtiradi va barglarini yashil qiladi.",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/e/ed/Urea_Fertilizer.jpg"
    },
    {
        "id": 3,
        "name": "Topaz 100 EC",
        "category": "Fungitsid",
        "price": "45,000 so'm",
        "description": "Un-shudring va boshqa zamburug'li kasalliklarni davolash uchun tizimli fungitsid.",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e1/Farmer_spraying_pesticide.jpg/640px-Farmer_spraying_pesticide.jpg"
    },
    {
        "id": 4,
        "name": "Ammafos",
        "category": "O'g'it",
        "price": "8,000 so'm/kg",
        "description": "Fosforli o'g'it, ildiz tizimini rivojlantirish uchun.",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/e/e1/Fertilizer_pellets.jpg"
    },
    {
        "id": 5,
        "name": "Bog' qaychisi",
        "category": "Asbob",
        "price": "60,000 so'm",
        "description": "Kasallangan shoxlarni kesish uchun maxsus qaychi.",
        "image_url": "https://cdn.pixabay.com/photo/2017/08/05/17/42/secateurs-2583852_640.jpg"
    }
]


async def get_recommended_products(disease_name: str):
    """Returns recommended products based on disease name (MVP fallback)."""
    disease_lower = disease_name.lower()
    if "healthy" in disease_lower:
        return [p for p in MVP_PRODUCTS if p["category"] in ["O'g'it", "Asbob"]]
    elif any(k in disease_lower for k in ["powdery mildew", "un-shudring", "mold", "fungus", "rot", "blight", "rust", "scab"]):
        return [p for p in MVP_PRODUCTS if p["category"] == "Fungitsid" or p["name"] == "Bog' qaychisi"]
    elif "deficiency" in disease_lower or "yetishmovchiligi" in disease_lower:
        return [p for p in MVP_PRODUCTS if p["category"] == "O'g'it"]
    else:
        return MVP_PRODUCTS[:3]
