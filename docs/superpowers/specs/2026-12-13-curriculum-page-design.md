# “O‘quv dasturlari” bo‘limi — dizayn

**Maqsad.** Hakam platformadagi ta’lim universitet tasdiqlagan o‘quv dasturlariga tayanganini amalda ko‘radi.

**Kelishilgan:** bo‘lim ham, fayllar ham faqat login qilganlarga ko‘rinadi (talaba, o‘qituvchi, admin). UZ/RU.

**Tarkib.** Har fan (Dasturlash 1, 2; Hisob 1, 2): kod, kredit, soatlar, kafedra, tasdiqlash bayoni, asl hujjat
(muhrli skan), semestr bo‘yicha rasmiy ma’ruza mavzulari, har birida soat, ma’ruza PDF, mos platforma moduli.

**Yondashuvlar.**
1. PDF’larni frontend yoki backend kodiga qo‘shish — repozitoriy ochiq, fayllar login’siz ko‘rinib qolardi. Rad etildi.
2. PDF’larni modul (darslik) matniga aylantirish — formulalar buziladi, mavjud modullar versiyalangan. Rad etildi.
3. **Tanlandi:** PDF baytlari bazada (`support` skrinshotlari kabi), berish har so‘rovda login tekshiruvi bilan,
   yuklash faqat adminda. Kodda faqat mavzular katalogi.

**Cheklovlar.**
- Shaxs ismlari va PDF’lar repozitoriyga kirmaydi; ismlar asl hujjatning o‘zida ko‘rinadi.
- Faqat haqiqiy moslik ko‘rsatiladi; qisman bo‘lsa “qisman” deb yoziladi. “Hammasi shu dastur asosida” deyilmaydi.
- Fayli yo‘q mavzu “material hali yuklanmagan” deb belgilanadi.
- Mavjud testlar va modullar o‘zgarmaydi.
