"""
Pixabay API yordamida yangi qishloq xo'jaligi mahsulotlarini MongoDB'ga qo'shish.
Har bir mahsulot uchun Pixabay'dan haqiqiy rasm olinadi.
"""
import pymongo
import requests
import time

PIXABAY_API_KEY = "54831796-790495b235e96d856783313a1"
PIXABAY_URL = "https://pixabay.com/api/"
MONGO_URI = "mongodb+srv://baxtiyorpardaboyev899_db_user:Baxtiyor-00@agrivision-cluster.bx3fcsu.mongodb.net/?appName=agrivision-cluster"

# Yangi mahsulotlar ro'yxati (nomi, kategoriya, narx, tavsif, qiziqarli fakt, pixabay qidiruv so'zi)
NEW_PRODUCTS = [
    # === Meva ===
    {
        "name": "Uzum",
        "category": "Meva",
        "price": 20000,
        "description": "Shirin va suvli uzum. Tarkibida vitaminlar va antioksidantlar ko'p.",
        "interestingFact": "Uzum 8 000 yildan beri ekiladi. Dunyodagi barcha uzumning 71% vinochilikda, 27% meva sifatida, 2% quritilgan mayiz sifatida iste'mol qilinadi.",
        "search_query": "grapes vineyard fresh"
    },
    {
        "name": "Anor",
        "category": "Meva",
        "price": 25000,
        "description": "Vitaminlarga boy, qizil donali anor. Immunitetni mustahkamlaydi.",
        "interestingFact": "Anor eng qadimiy mevalardan biri bo'lib, 5 000 yillik tarixga ega. Bitta anor mevasida 600 tagacha don bo'lishi mumkin.",
        "search_query": "pomegranate fruit fresh"
    },
    {
        "name": "Nok",
        "category": "Meva",
        "price": 18000,
        "description": "Shirin, suvli nok. Oshqozon uchun foydali, tarkibida pektin moddasi bor.",
        "interestingFact": "Nok daraxtlari 100 yilgacha yashab, meva berishi mumkin. Qadimgi Xitoyda nok abadiylik va uzoq umr ramzi hisoblangan.",
        "search_query": "pear fruit tree"
    },
    # === Sabzavot ===
    {
        "name": "Sabzi",
        "category": "Sabzavot",
        "price": 7000,
        "description": "Yangi, tabiiy sabzi. Beta-karotin manbai, ko'z uchun foydali.",
        "interestingFact": "Sabzi dastlab binafsha rangda bo'lgan! To'q sariq sabzi 17-asrda Gollandiyada Oranj sulolasi sharafiga selektsiya qilingan.",
        "search_query": "carrots fresh organic"
    },
    {
        "name": "Piyoz",
        "category": "Sabzavot",
        "price": 5000,
        "description": "Mahalliy piyoz. Oshxonaning ajralmas qismi, antibakterial xususiyatlarga ega.",
        "interestingFact": "Piyoz 5 000 yildan beri ekiladi. Qadimgi Misrda piyoz shunchalik qadrli bo'lganki, u to'lov vositasi sifatida ishlatilgan va piramida quruvchilarga maosh sifatida berilgan.",
        "search_query": "onion harvest field"
    },
    {
        "name": "Sarimsoq",
        "category": "Sabzavot",
        "price": 30000,
        "description": "Mahalliy sarimsoq. Kuchli antibiotik, immunitetni oshiradi.",
        "interestingFact": "Sarimsoq tarixda eng ko'p tibbiy maqsadlarda ishlatilgan o'simlik. Birinchi jahon urushi paytida yaralarni dezinfektsiya qilish uchun ishlatilgan va 'rus penitsilini' deb nomlangan.",
        "search_query": "garlic bulbs fresh"
    },
    {
        "name": "Karam",
        "category": "Sabzavot",
        "price": 4000,
        "description": "Yangi oq karam. Salat, sho'rva va turshava uchun ideal.",
        "interestingFact": "Karam Yevropada eng mashhur sabzavotlardan biri bo'lib, nemislarning sauerkraut (turshi karam) retsepti 1 000 yildan ortiq tarixga ega.",
        "search_query": "cabbage vegetable fresh"
    },
    {
        "name": "Qalampir",
        "category": "Sabzavot",
        "price": 12000,
        "description": "Shirin bolgar qalampiri. Vitamin C ga juda boy, salatlar uchun zo'r.",
        "interestingFact": "Shirin qalampir apelsinga qaraganda 3 baravar ko'p vitamin C saqlaydi. Qizil qalampir aslida pishib yetilgan yashil qalampirdir.",
        "search_query": "bell pepper colorful fresh"
    },
    # === Don ekinlari ===
    {
        "name": "Bug'doy urug'i",
        "category": "Don ekinlari",
        "price": 8000,
        "description": "Yuqori navli bug'doy urug'i. Quruqchilikka bardoshli, ko'p hosil beradi.",
        "interestingFact": "Bug'doy yer yuzida eng ko'p ekiladigan ekin bo'lib, dunyo aholisining 35% asosiy ozuqasini tashkil qiladi. Ilk bug'doy 10 000 yil oldin Mesopotamiyada ekilgan.",
        "search_query": "wheat field golden"
    },
    {
        "name": "Sholi (Guruch)",
        "category": "Don ekinlari",
        "price": 15000,
        "description": "Premium guruch urug'i. Hosildor, kasalliklarga bardoshli nav.",
        "interestingFact": "Guruch dunyo aholisining yarmidan ko'prog'ining asosiy oziqasi. Bir gektar sholi dalasi 5 kishini bir yil boqishi mumkin.",
        "search_query": "rice paddy field"
    },
    {
        "name": "Makkajo'xori urug'i",
        "category": "Don ekinlari",
        "price": 10000,
        "description": "Yuqori hosildor makkajo'xori urug'i. Oziqa-ovqat va chorvachilik uchun.",
        "interestingFact": "Makkajo'xori Meksikada 7 000 yil oldin madaniylashtirilgan. Bir makkajo'xori so'tasi o'rtacha 800 ta dondan iborat va ular doimo juft sonda bo'ladi.",
        "search_query": "corn field agriculture"
    },
    # === Kimyoviy vositalar ===
    {
        "name": "Fitoverm (bioinsektitsid)",
        "category": "Kimyoviy vositalar",
        "price": 45000,
        "description": "Tabiiy bioinsektitsid. Zararkunandalarga qarshi samarali, inson uchun xavfsiz.",
        "interestingFact": "Bioinsektitsidlar tuproq mikroorganizmlaridan olinadi. Ular an'anaviy pestitsidlarga qaraganda 10 baravar tez parchalanadi va atrof-muhitga zarar yetkazmaydi.",
        "search_query": "organic pesticide spray farm"
    },
    {
        "name": "Mis kuporosi (fungitsid)",
        "category": "Kimyoviy vositalar",
        "price": 35000,
        "description": "Zamburug'li kasalliklarga qarshi samarali vosita. Un-shudring va chirishga qarshi.",
        "interestingFact": "Mis kuporosi 150 yildan ortiq vaqtdan beri qishloq xo'jaligida ishlatiladi. Frantsiyada uzum toklaini himoya qilish uchun 1880-yillarda 'Bordo suyuqligi' nomi bilan mashhur bo'lgan.",
        "search_query": "copper sulfate agriculture blue"
    },
    # === Texnika ===
    {
        "name": "Motoblok",
        "category": "Texnika",
        "price": 8500000,
        "description": "Ko'p funksiyali motoblok. Yer haydash, kultivasiya va yuklarni tashish uchun.",
        "interestingFact": "Birinchi motoblok 1920-yillarda Shveytsariyada ixtiro qilingan. Zamonaviy motobloklar kichik fermer uchun traktor o'rnini bosadi va 10 baravar arzon.",
        "search_query": "cultivator tiller small farm"
    },
    {
        "name": "Suv nasosi",
        "category": "Texnika",
        "price": 1200000,
        "description": "Qishloq xo'jaligi uchun suv nasosi. Soatiga 5000 litr suv beradi.",
        "interestingFact": "Arximed vintli nasosni miloddan avvalgi 3-asrda ixtiro qilgan. Zamonaviy qishloq xo'jaligi nasoslari uning printsipiga asoslangan holda 100 baravar samaraliroq ishlaydi.",
        "search_query": "water pump irrigation agriculture"
    },
    # === Issiqxona ===
    {
        "name": "Issiqxona plyonkasi",
        "category": "Issiqxona",
        "price": 15000,
        "description": "UV himoyali polietilen plyonka. 3 yil xizmat qiladi, issiqlikni yaxshi saqlaydi.",
        "interestingFact": "Issiqxonalar Rim imperiyasi davrida ixtiro qilingan — imperator Tiberiy uchun har kuni bodring yetishtirilgan. Zamonaviy plyonkali issiqxonalar Xitoyda eng ko'p bo'lib, 3 million gektarni egallaydi.",
        "search_query": "greenhouse plastic film agriculture"
    },
    {
        "name": "Issiqxona konstruksiyasi",
        "category": "Issiqxona",
        "price": 5000000,
        "description": "Galvanizlangan po'lat konstruksiya. 6x3 metr, polikarbonat yoki plyonka uchun.",
        "interestingFact": "Gollandiya issiqxona texnologiyasida dunyo yetakchisi — mamlakat hududining 0.25% issiqxonalar bilan qoplangan bo'lsa ham, dunyo bo'yicha 2-eng yirik qishloq xo'jalik eksportchisi.",
        "search_query": "greenhouse metal frame structure"
    },
    # === Urug'lik ===
    {
        "name": "Pomidor urug'i",
        "category": "Urug'lik",
        "price": 12000,
        "description": "Gibrid pomidor urug'i. Kasalliklarga chidamli, yuqori hosildor.",
        "interestingFact": "Dunyoda 10 000 dan ortiq pomidor navi mavjud. Eng og'ir pomidor 2022-yilda AQShda o'stirilgan bo'lib, 5 kg dan ortiq tortgan.",
        "search_query": "tomato seeds planting"
    },
    {
        "name": "Qovun urug'i",
        "category": "Urug'lik",
        "price": 20000,
        "description": "O'zbekistonning mashhur qovun navlari urug'i. Torpedo va Obi novvot.",
        "interestingFact": "O'zbekiston qovunlari dunyoda eng shirin hisoblanadi. O'rta asrlarda Buxoro qovunlari Xitoy imperatoriga sovg'a sifatida qo'yilgan muz bilan yuborilgan.",
        "search_query": "melon seeds cantaloupe"
    },
    # === O'g'it ===
    {
        "name": "Biogumus",
        "category": "O'g'it",
        "price": 30000,
        "description": "Tabiiy organik o'g'it. Tuproq unumdorligini oshiradi, ekologik toza.",
        "interestingFact": "Biogumus qizil kaliforniya chuvalchanglari yordamida tayyorlanadi. 1 tonna biogumus ishlab chiqarish uchun 100 000 ga yaqin chuvalchang kerak.",
        "search_query": "organic compost fertilizer soil"
    },
]


