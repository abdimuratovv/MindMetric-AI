# “O‘quv dasturlari” bo‘limi — ish rejasi

**Spec:** docs/superpowers/specs/2026-12-13-curriculum-page-design.md. **Ijro:** shu sessiyada, ketma-ket.

**Global cheklovlar:** PDF va ismlar git’ga kirmaydi; barcha endpointlar login talab qiladi; yozish faqat admin.

**Review focus:** (1) login’siz PDF so‘rovi → 401; (2) talaba yuklamoqchi → 403; (3) PDF bo‘lmagan yoki katta fayl → 400;
(4) katalogda yo‘q kalit → 404; (5) e’lon qilinmagan modul mavzu yonida ko‘rinmaydi.

1. **Fayllar** — `curriculum_files/` (gitignore): `<fan>-dasturi-<til>.pdf`, `<fan>-<semestr>-<NN>.pdf`.
   Skanlar 90° buriladi, ikkita Word fayl PDF bo‘ladi. Dasturlash 12/13 rasmiy dastur tartibida.
2. **Backend** `apps/curriculum`: `catalogue.py` (`SUBJECTS`, `FILE_KEYS`), `CurriculumFile(key, data, size, updated_at)`,
   `store_file(key, data)`, `GET /api/curriculum/`, `GET|PUT /api/curriculum/files/<key>/`,
   `manage.py import_curriculum_files <papka>`; testlar.
3. **Frontend** `pages/Curriculum/`: sahifa, matnlar, uslub; AppShell menyusida uch rol uchun ham.
4. **Tekshirish:** testlar, build, brauzer (UZ/RU, mobil, talaba/admin).
