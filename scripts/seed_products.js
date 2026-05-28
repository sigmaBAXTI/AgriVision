/**
 * AgriVision — MongoDB Atlas bazasini yangilash skripti
 * Mongoose orqali Product kolleksiyasini tozalab, yangi qishloq xo'jaligi mahsulotlarini qo'shadi.
 *
 * Ishlatish:
 *   set MONGO_URI=mongodb+srv://...   (yoki .env faylda)
 *   node scripts/seed_products.js
 */

const mongoose = require("mongoose");
require("dotenv").config();

// ─── Mongoose Model ───────────────────────────────────────────────
const productSchema = new mongoose.Schema(
  {
    name:            { type: String, required: true },
    category:        { type: String, required: true },
    price:           { type: Number, required: true },
    imageUrl:        { type: String, default: "" },
    description:     { type: String, default: "" },
    interestingFact: { type: String, default: "" },
  },
  { timestamps: true }
);

const Product = mongoose.model("Product", productSchema);

// ─── Yangi mahsulotlar ro'yxati ──────────────────────────────────
const products = [
  {
    name: "Olma",
    category: "Meva",
    price: 15000,
    imageUrl: "https://via.placeholder.com/300?text=Olma",
    description:
      "Yangi, tabiiy olma — vitaminlarga boy, shirinligi va serligi bilan ajralib turadi.",
    interestingFact:
      "Dunyoda 7 500 dan ortiq olma navi mavjud. Qadimgi Qozog'iston (Olma-Ota) olmaning vatani hisoblanadi va olma DNK tahlili buni tasdiqlagan.",
  },
  {
    name: "Tarvuz",
    category: "Meva",
    price: 8000,
    imageUrl: "https://via.placeholder.com/300?text=Tarvuz",
    description:
      "Yozgi shirinlik — suvga boy, salqinlatuvchi tarvuz. Tarkibida likopen antioksidanti mavjud.",
    interestingFact:
      "Tarvuz dastlab Janubiy Afrikada, Kalaxari cho'lida o'sgan. Qadimgi Misr fir'avnlari qabrida tarvuz urug'lari topilgan — ular 5 000 yildan ortiq tarixga ega.",
  },
  {
    name: "Ketmon",
    category: "Asbob",
    price: 45000,
    imageUrl: "https://via.placeholder.com/300?text=Ketmon",
    description:
      "Mustahkam po'latdan yasalgan ketmon — yer haydash, o'tlarni yo'qotish va ekin parvarishlash uchun.",
    interestingFact:
      "Ketmon O'rta Osiyoning eng qadimiy qishloq xo'jaligi asboblaridan biri bo'lib, bronza davridan beri ishlatiladi. Uning shakli minglab yillar davomida deyarli o'zgarmagan.",
  },
  {
    name: "Peshaxa",
    category: "Asbob",
    price: 35000,
    imageUrl: "https://via.placeholder.com/300?text=Peshaxa",
    description:
      "Daraxtlarni kesish va shoxlarni budash uchun o'tkir peshaxa. Ergonomik dastali.",
    interestingFact:
      "Peshaxa neolit davridan beri ishlatiladi. Ilk tosh peshaxalar miloddan avvalgi 6 000-yillarga tegishli bo'lib, ular dehqonchilik inqilobining asosiy qurollaridan biri bo'lgan.",
  },
  {
    name: "Mineral o'g'it (NPK 15-15-15)",
    category: "O'g'it",
    price: 120000,
    imageUrl: "https://via.placeholder.com/300?text=Mineral+Ogit",
    description:
      "Azot, fosfor va kaliy muvozanatli kompleks o'g'it. Barcha ekinlar uchun universal.",
    interestingFact:
      "Mineral o'g'itlar 1840-yilda nemis kimyogari Yustus fon Libix tomonidan ilmiy asoslab berilgan. Bugungi kunda ular yersharining 50% oziq-ovqat ishlab chiqarishini ta'minlaydi.",
  },
  {
    name: "Pomidor ko'chati",
    category: "Ko'chat",
    price: 2500,
    imageUrl: "https://via.placeholder.com/300?text=Pomidor",
    description:
      "Issiqxona va ochiq yerda ekiladigan sifatli pomidor ko'chati. Yuqori hosildorlik.",
    interestingFact:
      "Pomidor Janubiy Amerikadan kelib chiqqan. Yevropaga 16-asrda olib kelinganida, uni zaharli deb hisoblashgan va faqat bezak o'simlik sifatida o'stirishgan.",
  },
  {
    name: "Bodring urug'i",
    category: "Urug'lik",
    price: 18000,
    imageUrl: "https://via.placeholder.com/300?text=Bodring",
    description:
      "Yuqori unumdorli gibrid bodring urug'i. Kasalliklarga chidamli, erta pishadi.",
    interestingFact:
      "Bodring 3 000 yildan ortiq vaqtdan beri ekiladi. U Hindistondan kelib chiqqan va Rim imperatori Tiberiy yil davomida bodring yeyishni talab qilgan — buning uchun maxsus issiqxonalar qurilgan.",
  },
  {
    name: "Kartoshka urug'i",
    category: "Urug'lik",
    price: 25000,
    imageUrl: "https://via.placeholder.com/300?text=Kartoshka",
    description:
      "Birinchi navli kartoshka urug'i. Quruqchilikka bardoshli, ko'p hosil beradi.",
    interestingFact:
      "Kartoshka Peru tog'larida 8 000 yil oldin madaniylashtirilgan. 1995-yilda kartoshka kosmosda ekilgan birinchi sabzavot bo'ldi — NASA kosmik kemada tajriba o'tkazgan.",
  },
  {
    name: "Karbamid (Urea)",
    category: "O'g'it",
    price: 95000,
    imageUrl: "https://via.placeholder.com/300?text=Karbamid",
    description:
      "46% azotli o'g'it. O'simliklarning yashil massasini oshirish uchun eng samarali azot manbai.",
    interestingFact:
      "Karbamid 1828-yilda Fridrix Vyoler tomonidan laboratoriyada sintez qilingan — bu organik birikmani sun'iy yo'l bilan olishning tarixdagi ilk holi bo'lib, «vitalizm» nazariyasiga zarba bergan.",
  },
  {
    name: "Tomchilatib sug'orish lentasi",
    category: "Sug'orish",
    price: 3500,
    imageUrl: "https://via.placeholder.com/300?text=Tomchilatib+Sugorish",
    description:
      "Suv tejamkor sug'orish tizimi. 1 metrlik lenta, har 30 sm da tomchi chiqaruvchi.",
    interestingFact:
      "Tomchilatib sug'orish texnologiyasini 1959-yilda Isroillik muhandis Simxa Blass ixtiro qilgan. Bu texnologiya suvdan 70% gacha tejash imkonini beradi va cho'l mintaqalarida dehqonchilikni inqilob qilgan.",
  },
];

