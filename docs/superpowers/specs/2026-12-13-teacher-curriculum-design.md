# O‘qituvchi yuritadigan o‘quv dasturi — dizayn

**Maqsad (buyurtmachi izohi).** Dasturni admin emas, o‘qituvchi kiritadi; modul mavzulari shu asosda shakllanadi.
Talaba dasturni emas, modul ostidagi “Mustaqil topshiriqlar” bo‘limida mavzularni ko‘radi.

**Yondashuvlar.**
1. O‘qituvchi faqat PDF yuklaydi — kam ish, lekin har yangi mavzuga dasturchi kerak. Rad etildi.
2. **Tanlandi:** o‘qituvchi PDFni ham, mavzular ro‘yxatini ham platformada yuritadi; mavzular bazada.

**Kelishilgan.**
- O‘qituvchi: PDF yuklaydi; mavzu qo‘shadi, tahrirlaydi, o‘chiradi (nom UZ/RU, semestr, soat, modul).
- Admin: faqat ko‘radi. Talaba: “O‘quv dasturlari” menyusi, ro‘yxati va PDFlari yopiq (API ham 403).
- Talaba: modulga biriktirilgan mavzular modul ichida; qolganlari klaster modullari ostida, fan va semestr bo‘yicha
  (Hisob — 1-klaster, Dasturlash — 2-klaster). Faqat ko‘rish, javob topshirish yo‘q.
- Boshlang‘ich ro‘yxat: dasturlarning 6-bo‘limidagi 114 ta rasmiy mavzu (Dasturlash 18 + 22, Hisob 42 + 32).

**Men hal qilganlar.** Ruscha nom ixtiyoriy (bo‘sh bo‘lsa o‘zbekchasi ko‘rinadi). Soatlar o‘zbekcha dasturdan olinadi:
Hisobning ruscha nashrida soatlar boshqacha taqsimlangan, jami bir xil. Yangi mavzu semestr oxiriga qo‘shiladi.
O‘qituvchilar fanga biriktirilmagan, har biri ikkala fanni tahrirlaydi.

**Qamrovdan tashqari.** Moduli yo‘q mavzular uchun dars va mashq yaratish; talaba ishini topshirish va baholash.
