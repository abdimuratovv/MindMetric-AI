# O‘qituvchi yuritadigan o‘quv dasturi — ish rejasi

**Spec:** docs/superpowers/specs/2026-12-13-teacher-curriculum-design.md. **Ijro:** shu sessiyada, ketma-ket.

**Global cheklovlar:** faqat UZ/RU; PDF va ismlar git’ga kirmaydi; yozish faqat o‘qituvchida.

**Review focus:** (1) talaba PDF havolasini to‘g‘ridan-to‘g‘ri ochsa → 403; (2) admin yozmoqchi → 403;
(3) biriktirilgan modul e’londan olinsa → mavzu yo‘qolmaydi, klaster ro‘yxatiga o‘tadi;
(4) ruscha nomi yo‘q mavzu → o‘zbekcha nomi; (5) bo‘sh nom, noto‘g‘ri soat/semestr/modul → tushunarli 400.

1. **Backend** `apps/curriculum`: `IndependentTopic(subject, semester, position, title_uz, title_ru, hours, module_key)`,
   `official_topics.OFFICIAL_TOPICS`, migratsiyalar 0002 (jadval) va 0003 (boshlang‘ich ro‘yxat).
   `GET /api/curriculum/` → `{subjects, modules}` (xodimlar), `GET|PUT files/<key>/` (xodim | o‘qituvchi),
   `POST topics/`, `PATCH|DELETE topics/<id>/` (o‘qituvchi), `GET independent/` (talaba). Testlar `tests.py`da.
2. **O‘qituvchi oynasi** `pages/Curriculum/TopicEditor.jsx`; `CurriculumPage` faqat xodimlar uchun.
3. **Talaba bo‘limi** `pages/Development/IndependentTopics.jsx` — modul ichida va klaster katalogi ostida.
4. **Tekshirish:** testlar, build, brauzer (o‘qituvchi/admin/talaba, UZ/RU, mobil).
