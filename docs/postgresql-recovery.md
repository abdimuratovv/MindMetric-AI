# PostgreSQL zaxirasi va mindmetric-db tiklash yo‘riqnomasi

## Tekshiruv natijasi (2026-10-28)

- Repozitoriyda PostgreSQL eksporti va oldindan tayyorlangan backup/restore skripti topilmadi. `backend/db.sqlite3` mahalliy SQLite bazasi mavjud, lekin bu `mindmetric-db` zaxirasi emas; uni PostgreSQL arxivi sifatida ishlatmang.
- Sessiyada `DATABASE_URL`, Render boshqaruv ulanishi va `pg_dump`/`pg_restore` mavjud emas. Shu sabab real PostgreSQL eksporti yaratilgani, Render’dagi eksportlar mavjudligi yoki baza qayta yoqilgani tasdiqlanmagan.
- Django `dj-database-url` va `psycopg[binary]` ishlatadi; ular requirements ichida bor. PostgreSQL ulanishida TLS talab qilinadi. Render’da `DATABASE_URL` yo‘q bo‘lsa endi SQLite’ga yashirin o‘tish o‘rniga ishga tushish to‘xtaydi. Mahalliy SQLite rejimi saqlanadi.
- `render.yaml` faqat backend/frontend servislarini boshqaradi; `mindmetric-db` deklaratsiyasi yo‘q. `DATABASE_URL` qiymati `sync: false` bilan Dashboard’da beriladi. Tiklash paytida yangi Blueprint bazasini tasodifan yaratish kerak emas.
- Backend build migratsiya, `seed_assessment_content` va `recompute_overall_scores` bajaradi. Bo‘sh bazaga tiklash **birinchi build/deploy’dan oldin** bajarilishi kerak. Frontend `/api/*` so‘rovlarini `mindmetric-backend-48ad.onrender.com` ga yuboradi; servis manzili o‘zgarsa rewrite va `DJANGO_ALLOWED_HOSTS`ni ham yangilang.

## 1. To‘xtatilgan bazani tekshirish

Render Dashboard → `mindmetric-db` → Info/Events/Recovery:

1. Avval holat va to‘xtatilish sababini tekshiring. Bazani o‘chirmang, qayta yaratmang. Backend auto-deploy va barcha yozuvchi jarayonlarni vaqtincha to‘xtating.
2. Disk to‘lgan bo‘lsa, Info → **Resume Database**, keyin darhol saqlash hajmini oshiring. Render bu holatda qaytadan to‘xtatishi mumkin. Hajm oshirish va pullik tarif xarajatlari Dashboard’da tekshiriladi.
3. Free baza muddati tugagan bo‘lsa: Render hujjatiga ko‘ra 30 kundan so‘ng ulanish yopiladi; keyingi 14 kun ichida pullik tarifga o‘tkazish orqali saqlab qolish mumkin. Bu muddatdan keyin ma’lumotlar o‘chiriladi. Tarifni o‘zgartirishni hisob egasi bajaradi.
4. Boshqa sabab bo‘lsa Events ko‘rsatmasiga amal qiling yoki Render Support bilan bog‘laning. To‘xtatilgan/ulanishi yopiq bazadan `pg_dump` eksport qila olmaydi.
5. Recovery’da mavjud eksport/PITR oynasini tekshiring. Free tarifida boshqariladigan backup/PITR yo‘q. Pullik bazada mavjud PITR yangi bazaga tiklaydi; yangi tarif eski tarixni qayta yaratmaydi. Manba o‘chirilgan va tashqi backup ham bo‘lmasa skript yo‘qolgan ma’lumotlarni qaytara olmaydi.

