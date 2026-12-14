"""Dasturlash, 1st semester, lectures 6-10."""
from math import factorial

from authoring import lesson, module, n, s
from prog_common import NOTATION, ask, code

PRINT = 'Ekranga nima chiqadi?', 'Что будет выведено на экран?'


def fib(k):
    return k if k < 2 else fib(k - 1) + fib(k - 2)


def digits(k):
    return 0 if k == 0 else k % 10 + digits(k // 10)


def rec_calls(k):
    return 1 if k <= 1 else 1 + rec_calls(k // 2)


def grid(rows, cols):
    return [[i * cols + j for j in range(cols)] for i in range(rows)]


def build():
    return module('cpp-arrays-functions-memory', 'dasturlash', 2, 2,
                  'Dasturlash 1: matritsalar, funksiyalar, xotira va satrlar @@ Программирование 1: матрицы, функции, память и строки',
                  ['algorithmic', 'problem_solving'], notation=NOTATION, lessons=[
        lesson(6, 'cpp-arrays-2d', 'Ikki o‘lchovli massivlar @@ Двумерные массивы', [
            'int a[3][4]; — 3 qator va 4 ustunli jadval. a[i][j] da i qator indeksi, j ustun indeksi; ikkalasi ham 0 dan boshlanadi. @@ int a[3][4]; — таблица из 3 строк и 4 столбцов. В a[i][j] индекс i — номер строки, j — номер столбца; оба начинаются с 0.',
            'Elementlar xotirada qatorma-qator joylashadi. int b[2][3] = {1, 2, 3, 4, 5, 6}; yozuvida birinchi qator 1, 2, 3, ikkinchisi 4, 5, 6 bo‘ladi. @@ Элементы хранятся в памяти по строкам. В записи int b[2][3] = {1, 2, 3, 4, 5, 6}; первая строка — 1, 2, 3, вторая — 4, 5, 6.',
            'Jadval odatda ichma-ich ikki sikl bilan aylanib chiqiladi: tashqi sikl qatorlarni, ichki sikl ustunlarni o‘tadi. @@ Таблицу обычно обходят двумя вложенными циклами: внешний идёт по строкам, внутренний — по столбцам.',
            'Kvadrat matritsada asosiy diagonal elementlari i == j, yordamchi diagonal elementlari i + j == n − 1 shartiga mos keladi. @@ В квадратной матрице элементы главной диагонали удовлетворяют i == j, побочной — i + j == n − 1.',
        ], 'int a[2][3] = {{1, 2, 3}, {4, 5, 6}}; bo‘lsa, a[1][2] qancha? @@ Пусть int a[2][3] = {{1, 2, 3}, {4, 5, 6}};. Чему равно a[1][2]?', [
            'a[1] — ikkinchi qator: 4, 5, 6. @@ a[1] — вторая строка: 4, 5, 6.',
            'Uning indeksi 2 bo‘lgan elementi 6. @@ Её элемент с индексом 2 равен 6.',
        ], '6', [
            n(ask(*PRINT, 'int a[3][3] = {{2, 4, 6}, {1, 3, 5}, {7, 8, 9}};\ncout << a[2][0] + a[0][2];'), 13, [
                'a[2][0] = 7, a[0][2] = 6. @@ a[2][0] = 7, a[0][2] = 6.',
                '7 + 6 = 13. @@ 7 + 6 = 13.'],
              'Qator va ustun indekslarini almashtirish. @@ Меняют местами индексы строки и столбца.',
              'Birinchi indeks qatorni bildiradi. @@ Первый индекс — номер строки.', ok=lambda: 7 + 6),
            n(ask(*PRINT, 'int a[3][3] = {{2, 4, 6}, {1, 3, 5}, {7, 8, 9}};\nint s = 0;\nfor (int i = 0; i < 3; i++) s += a[i][i];\ncout << s;'), 14, [
                'Asosiy diagonal: 2, 3, 9. @@ Главная диагональ: 2, 3, 9.',
                'Yig‘indi: 14. @@ Сумма: 14.'],
              'Yordamchi diagonalni qo‘shish. @@ Складывают побочную диагональ.',
              'a[i][i] da qator va ustun raqami bir xil. @@ В a[i][i] номера строки и столбца совпадают.',
              ok=lambda: sum([[2, 4, 6], [1, 3, 5], [7, 8, 9]][i][i] for i in range(3))),
            n(ask(*PRINT, 'int a[3][4];\nfor (int i = 0; i < 3; i++)\n    for (int j = 0; j < 4; j++)\n        a[i][j] = i * 4 + j;\ncout << a[2][1];'), 9, [
                'Qoida: a[i][j] = i · 4 + j. @@ Правило: a[i][j] = i · 4 + j.',
                'a[2][1] = 2 · 4 + 1 = 9. @@ a[2][1] = 2 · 4 + 1 = 9.'],
              'i va j ni almashtirish. @@ Меняют местами i и j.',
              'Formulaga i va j ni qo‘ying. @@ Подставьте i и j в формулу.', ok=lambda: grid(3, 4)[2][1]),
            n(ask(*PRINT, 'int a[4][3];\nfor (int i = 0; i < 4; i++)\n    for (int j = 0; j < 3; j++)\n        a[i][j] = i * 3 + j;\ncout << a[3][2];'), 11, [
                'Qoida: a[i][j] = i · 3 + j. @@ Правило: a[i][j] = i · 3 + j.',
                'a[3][2] = 3 · 3 + 2 = 11. @@ a[3][2] = 3 · 3 + 2 = 11.'],
              'i va j ni almashtirish. @@ Меняют местами i и j.',
              'Formulaga i va j ni qo‘ying. @@ Подставьте i и j в формулу.', ok=lambda: grid(4, 3)[3][2]),
        ]),
        lesson(7, 'cpp-functions', 'Funksiyalar va qayta yuklash @@ Функции и перегрузка', [
            'Funksiya — alohida vazifani bajaradigan nomli kod bloki: qaytariladigan tur, nom, parametrlar va tana. return natijani chaqirilgan joyga qaytaradi; void funksiya qiymat qaytarmaydi. @@ Функция — именованный блок кода с отдельной задачей: тип результата, имя, параметры и тело. return возвращает результат в место вызова; функция void значения не возвращает.',
            'Oddiy parametr argumentning nusxasini oladi (qiymat bo‘yicha), shuning uchun asl o‘zgaruvchi o‘zgarmaydi. int &x havola parametri esa asl o‘zgaruvchini o‘zgartiradi. @@ Обычный параметр получает копию аргумента (по значению), поэтому исходная переменная не меняется. Параметр-ссылка int &x изменяет саму переменную.',
            'Bir xil nomli, ammo parametrlari soni yoki turi bilan farqlanadigan funksiyalar e’lon qilish qayta yuklash deyiladi. Faqat qaytariladigan tur farqi yetarli emas. @@ Объявление функций с одним именем, но разным числом или типом параметров называется перегрузкой. Различия только в типе результата недостаточно.',
            'Funksiya ichida e’lon qilingan lokal o‘zgaruvchi faqat shu funksiyada ko‘rinadi. Funksiya chaqirilishidan oldin e’lon (prototip) yoki to‘liq ta’rif yozilishi kerak. @@ Локальная переменная, объявленная внутри функции, видна только в ней. До вызова функции должно стоять объявление (прототип) или полное определение.',
        ], ask('f(5) qiymati qancha?', 'Чему равно f(5)?', 'int f(int x) { return x * x - 1; }'), [
            'x o‘rniga 5 qo‘yiladi. @@ Вместо x подставляется 5.',
            '5 · 5 − 1 = 24. @@ 5 · 5 − 1 = 24.',
        ], '24', [
            n(ask(*PRINT, 'void add(int x) { x += 10; }\nint main() {\n    int a = 5;\n    add(a);\n    cout << a;\n}'), 5, [
                'x — a ning nusxasi. @@ x — это копия a.',
                'Nusxa o‘zgaradi, a esa 5 bo‘lib qoladi. @@ Меняется копия, а a остаётся равной 5.'],
              'a ni 15 deb o‘ylash. @@ Считают, что a стало 15.',
              'Parametr qanday uzatilganiga qarang. @@ Посмотрите, как передан параметр.', ),
            n(ask(*PRINT, 'void add(int &x) { x += 10; }\nint main() {\n    int a = 5;\n    add(a);\n    cout << a;\n}'), 15, [
                'x — a ning havolasi. @@ x — ссылка на a.',
                'a = 5 + 10 = 15. @@ a = 5 + 10 = 15.'],
              'Havolani nusxa deb o‘ylash. @@ Считают ссылку копией.',
              'Parametrdagi & belgisiga e’tibor bering. @@ Обратите внимание на знак & у параметра.', ),
            n(ask(*PRINT, 'int area(int a) { return a * a; }\nint area(int a, int b) { return a * b; }\nint main() { cout << area(4) + area(2, 7); }'), 30, [
                'area(4) bitta parametrli: 16. area(2, 7) ikki parametrli: 14. @@ area(4) с одним параметром: 16. area(2, 7) с двумя: 14.',
                '16 + 14 = 30. @@ 16 + 14 = 30.'],
              'Ikkala chaqiruvga bitta funksiyani qo‘llash. @@ Применяют одну функцию к обоим вызовам.',
              'Argumentlar soniga qarab funksiya tanlanadi. @@ Функция выбирается по числу аргументов.', ok=lambda: 4 * 4 + 2 * 7),
            n(ask(*PRINT, 'int box(int a) { return a * a * a; }\nint box(int a, int b) { return a * a * b; }\nint main() { cout << box(3) + box(2, 5); }'), 47, [
                'box(3) = 27, box(2, 5) = 2 · 2 · 5 = 20. @@ box(3) = 27, box(2, 5) = 2 · 2 · 5 = 20.',
                '27 + 20 = 47. @@ 27 + 20 = 47.'],
              'Ikkala chaqiruvga bitta funksiyani qo‘llash. @@ Применяют одну функцию к обоим вызовам.',
              'Argumentlar soniga qarab funksiya tanlanadi. @@ Функция выбирается по числу аргументов.', ok=lambda: 3 ** 3 + 2 * 2 * 5),
        ], needs=['cpp-arrays-2d']),
        lesson(8, 'cpp-recursion', 'Rekursiv funksiyalar @@ Рекурсивные функции', [
            'Rekursiv funksiya o‘zini o‘zi chaqiradi. Unda ikki qism bo‘lishi shart: to‘xtash (bazaviy) holati va soddaroq argument bilan rekursiv qadam. @@ Рекурсивная функция вызывает саму себя. В ней обязательны две части: условие остановки (базовый случай) и рекурсивный шаг с более простым аргументом.',
            code('long long fact(int n) {\n    if (n <= 1) return 1;\n    return n * fact(n - 1);\n}'),
            'Chaqiruvlar avval bazaviy holatgacha "pastga" tushadi, keyin natijalar teskari tartibda hisoblanadi. @@ Вызовы сначала спускаются до базового случая, затем результаты вычисляются в обратном порядке.',
            'Bazaviy holat bo‘lmasa yoki argument unga yaqinlashmasa, stek to‘ladi (stack overflow). O‘zingiz yozgan funksiyalarni .h fayliga chiqarib, #include "..." bilan ulaganda foydalanuvchi kutubxonasi hosil bo‘ladi. @@ Если базового случая нет или аргумент к нему не приближается, стек переполняется (stack overflow). Вынеся свои функции в файл .h и подключив их через #include "...", получают пользовательскую библиотеку.',
        ], ask('fact(4) qanday hisoblanadi?', 'Как вычисляется fact(4)?', 'int fact(int n) { return n <= 1 ? 1 : n * fact(n - 1); }'), [
            'fact(4) = 4 · fact(3), fact(3) = 3 · fact(2), fact(2) = 2 · fact(1). @@ fact(4) = 4 · fact(3), fact(3) = 3 · fact(2), fact(2) = 2 · fact(1).',
            'fact(1) = 1, demak natija 4 · 3 · 2 · 1 = 24. @@ fact(1) = 1, значит результат 4 · 3 · 2 · 1 = 24.',
        ], '24', [
            n(ask(*PRINT, 'int fact(int n) {\n    if (n <= 1) return 1;\n    return n * fact(n - 1);\n}\nint main() { cout << fact(5); }'), 120, [
                'fact(5) = 5 · 4 · 3 · 2 · 1. @@ fact(5) = 5 · 4 · 3 · 2 · 1.',
                'Natija: 120. @@ Результат: 120.'],
              'Qo‘shish bilan adashtirish. @@ Путают с суммой.',
              'Rekursiyani bazaviy holatgacha yoyib yozing. @@ Распишите рекурсию до базового случая.', ok=lambda: factorial(5)),
            n(ask(*PRINT, 'int f(int n) {\n    if (n == 0) return 0;\n    return n % 10 + f(n / 10);\n}\nint main() { cout << f(5079); }'), 21, [
                'Har chaqiruv oxirgi raqamni qo‘shadi: 9, 7, 0, 5. @@ Каждый вызов добавляет последнюю цифру: 9, 7, 0, 5.',
                'Yig‘indi: 21. @@ Сумма: 21.'],
              'Raqamlar sonini yozish. @@ Пишут количество цифр.',
              'n % 10 va n / 10 nima berishini eslang. @@ Вспомните, что дают n % 10 и n / 10.', ok=lambda: digits(5079)),
            n(ask(*PRINT, 'int f(int n) {\n    if (n < 2) return n;\n    return f(n - 1) + f(n - 2);\n}\nint main() { cout << f(7); }'), 13, [
                'Qiymatlar: 0, 1, 1, 2, 3, 5, 8, 13. @@ Значения: 0, 1, 1, 2, 3, 5, 8, 13.',
                'f(7) = 13. @@ f(7) = 13.'],
              'Ketma-ketlikni 1 dan boshlab sanash. @@ Начинают счёт последовательности с 1.',
              'Kichik n uchun qiymatlarni ketma-ket hisoblang. @@ Вычисляйте значения по порядку для малых n.', ok=lambda: fib(7)),
            n(ask(*PRINT, 'int f(int n) {\n    if (n < 2) return n;\n    return f(n - 1) + f(n - 2);\n}\nint main() { cout << f(9); }'), 34, [
                'Qiymatlar: 0, 1, 1, 2, 3, 5, 8, 13, 21, 34. @@ Значения: 0, 1, 1, 2, 3, 5, 8, 13, 21, 34.',
                'f(9) = 34. @@ f(9) = 34.'],
              'Ketma-ketlikni 1 dan boshlab sanash. @@ Начинают счёт последовательности с 1.',
              'Kichik n uchun qiymatlarni ketma-ket hisoblang. @@ Вычисляйте значения по порядку для малых n.', ok=lambda: fib(9)),
        ], needs=['cpp-functions']),
        lesson(9, 'cpp-pointers-memory', 'Ko‘rsatkichlar va dinamik xotira @@ Указатели и динамическая память', [
            'Ko‘rsatkich boshqa o‘zgaruvchining xotiradagi manzilini saqlaydi. &x — x ning manzili, *p — p ko‘rsatayotgan joydagi qiymat. int *p = &x; dan keyin *p = 25; x ni o‘zgartiradi. @@ Указатель хранит адрес другой переменной. &x — адрес x, *p — значение по адресу из p. После int *p = &x; присваивание *p = 25; изменяет x.',
            'Massiv nomi birinchi elementga ko‘rsatkich kabi ishlaydi: a[i] va *(a + i) bir xil. p + 1 keyingi elementga o‘tadi, keyingi baytga emas. @@ Имя массива работает как указатель на первый элемент: a[i] и *(a + i) — одно и то же. p + 1 переходит к следующему элементу, а не к следующему байту.',
            'new dinamik xotirada joy ajratadi, delete bo‘shatadi: int *a = new int[n]; ... delete[] a;. Hajm dastur ishlayotgan paytda berilishi mumkin. @@ new выделяет динамическую память, delete освобождает её: int *a = new int[n]; ... delete[] a;. Размер можно задать во время работы программы.',
            'Tipik xatolar: boshlang‘ich qiymatsiz ko‘rsatkich, delete qilinmagan xotira (xotira sizishi) va bo‘shatilgan joyga murojaat. Bo‘sh ko‘rsatkich nullptr bilan belgilanadi. @@ Типичные ошибки: неинициализированный указатель, неосвобождённая память (утечка) и обращение к освобождённой области. Пустой указатель обозначают nullptr.',
        ], ask('x qiymati qancha bo‘ladi?', 'Чему будет равно x?', 'int x = 10;\nint *p = &x;\n*p = *p + 7;'), [
            'p x ning manzilini saqlaydi, *p — x ning o‘zi. @@ p хранит адрес x, *p — это сама x.',
            'x = 10 + 7 = 17. @@ x = 10 + 7 = 17.',
        ], '17', [
            n(ask(*PRINT, 'int a = 4, b = 9;\nint *p = &a;\n*p = 6;\np = &b;\n*p += a;\ncout << b;'), 15, [
                '*p = 6 — a o‘zgaradi: a = 6. @@ *p = 6 меняет a: a = 6.',
                'Keyin p b ga o‘tadi: b = 9 + 6 = 15. @@ Затем p указывает на b: b = 9 + 6 = 15.'],
              'a ni eski qiymatida qoldirish. @@ Оставляют старое значение a.',
              'Har qadamda p qaysi o‘zgaruvchiga qarab turganini yozing. @@ На каждом шаге отмечайте, на какую переменную указывает p.', ok=lambda: 9 + 6),
            n(ask(*PRINT, 'int a[5] = {10, 20, 30, 40, 50};\nint *p = a;\ncout << *(p + 2) + *p;'), 40, [
                '*(p + 2) = a[2] = 30, *p = a[0] = 10. @@ *(p + 2) = a[2] = 30, *p = a[0] = 10.',
                '30 + 10 = 40. @@ 30 + 10 = 40.'],
              '*(p + 2) ni *p + 2 deb o‘qish. @@ Читают *(p + 2) как *p + 2.',
              'Qavs ichida avval manzil suriladi. @@ Сначала в скобках сдвигается адрес.', ok=lambda: 30 + 10),
            n(ask(*PRINT, 'int n = 5;\nint *a = new int[n];\nfor (int i = 0; i < n; i++) a[i] = i * i;\ncout << *(a + 3);\ndelete[] a;'), 9, [
                'a[i] = i · i: 0, 1, 4, 9, 16. @@ a[i] = i · i: 0, 1, 4, 9, 16.',
                '*(a + 3) = a[3] = 9. @@ *(a + 3) = a[3] = 9.'],
              'Uchinchi indeksni 1 dan sanash. @@ Считают индекс с 1.',
              '*(a + i) va a[i] bir xil. @@ *(a + i) и a[i] — одно и то же.', ok=lambda: [i * i for i in range(5)][3]),
            n(ask(*PRINT, 'int n = 6;\nint *a = new int[n];\nfor (int i = 0; i < n; i++) a[i] = 2 * i + 1;\ncout << *(a + 5);\ndelete[] a;'), 11, [
                'a[i] = 2 · i + 1: 1, 3, 5, 7, 9, 11. @@ a[i] = 2 · i + 1: 1, 3, 5, 7, 9, 11.',
                '*(a + 5) = a[5] = 11. @@ *(a + 5) = a[5] = 11.'],
              'Indeksni 1 dan sanash. @@ Считают индекс с 1.',
              '*(a + i) va a[i] bir xil. @@ *(a + i) и a[i] — одно и то же.', ok=lambda: [2 * i + 1 for i in range(6)][5]),
        ], needs=['cpp-recursion']),
        lesson(10, 'cpp-c-strings', 'char turidagi satrlar @@ Строки типа char', [
            'Belgi xotirada kod sifatida saqlanadi (ASCII): \'A\' — 65, \'a\' — 97, \'0\' — 48. char bilan butun son amallarini bajarish mumkin. @@ Символ хранится как код (ASCII): \'A\' — 65, \'a\' — 97, \'0\' — 48. С char можно выполнять целочисленные операции.',
            'C-satr — oxiri \'\\0\' bilan belgilangan char massivi. char s[] = "olma"; 5 bayt egallaydi: 4 harf va \'\\0\'. @@ C-строка — массив char, конец которого отмечен \'\\0\'. char s[] = "olma"; занимает 5 байт: 4 буквы и \'\\0\'.',
            '<cstring> funksiyalari: strlen — uzunlik (\'\\0\' hisobga olinmaydi), strcpy — nusxalash, strcat — ulash, strcmp — taqqoslash (teng bo‘lsa 0 qaytaradi). @@ Функции <cstring>: strlen — длина (без \'\\0\'), strcpy — копирование, strcat — присоединение, strcmp — сравнение (для равных строк возвращает 0).',
            'Satrlarni == bilan taqqoslash manzillarni solishtiradi, matnni emas. Satr belgilarini \'\\0\' gacha sikl bilan aylanib chiqish mumkin. @@ Сравнение строк через == сравнивает адреса, а не текст. Символы строки можно обойти циклом до \'\\0\'.',
        ], ask('strlen(s) qancha?', 'Чему равно strlen(s)?', 'char s[] = "kitob";'), [
            'Harflar: k, i, t, o, b. @@ Буквы: k, i, t, o, b.',
            '\'\\0\' hisoblanmaydi, uzunlik 5. @@ \'\\0\' не считается, длина равна 5.',
        ], '5', [
            n(ask(*PRINT, 'char s[] = "universitet";\ncout << strlen(s);'), 11, [
                'Harflarni sanang: u-n-i-v-e-r-s-i-t-e-t. @@ Посчитайте буквы: u-n-i-v-e-r-s-i-t-e-t.',
                'Uzunlik 11. @@ Длина равна 11.'],
              '\'\\0\' ni ham sanash. @@ Учитывают и \'\\0\'.',
              'strlen oxirgi nol belgini sanamaydi. @@ strlen не считает завершающий нулевой символ.', ok=lambda: len('universitet')),
            n(ask(*PRINT, "char c = 'A';\ncout << (int)(c + 3);"), 68, [
                "'A' kodi 65. @@ Код 'A' равен 65.",
                '65 + 3 = 68. @@ 65 + 3 = 68.'],
              'Harfni chiqaradi deb o‘ylash. @@ Думают, что выведется буква.',
              '(int) natijani son sifatida chiqaradi. @@ (int) выводит результат числом.', ok=lambda: ord('A') + 3),
            n(ask(*PRINT, 'char s[] = "banana";\nint c = 0;\nfor (int i = 0; s[i] != \'\\0\'; i++)\n    if (s[i] == \'a\') c++;\ncout << c;'), 3, [
                'Satr belgilari: b, a, n, a, n, a. @@ Символы строки: b, a, n, a, n, a.',
                '\'a\' 3 marta uchraydi. @@ \'a\' встречается 3 раза.'],
              'Barcha harflarni sanash. @@ Считают все буквы.',
              'c faqat shart rost bo‘lganda oshadi. @@ c растёт только при истинном условии.', ok=lambda: 'banana'.count('a')),
            n(ask(*PRINT, 'char s[] = "informatika";\nint c = 0;\nfor (int i = 0; s[i] != \'\\0\'; i++)\n    if (s[i] == \'a\') c++;\ncout << c;'), 2, [
                'Satr belgilari: i, n, f, o, r, m, a, t, i, k, a. @@ Символы строки: i, n, f, o, r, m, a, t, i, k, a.',
                '\'a\' 2 marta uchraydi. @@ \'a\' встречается 2 раза.'],
              'Barcha harflarni sanash. @@ Считают все буквы.',
              'c faqat shart rost bo‘lganda oshadi. @@ c растёт только при истинном условии.', ok=lambda: 'informatika'.count('a')),
        ], needs=['cpp-pointers-memory']),
    ])
