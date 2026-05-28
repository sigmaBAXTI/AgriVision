# Product Image Fetch Pipeline

Apple leaf disease detection backend uchun qarang: [backend/README.md](backend/README.md) va [backend/API_EXAMPLES.md](backend/API_EXAMPLES.md).

Marketplace mahsulotlari uchun rasm URL larini avtomatik to'ldirish skripti qo'shildi.

## Tezkor ishga tushirish (6 qadam)

1. `mobile` papkaga kiring:
   - `cd mobile`
2. (Ixtiyoriy) API kalitlar bo'lsa root `.env` faylga yozing:
   - `UNSPLASH_API_KEY=...`
   - `PEXELS_API_KEY=...`
3. Default Wikimedia provider bilan skriptni ishga tushiring:
   - `npm run fetch:images`
4. Natija faylini tekshiring:
   - `data/products.withImages.json`
5. Agar original datasetni update qilmoqchi bo'lsangiz (`backup` yaratiladi):
   - `node ../scripts/fetchProductImages.js --in ../dataset/agrivision_mock_data/agrivision_mock_data.json --overwrite --provider wikimedia`
6. Mobile appda marketplace kartalari `image_url`ni ishlatadi, bo'sh/yaroqsiz bo'lsa local fallback rasm ko'rsatiladi.

## Providerlar

- Default: `wikimedia` (API, scraping yo'q)
- Optional: `unsplash` yoki `pexels` (`.env` API key kerak)
- `--provider auto` ishlatsa: avval Unsplash, keyin Pexels, bo'lmasa Wikimedia

## Foydali flaglar

- `--in <path>`: input fayl (`.csv` yoki `.json`)
- `--out <path>`: output fayl (`.json` yoki `.csv`)
- `--overwrite`: input faylni update qiladi va `.bak.<timestamp>` backup yaratadi
- `--size 300|600`: thumbnail o'lchami
- `--rate-ms 1000`: rate limit
- `--retries 3`: retry soni
