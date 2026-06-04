# AgriVision

AgriVision — Apple barg kasalliklarini aniqlash va marketplace uchun mahsulot rasmlarini boshqarish bo'yicha yordamchi asboblar to'plami.

Bu repo quyidagi komponentlarni o'z ichiga oladi:

- `backend/` — model inference, REST API va yordamchi skriptlar (Apple disease detection bilan bog'liq).
- `mobile/` — React Native mobil ilova (marketplace kartalar va rasmlarni ko'rsatish).
- `scripts/` — mahsulot rasm fetch qilish va seed skriptlari.
- `models/` va `models_archive/` — model fayllari (e'tibor: katta fayllar uchun Git LFS tavsiya etiladi).

## Tezkor boshlash

1. Loyihani klonlang:

```bash
git clone https://github.com/sigmaBAXTI/AgriVision.git
cd AgriVision
```

2. Python virtual muhitni yaratish va backend talablari o'rnatish:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

3. Mobile qism uchun (agar ishlatmoqchi bo'lsangiz):

```bash
cd mobile
npm install
```

4. Mahsulot rasm fetch qilish (default Wikimedia):

```bash
cd scripts
node fetchProductImages.js --in ../dataset/agrivision_mock_data/agrivision_mock_data.json --out ../data/products.withImages.json
```

5. Backend serverni ishga tushirish (mahalliy):

```bash
cd backend
uvicorn main:app --reload
```

## Model fayllari va Git LFS

Bu repoda PyTorch/Keras model fayllari bor (`*.pt`, `*.pth`, `*.keras`). GitHub 50 MB cheklovi sababli katta fayllarni saqlash uchun `git lfs` ishlatishingizni tavsiya qilamiz:

```bash
git lfs install
git lfs track "*.pt" "*.pth" "*.keras"
git add .gitattributes
git commit -m "Track model files with Git LFS"
```

Agar model fayllarini repoga qo'shishni xohlamasangiz, `models/` papkasini `.gitignore` ga qo'shing.

## Loyihaning tuzilmasi (asosiy fayllar)

- `backend/README.md` — backend uchun batafsil hujjat va API misollari.
- `scripts/fetchProductImages.js` — marketplace mahsulotlari uchun rasm URL larini to'ldirish.
- `dataset/` — trening va sinov uchun namunaviy datasetlar.

## Testlar

Python testlarini backend papkada ishga tushiring:

```bash
cd backend
pytest -q
```

JavaScript testlari (agar mavjud bo'lsa):

```bash
cd mobile
npm test
```

## Hissangiz qo'shish (Contributing)

1. Fork qiling va yangi branch yarating: `git checkout -b feat/your-change`
2. O'zgartirishlarni commit qiling: `git commit -m "Describe your change"`
3. Pull request yuboring.

Iltimos, katta model fayllarini PR ga qo'shmaslikka harakat qiling — ularga `git lfs` orqali alohida yo'l bilan ishlang.

## Mualliflik va litsenziya

Loyiha muallifi: sigmaBAXTI
Litsenziya: kerak bo'lsa `LICENSE` faylini qo'shing (masalan MIT).

---

Qo'shimcha qilishni xohlasangiz yoki READMEni o'zgartirishni istasangiz, ayting — men kerakli bo'limlarni kengaytirib beraman.
