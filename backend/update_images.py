"""Update product image URLs in MongoDB."""
import pymongo

URI = "mongodb+srv://baxtiyorpardaboyev899_db_user:Baxtiyor-00@agrivision-cluster.bx3fcsu.mongodb.net/?appName=agrivision-cluster"
c = pymongo.MongoClient(URI, serverSelectionTimeoutMS=15000)
db = c["agrivision"]

updates = [
    ("Ketmon", "https://p0.pxfuel.com/preview/309/208/888/hoe-garden-tool-agriculture-gardening.jpg"),
    ("Peshaxa", "https://cdn.pixabay.com/photo/2012/04/13/13/44/pitchfork-32435_1280.png"),
    ("Pomidor ko'chati", "https://cdn.pixabay.com/photo/2017/05/12/17/14/tomato-2307590_1280.jpg"),
    ("Olma", "https://cdn.pixabay.com/photo/2016/01/05/13/58/apple-1122537_1280.jpg"),
    ("Tarvuz", "https://cdn.pixabay.com/photo/2016/11/29/13/08/watermelon-1869733_1280.jpg"),
    ("Mineral o'g'it (NPK 15-15-15)", "https://upload.wikimedia.org/wikipedia/commons/e/e1/Fertilizer_pellets.jpg"),
    ("Karbamid (Urea)", "https://upload.wikimedia.org/wikipedia/commons/e/ed/Urea_Fertilizer.jpg"),
    ("Tomchilatib sug'orish lentasi", "https://upload.wikimedia.org/wikipedia/commons/1/1d/Drip_irrigation_tape.jpg"),
    ("Bodring urug'i", "https://cdn.pixabay.com/photo/2015/05/21/21/58/seeds-777926_1280.jpg"),
    ("Kartoshka urug'i", "https://cdn.pixabay.com/photo/2017/05/21/21/04/potatoes-2332306_1280.jpg"),
]

total = 0
for name, url in updates:
    r = db.products.update_one({"name": name}, {"$set": {"imageUrl": url}})
    status = "OK" if r.modified_count else "SKIP"
    print(f"  {status} | {name}")
    total += r.modified_count

print(f"\n{total}/10 updated!")