// ─── Asosiy funksiya ─────────────────────────────────────────────
async function main() {
  const uri = process.env.MONGO_URI || process.env.MONGODB_URI;

  if (!uri) {
    console.error("❌ MONGO_URI yoki MONGODB_URI muhit o'zgaruvchisi topilmadi!");
    console.error("   Masalan:  set MONGO_URI=mongodb+srv://user:pass@cluster.mongodb.net/agrivision");
    process.exit(1);
  }

  try {
    // 1. MongoDB'ga ulanish
    console.log("⏳ MongoDB Atlas'ga ulanilmoqda...");
    await mongoose.connect(uri, { dbName: "agrivision" });
    console.log("✅ MongoDB'ga muvaffaqiyatli ulandi!\n");

    // 2. Product kolleksiyasini tozalash
    const deleteResult = await Product.deleteMany({});
    console.log(`🗑️  Product kolleksiyasi tozalandi: ${deleteResult.deletedCount} ta yozuv o'chirildi.`);

    // 3. Yangi mahsulotlarni qo'shish
    const inserted = await Product.insertMany(products);
    console.log(`📦 ${inserted.length} ta yangi mahsulot qo'shildi:\n`);

    inserted.forEach((p, i) => {
      console.log(`   ${i + 1}. ${p.name} — ${p.category} — ${p.price.toLocaleString()} so'm`);
    });

    console.log("\n✅ Baza muvaffaqiyatli yangilandi!");
  } catch (err) {
    console.error("❌ Xatolik yuz berdi:", err.message);
  } finally {
    await mongoose.disconnect();
    console.log("🔌 MongoDB ulanish yopildi.");
    process.exit(0);
  }
}

main();
