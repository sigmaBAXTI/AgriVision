const fs = require('fs');

const NEW_MOCK_NEWS = `const MOCK_NEWS = [
    {
        id: '1',
        title: "Buxoroda issiqqa chidamli shirin tarvuz navi yaratildi",
        category: "INNOVATSIYA",
        image: "https://images.unsplash.com/photo-1587049352847-8d4c0b463205?auto=format&fit=crop&q=80&w=600",
        date: "12.05.2026",
        source: "Kun.uz",
        source_url: "https://kun.uz",
        content: "Buxoro viloyatidagi qishloq xo'jaligi institutida hududning iqlimiga chidamli, suvsizlikka bardosh beradigan hamda tez yetiladigan yangi tarvuz navi yaratildi. Mutaxassislarning fikricha, bu nav hosildorlikni kamida 20 foizga oshiradi."
    },
    {
        id: '2',
        title: "Mineral o'g'itlar bozorida narxlar pasayishi boshlandi",
        category: "BOZOR NARXLARI",
        image: "https://images.unsplash.com/photo-1592982537447-7440770cbfc9?auto=format&fit=crop&q=80&w=600",
        date: "09.05.2026",
        source: "Daryo.uz",
        source_url: "https://daryo.uz",
        content: "Hukumat hamda mahalliy ishlab chiqaruvchilar sa'y-harakati bilan bu yilgi mavsum uchun bozorlarda mineral o'g'itlar narxi o'rtacha 15 foiz arzonlashgani kuzatilmoqda. Fermerlar uchun bu ajoyib yangilik."
    },
    {
        id: '3',
        title: "Issiqxonalarni modernizatsiya qilish bo'yicha imtiyozli kreditlar",
        category: "MOLIYA",
        image: "https://images.unsplash.com/photo-1585421514738-01798e348b17?auto=format&fit=crop&q=80&w=600",
        date: "08.05.2026",
        source: "Gazeta.uz",
        source_url: "https://gazeta.uz",
        content: "Davlat dasturiga muvofiq, fermer va dehqon xo'jaliklariga o'z issiqxonalarini zamonaviy tomchilatib sug'orish va isitish tizimlari bilan jihozlashlari uchun 3 yillik imtiyozli kreditlar taqdim etiladi."
    }
];`;

let content = fs.readFileSync('mobile/src/screens/HomeScreen.js', 'utf8');

// Replace the existing MOCK_NEWS array
content = content.replace(/const MOCK_NEWS = \[([\s\S]*?)\];/g, NEW_MOCK_NEWS);

fs.writeFileSync('mobile/src/screens/HomeScreen.js', content);