def get_pixabay_image(query: str) -> str:
    """Pixabay API orqali rasm URL olish."""
    try:
        params = {
            "key": PIXABAY_API_KEY,
            "q": query,
            "image_type": "photo",
            "per_page": 3,
            "safesearch": "true",
            "min_width": 400,
        }
        resp = requests.get(PIXABAY_URL, params=params, timeout=10)
        data = resp.json()
        if data.get("hits"):
            # Birinchi natijani olish — webformatURL sifatli va o'rtacha hajmda
            return data["hits"][0]["webformatURL"]
    except Exception as e:
        print(f"  ⚠ Pixabay xatolik ({query}): {e}")
    return ""


def main():
    print("🔗 MongoDB'ga ulanmoqda...")
    client = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=15000)
    db = client["agrivision"]

    existing = set()
    for p in db.products.find({}, {"name": 1, "_id": 0}):
        existing.add(p["name"])
    print(f"📦 Bazada {len(existing)} ta mahsulot mavjud\n")

    added = 0
    skipped = 0

    for product in NEW_PRODUCTS:
        name = product["name"]
        if name in existing:
            print(f"  ⏩ {name} — allaqachon bor, o'tkazildi")
            skipped += 1
            continue

        # Pixabay'dan rasm olish
        print(f"  🔍 {name} — rasm qidirilmoqda...", end=" ")
        image_url = get_pixabay_image(product["search_query"])

        if image_url:
            print(f"✅ topildi")
        else:
            print(f"❌ topilmadi, placeholder ishlatiladi")
            image_url = f"https://via.placeholder.com/400?text={name.replace(' ', '+')}"

        doc = {
            "name": name,
            "category": product["category"],
            "price": product["price"],
            "description": product["description"],
            "interestingFact": product["interestingFact"],
            "imageUrl": image_url,
            "unit": "dona",
        }
        db.products.insert_one(doc)
        added += 1
        time.sleep(0.3)  # API rate limit uchun

    print(f"\n{'='*50}")
    print(f"✅ {added} ta yangi mahsulot qo'shildi")
    print(f"⏩ {skipped} ta o'tkazildi (allaqachon bor)")
    print(f"📦 Jami bazada: {db.products.count_documents({})} ta mahsulot")


if __name__ == "__main__":
    main()