Manbalar: [Render Free cheklovlari](https://render.com/docs/free), [disk va ulanish](https://render.com/docs/postgresql-creating-connecting), [backup va recovery](https://render.com/docs/postgresql-backups).

## 2. Vositalar va maxfiy sozlamalar

Buyruqlarni repozitoriy ildizidan bajaring. Python 3.11+ va backend requirements kerak:

```powershell
python -m pip install -r backend/requirements.txt
pg_dump --version
pg_restore --version
```

Windows’da mavjud virtual muhit bilan `python` o‘rniga `backend/venv/Scripts/python.exe` ishlatilishi mumkin. `psycopg[binary]` paketida `pg_dump` va `pg_restore` CLI yo‘q: PostgreSQL client tools alohida o‘rnatilib PATH’ga qo‘shiladi. Eng xavfsiz moslik uchun manba, mijoz va nishon PostgreSQL major versiyalarini bir xil tanlang. Eski `pg_dump` yangi serverni eksport qilmaydi; yangi arxivni eski `pg_restore` o‘qimasligi mumkin. Eski serverga tiklash kafolatlanmaydi.

`DATABASE_URL` jarayon muhitiga mavjud sirlar boshqaruvi orqali berilgan bo‘lishi kerak. Skript hisob ma’lumotlarini so‘ramaydi, `.env` faylini avtomatik o‘qimaydi, URL’ni argument sifatida qabul qilmaydi va konsolga chiqarmaydi. Sirni chatga, kodga, shell tarixiga yoki hujjatga yozmang. Ushbu misollarda URL ataylab berilmagan.

- Tashqi kompyuterdan Render **external URL** va ruxsat etilgan IP kerak; Render’dagi bir region/workspace servisida **internal URL** ishlatiladi.
- TLS kamida `require`; sertifikat va hostname tekshiruvini sozlasangiz `verify-full` ishlating. `disable/prefer/allow` rad etiladi. Django ham `ssl_require=True` bilan ishlaydi.
- Skript PostgreSQL yordamchi jarayonlariga ulanish parametrlarini faqat vaqtinchalik muhit orqali uzatadi, jumladan `PGPASSWORD`. Ishonchli, ajratilgan kompyuterda ishlating: tizim administratori/debugger jarayon muhitini o‘qishi mumkin. Sirli vaqtinchalik fayl yaratilmaydi. PostgreSQL xatolari ma’lumot/sir chiqarishi mumkinligi sabab tafsilotlari yashiriladi.

## 3. Eksport

`DATABASE_URL` manba bazaga ishora qilayotgan muhitda:

```powershell
New-Item -ItemType Directory -Path backups
python backend/scripts/postgres_backup.py backup backups/mindmetric-before-recovery.dump
```

Papka oldindan mavjud bo‘lsa `New-Item`ni takrorlamang. Natija: custom-format `.dump` va uning `.dump.sha256` fayli. Mavjud fayl yoki checksum ustiga yozilmaydi. Xatoda shu urinish yaratgan fayllar tozalanadi; muvaffaqiyatda arxivning mundarijasi `pg_restore --list` orqali tekshiriladi. Bu hali to‘liq tiklash sinovi emas. `pg_dump` izchil snapshot oladi; keyingi yozuvlar eksportga kirmaydi. Ko‘chirishda manba yozuvlarini to‘xtating va yakuniy eksportni oling.

Arxivdagi shaxsiy ma’lumotlar **shifrlanmagan**. Unix’da fayl 0600 bilan yaratiladi; Windows’da papkaning NTFS ACL ruxsatlarini faqat operatorga cheklang. Shifrlangan saqlash joyi, diskdan tashqari ikkinchi nusxa va retention siyosatidan foydalaning. Render free web servisining vaqtinchalik diskida yagona nusxani saqlamang. `.gitignore` backup papkasi/arxivlarni chiqarib tashlaydi; bu shifrlash o‘rnini bosmaydi.

## 4. Bo‘sh bazaga tiklash va sinov

1. Manba bazani saqlang. Xuddi shu PostgreSQL major versiyasidagi **yangi, bo‘sh**, TLS’li sinov yoki almashtiruvchi baza tayyorlang. Uning host/baza nomini Dashboard’da tekshiring. Production URL’ni sinov uchun ishlatmang.
2. `DATABASE_URL`ni shu **nishon** bazaga mavjud sirlar boshqaruvida almashtiring. Barcha yozuvchi servislar va auto-deploy to‘xtagan bo‘lsin. `migrate`/seed hali bajarilmagan bo‘lishi kerak.
3. `.dump` va `.dump.sha256` birga bo‘lsin. Faqat o‘zingiz ishonadigan arxivni tiklang: arxiv SQL kodi bajaradi, checksum esa haqiqiylik imzosi emas.
4. Quyidagi `NISHON_BAZA_NOMI`ni Dashboard’dagi aniq database name bilan almashtiring; URL yoki parol bilan emas:

```powershell
python backend/scripts/postgres_backup.py restore backups/mindmetric-before-recovery.dump --confirm-target NISHON_BAZA_NOMI
```

Himoyalar: majburiy baza nomi tasdig‘i; SHA-256 va custom-format tekshiruvi; foydalanuvchi jadvallari, sequence/view, funksiyalar, turlar, qo‘shimcha sxemalar va extension bor bazani rad etish; parallel skript tiklashlari uchun advisory lock; `postgres/template*` bazalarini rad etish. `--clean`, `DROP DATABASE`, `--create` yoki force rejimi yo‘q. `pg_restore --single-transaction --exit-on-error --no-owner --no-privileges` xatoda tranzaksiyani qaytaradi; ownership va grantlar nishon operatoriga moslab boshqariladi.

Advisory lock boshqa ilova yozuvlarini bloklamaydi. Bo‘shlik tekshiruvi bilan tiklash o‘rtasida migratsiya/yozuv bo‘lmasligi uchun nishon servislarini to‘xtatish shart. Katta arxivlar uchun bitta tranzaksiya server lock resurslariga sig‘ishi kerak. Majburiy o‘chirish yoki tarmoq uzilishida yakuniy holatni tekshiring; qayta urinish bo‘sh bo‘lmagan bazani rad etadi. Band nishonni bo‘shatishga urinmang: boshqa yangi baza tanlang.

Tiklashdan keyin, nishon URL muhitda qolgan holda:

```powershell
python backend/manage.py check
python backend/manage.py showmigrations --plan
python backend/manage.py migrate --check
```

`migrate --check` kutilayotgan migratsiyalar borligi uchun xato bersa, avval `showmigrations --plan`ni ko‘rib chiqing, keyin yangi nishonda `python backend/manage.py migrate --noinput` bajaring. `seed_assessment_content` va `recompute_overall_scores` faqat joriy deploy jarayoni talab qilsa, tekshirilgan tiklashdan so‘ng bajariladi. Foydalanuvchi, baholash va natija sonlarini manba bilan solishtiring, login va bitta API so‘rovini tekshiring. Sinovdan o‘tgan arxiv/checksum juftligini xavfsiz joyda saqlang.

## 5. Render’ga qayta ulash

Avval `mindmetric-db` qayta yoqilib asl ma’lumotlari saqlangan bo‘lsa, unga restore qilmang — eksport oling va shu bazaga qayta ulang. Almashtiruvchi baza ishlatilsa, tiklash va tekshiruv tugagach backend Dashboard → Environment’da `DATABASE_URL`ni nishonning internal URL’iga almashtiring. Region/workspace mosligini tekshiring.

`DJANGO_DEBUG=0`, haqiqiy `DJANGO_SECRET_KEY`, backend hostname uchun `DJANGO_ALLOWED_HOSTS`, frontend origin uchun `CORS_ALLOWED_ORIGINS`ni tekshiring. URL’ni Git’ga kiritmang. So‘ng backend deploy’ni ishga tushiring, migratsiya/build loglari va API’ni tekshiring; barcha yozuvchilar faqat yangi bazaga ulanganidan so‘ng trafikni qaytaring. Eski bazani tekshiruv tugaguncha saqlang. Yangi bazaga yozuvlar boshlanganidan keyin eski URL’ga qaytish yangi ma’lumotlarni yo‘qotishi mumkin; bunday rollback alohida ma’lumotlarni muvofiqlashtirishni talab qiladi.

Skript himoyalarini jonli bazasiz tekshirish:

```powershell
python -m unittest discover -s backend/scripts/tests -v
```

Haqiqiy eksport/tiklash sinovi faqat mavjud `DATABASE_URL`, PostgreSQL client tools va ajratilgan bo‘sh nishon bilan tasdiqlanadi.
