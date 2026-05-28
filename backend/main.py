from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import logging
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load env before imports
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

from services import local_model_service
from services import apple_keras_api
from database_mongo import init_mongo, close_mongo, mongo_available

from fastapi.staticfiles import StaticFiles

app = FastAPI(title="AgriVision API", version="2.0.0")

# Mount static files for local images
import os
os.makedirs("static/products", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# CORS Setup (Allow mobile app to connect)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """Initialize MongoDB and models on startup"""
    logger.info("=" * 60)
    logger.info("🌱 AgriVision API Starting...")
    logger.info("=" * 60)

    # Initialize MongoDB
    await init_mongo()

    # Check AI mode
    use_mock = os.getenv("USE_MOCK_AI", "false").lower() == "true"
    use_local = os.getenv("USE_LOCAL_MODEL", "true").lower() == "true"

    if use_mock:
        logger.info("🎭 Running in MOCK AI mode")
    elif use_local:
        logger.info("💻 Running in LOCAL Model mode (local YOLO/PyTorch model)")
    else:
        logger.info("🤖 Running in REAL AI mode (Roboflow)")

    logger.info("="*60)
    logger.info("✅ Server ready at http://0.0.0.0:8001")
    logger.info("="*60)

@app.on_event("shutdown")
async def shutdown_event():
    """Close MongoDB connection on shutdown"""
    await close_mongo()

@app.get("/products")
async def get_products():
    """Get all available marketplace products"""
    from database_mongo import db, mongo_available as ma, MVP_PRODUCTS
    if not ma or db is None:
        return MVP_PRODUCTS
    try:
        cursor = db.products.find().limit(20)
        products = []
        async for doc in cursor:
            products.append({
                "id": str(doc["_id"]),
                "name": doc.get("title", ""),
                "category": doc.get("category_name", ""),
                "price": f"{int(doc.get('final_price', 0)):,} so'm",
                "description": doc.get("description", ""),
                "image_url": doc.get("image_url", ""),
            })
        return products if products else MVP_PRODUCTS
    except Exception:
        return MVP_PRODUCTS

@app.get("/products/{product_id}")
async def get_product(product_id: str):
    """Get single product details"""
    from database_mongo import db, mongo_available as ma, MVP_PRODUCTS
    if not ma or db is None:
        product = next((p for p in MVP_PRODUCTS if str(p["id"]) == product_id), None)
        if product:
            return product
        return {"error": "Product not found"}
    try:
        doc = await db.products.find_one({"_id": product_id})
        if doc:
            return {
                "id": str(doc["_id"]),
                "name": doc.get("title", ""),
                "category": doc.get("category_name", ""),
                "price": f"{int(doc.get('final_price', 0)):,} so'm",
                "description": doc.get("description", ""),
                "image_url": doc.get("image_url", ""),
            }
        return {"error": "Product not found"}
    except Exception:
        return {"error": "Product not found"}


@app.get("/")
def read_root():
    return {"message": "Welcome to AgriVision API", "version": "2.0", "database": "MongoDB"}

import urllib.request
import xml.etree.ElementTree as ET
from urllib.error import URLError
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

# Agricultural keyword filters (Uzbek)
AGRO_KEYWORDS = [
    'qishloq', 'agro', 'dehqon', 'fermer', 'hosil', "bug'doy", 'paxta',
    'suv', 'iqtisod', 'ekin', 'dala', 'sabzavot', 'meva', 'chorva',
    "o'g'it", 'sugʻorish', "sug'orish", 'texnika', 'traktor',
    'kasallik', 'zararkunanda', 'himoya', "yig'im", 'mevachilik',
    'paxtachilik', 'gallachilik', 'irrigatsiya', 'agrar',
]

# English keywords for external sources such as AgWeb.
EN_AGRO_KEYWORDS = [
    'farm', 'farming', 'agriculture', 'agricultural', 'crop', 'crops',
    'harvest', 'soil', 'irrigation', 'tractor', 'pest', 'disease',
    'livestock', 'grain', 'corn', 'wheat', 'soybean', 'fertilizer',
    'produce', 'commodity', 'rural', 'yield', 'orchard',
]

# RSS manbalar: (url, ko'rsatiladigan nomi, sayt havolasi)
DEFAULT_RSS_FEEDS = [
    ('https://kun.uz/uz/rss',           'KUN.UZ',    'https://kun.uz'),
    ('https://www.gazeta.uz/uz/rss/',   'GAZETA.UZ', 'https://www.gazeta.uz'),
    ('https://uzreport.news/rss',       'UZREPORT',  'https://uzreport.news'),
]


def _build_rss_feeds():
    """Return configured RSS feeds, optionally prefixed by a custom external feed."""
    feeds = list(DEFAULT_RSS_FEEDS)
    custom_feed_url = os.getenv('NEWS_RSS_URL')
    if custom_feed_url:
        feeds.insert(0, (custom_feed_url, 'AGWEB', 'https://www.agweb.com/'))
    return feeds


def _matches_agro_keywords(text: str, source: str, source_url: str) -> bool:
    combined_lower = (text or '').lower()
    source_name = (source or '').upper()
    source_link = (source_url or '').lower()

    keywords = AGRO_KEYWORDS
    if source_name == 'AGWEB' or 'agweb.com' in source_link:
        keywords = AGRO_KEYWORDS + EN_AGRO_KEYWORDS

    return any(keyword in combined_lower for keyword in keywords)


def _human_date(pub_dt: datetime, now: datetime) -> str:
    """Convert a parsed datetime to a human-readable Uzbek relative string."""
    delta = now - pub_dt
    if delta.days == 0:
        hours = delta.seconds // 3600
        if hours == 0:
            return "Hozirgina"
        return f"{hours} soat oldin"
    if delta.days == 1:
        return "Kecha"
    return f"{delta.days} kun oldin"


def _parse_rss(xml_data: bytes, source: str, source_url: str):
    """
    Parse RSS XML, filter by:
      - Last 7 days
      - Agricultural keywords
    Returns list of news dicts with 'source' and 'source_url' fields.
    """
    root = ET.fromstring(xml_data)
    items = []
    now = datetime.now(timezone.utc)
    one_week_ago = now - timedelta(days=7)

    for item in root.findall('./channel/item'):
        title   = (item.findtext('title')       or '').strip()
        desc    = (item.findtext('description') or '').strip()
        pub_raw = (item.findtext('pubDate')     or '').strip()
        link    = (item.findtext('link')        or '').strip()

        # ── 1 haftalik filter ──
        date_str = "So'nggi hafta"
        if pub_raw:
            try:
                pub_dt = parsedate_to_datetime(pub_raw)
                if pub_dt < one_week_ago:
                    continue
                date_str = _human_date(pub_dt, now)
            except Exception:
                pass  # Sana o'qib bo'lmasa, filtrlanmaydi

        # ── Qishloq xo'jaligi kalit so'zlar filtri ──
        if not _matches_agro_keywords(f'{title} {desc}', source, source_url):
            continue

        idx = len(items) % 6 + 1
        items.append({
            'id'        : link or f'{source}_{len(items)}',
            'category'  : 'AGRO YANGILIK',
            'title'     : title,
            'content'   : desc + (f'\n\nManba: {link}' if link else ''),
            'date'      : date_str,
            'image'     : f'https://picsum.photos/seed/{idx}farm/500/300',
            'source'    : source,
            'source_url': source_url,
            'link'      : link,
        })
    return items


@app.get('/news')
async def get_news():
    """
    Haqiqiy vaqtdagi qishloq xo'jaligi yangiliklari — O'zbekiston RSS manbalaridan.
    Manbalar: KUN.UZ → GAZETA.UZ → UZREPORT (ketma-ket uriniladi).
    Faqat so'nggi 7 kundagi yangiliklar qaytariladi.
    Agar hech biri ishlamasa — tuzilgan fallback yangiliklar qaytariladi.
    """
    for feed_url, source, source_url in _build_rss_feeds():
        try:
            req = urllib.request.Request(
                feed_url,
                headers={'User-Agent': 'Mozilla/5.0 AgriVision/2.0'}
            )
            with urllib.request.urlopen(req, timeout=6) as resp:
                xml_data = resp.read()
            items = _parse_rss(xml_data, source, source_url)
            if items:
                logger.info(f'News: {len(items)} ta yangilik olindi — manba: {source}')
                return items[:6]
            else:
                logger.info(f'News: {source} dan agro yangilik topilmadi, keyingiga o\'tildi')
        except Exception as e:
            logger.warning(f'RSS fetch failed ({source}): {e}')

    # ── Fallback: to'liq qo'lda yozilgan yangiliklar ──────────────
    logger.info('News: fallback yangiliklar qaytarilmoqda')
    now = datetime.now(timezone.utc)

    def days_ago_str(n: int) -> str:
        dt = now - timedelta(days=n)
        return dt.strftime('%d.%m.%Y')

    return [
        {
            'id'        : 'fallback_1',
            'category'  : "QISHLOQ XO'JALIGI",
            'title'     : "2026 yil bug'doy xarid narxi 3 400 so'mga oshirildi",
            'content'   : "Agro-sanoat vazirligi 2026 yil hosili uchun bug'doy kafolatlangan "
                          "xarid narxini har kilogramm uchun 3 400 so'm etib belgiladi. "
                          "Fermerlar uchun imtiyozli kreditlar ham joriy etiladi.",
            'date'      : days_ago_str(1),
            'image'     : 'https://picsum.photos/seed/wheat2026/500/300',
            'source'    : 'AgriVision',
            'source_url': '',
            'link'      : '',
        },
        {
            'id'        : 'fallback_2',
            'category'  : 'TEXNOLOGIYA',
            'title'     : "Qishloq xo'jaligida dron texnologiyasi keng joriy etilmoqda",
            'content'   : "O'zbekistonda joriy mavsum uchun 150 dan ortiq agrodron xizmatga "
                          "kiritildi. Ular dalalarni kuzatish, dorilashtirish va sug'orishni "
                          "10 barobar tezlashtiradi.",
            'date'      : days_ago_str(2),
            'image'     : 'https://picsum.photos/seed/agrodrone/500/300',
            'source'    : 'AgriVision',
            'source_url': '',
            'link'      : '',
        },
        {
            'id'        : 'fallback_3',
            'category'  : 'OB-HAVO TAVSIYASI',
            'title'     : "Bu hafta kuchli yomg'ir kutilmoqda — fermerlar ogoh bo'lsin",
            'content'   : "O'zgidromet Toshkent, Samarqand va Farg'ona viloyatlarida "
                          "kuchli yomg'ir va do'l ehtimoli borligini ma'lum qildi. "
                          "Dalalardan texnikani olib ketish va fungitsidlarni oldindan "
                          "qo'llash tavsiya etiladi.",
            'date'      : days_ago_str(3),
            'image'     : 'https://picsum.photos/seed/rainfarm/500/300',
            'source'    : 'AgriVision',
            'source_url': '',
            'link'      : '',
        },
        {
            'id'        : 'fallback_4',
            'category'  : 'BOZOR NARXLARI',
            'title'     : "Pomidor narxi mavsumiy pasayish boshladi — 2 500 so'm/kg",
            'content'   : "Respublika bozorlarida yangi yig'im-terim boshlanishi bilan "
                          "pomidor narxi 2 500 so'mgacha tushdi. Ekspert tez orada "
                          "narxlar yanada kamayishini kutmoqda.",
            'date'      : days_ago_str(4),
            'image'     : 'https://picsum.photos/seed/tomato2026/500/300',
            'source'    : 'AgriVision',
            'source_url': '',
            'link'      : '',
        },
        {
            'id'        : 'fallback_5',
            'category'  : "QISHLOQ XO'JALIGI",
            'title'     : "Paxta terimi: bu yil 3,8 million tonna mo'ljallangan",
            'content'   : "Qishloq xo'jaligi vazirligi 2026 yil paxta terimida "
                          "3,8 million tonna nishonga erishish rejasini tasdiqladi. "
                          "Mexanizatsiya darajasi 65% ga yetkazilishi kutilmoqda.",
            'date'      : days_ago_str(5),
            'image'     : 'https://picsum.photos/seed/cotton2026/500/300',
            'source'    : 'AgriVision',
            'source_url': '',
            'link'      : '',
        },
    ]


@app.get("/health")
async def health_check():
    """Health check endpoint to verify server status"""
    from database_mongo import mongo_available as ma
    use_mock = os.getenv("USE_MOCK_AI", "false").lower() == "true"
    return {
        "status": "healthy",
        "database": "mongodb_connected" if ma else "disconnected",
        "ai_mode": "mock" if use_mock else "local"
    }

# Include routers
app.include_router(local_model_service.router)
app.include_router(apple_keras_api.router)
from services import marketplace_service
app.include_router(marketplace_service.router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
