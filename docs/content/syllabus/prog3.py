"""Dasturlash, 1st semester, lectures 11-15."""
from authoring import lesson, module, n, s
from prog_common import NOTATION, ask, code

PRINT = 'Ekranga nima chiqadi?', 'Что будет выведено на экран?'


def bubble(values, passes):
    a = list(values)
    for p in range(passes):
        for j in range(len(a) - 1 - p):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a


def selection(values, passes):
    a = list(values)
    for i in range(passes):
        k = min(range(i, len(a)), key=a.__getitem__)
        a[i], a[k] = a[k], a[i]
    return a


def swaps(values):
    """Adjacent swaps made by bubble sort: the number of inversions."""
    return sum(x > y for i, x in enumerate(values) for y in values[i + 1:])


def build():
    return module('cpp-strings-files-oop', 'dasturlash', 2, 3,
                  'Dasturlash 1: satrlar, fayllar, saralash va OYD @@ Программирование 1: строки, файлы, сортировка и ООП',
                  ['algorithmic', 'problem_solving'], notation=NOTATION, lessons=[
        lesson(11, 'cpp-std-string', 'string turidagi satrlar @@ Строки типа string', [
            'string — <string> kutubxonasidagi satr sinfi. U hajmini o‘zi boshqaradi: s = a + b satrlarni ulaydi, == ularning matnini taqqoslaydi. @@ string — класс строк из <string>. Он сам управляет размером: s = a + b соединяет строки, == сравнивает их текст.',
            's.length() belgilar (baytlar) sonini, s[i] esa i-indeksdagi belgini beradi; indekslar 0 dan boshlanadi. @@ s.length() даёт число символов (байтов), а s[i] — символ с индексом i; индексы начинаются с 0.',
            's.substr(p, k) — p indeksdan boshlab k ta belgi. s.find(x) x ning birinchi indeksini qaytaradi, topilmasa string::npos. @@ s.substr(p, k) — k символов, начиная с индекса p. s.find(x) возвращает первый индекс x, а если его нет — string::npos.',
            'cin >> s birinchi bo‘sh joygacha o‘qiydi, getline(cin, s) esa butun qatorni o‘qiydi. @@ cin >> s читает до первого пробела, а getline(cin, s) — всю строку.',
        ], ask('s.substr(1, 3) nimani beradi?', 'Что даст s.substr(1, 3)?', 'string s = "dastur";'), [
            'Indekslar: d(0), a(1), s(2), t(3), u(4), r(5). @@ Индексы: d(0), a(1), s(2), t(3), u(4), r(5).',
            '1-indeksdan 3 ta belgi: "ast". @@ 3 символа с индекса 1: "ast".',
        ], 'ast', [
            n(ask(*PRINT, 'string a = "olma", b = "zor";\nstring c = a + b;\ncout << c.length();'), 7, [
                'c = "olmazor". @@ c = "olmazor".', 'Uzunligi 4 + 3 = 7. @@ Длина 4 + 3 = 7.'],
              'Faqat bitta satr uzunligini yozish. @@ Берут длину только одной строки.',
              '+ satrlarni ulaydi. @@ + соединяет строки.', ok=lambda: len('olma' + 'zor')),
            s(ask(*PRINT, 'string s = "kompyuter";\ncout << s.substr(3, 4);'), [
                ('pyut', '3-indeksdan 4 ta belgi olingan. @@ Взяты 4 символа с индекса 3.'),
                ('mpyu', 'Bu 2-indeksdan boshlanadi. @@ Это начинается с индекса 2.'),
                ('pyuter', 'Bunda 4 ta emas, qolgan hamma belgi olingan. @@ Здесь взяты все оставшиеся символы, а не 4.'),
            ], ['Indekslar: k(0), o(1), m(2), p(3). @@ Индексы: k(0), o(1), m(2), p(3).',
                '3-indeksdan 4 ta belgi: pyut. @@ 4 символа с индекса 3: pyut.'],
              'Indeksni 1 dan sanash yoki ikkinchi sonni oxirgi indeks deb olish. @@ Считают с 1 или принимают второе число за конечный индекс.',
              'Ikkinchi argument — belgilar soni. @@ Второй аргумент — число символов.',
              ok=lambda: 'kompyuter'[3:3 + 4]),
            n(ask(*PRINT, 'string s = "programma";\ncout << s.find(\'r\') + s.length();'), 10, [
                "Birinchi 'r' indeksi 1, uzunlik 9. @@ Индекс первой 'r' равен 1, длина 9.",
                '1 + 9 = 10. @@ 1 + 9 = 10.'],
              "Oxirgi 'r' indeksini olish. @@ Берут индекс последней 'r'.",
              'find birinchi uchragan joyni beradi. @@ find даёт первое вхождение.', ok=lambda: 'programma'.find('r') + len('programma')),
            n(ask(*PRINT, 'string s = "algoritm";\ncout << s.find(\'i\') + s.length();'), 13, [
                "'i' indeksi 5, uzunlik 8. @@ Индекс 'i' равен 5, длина 8.",
                '5 + 8 = 13. @@ 5 + 8 = 13.'],
              'Indeksni 1 dan sanash. @@ Считают индекс с 1.',
              'find indeksni 0 dan hisoblaydi. @@ find считает индекс с 0.', ok=lambda: 'algoritm'.find('i') + len('algoritm')),
        ]),
        lesson(12, 'cpp-files', 'Fayllar va oqimlar @@ Файлы и потоки', [
            'Fayllar bilan ishlash uchun <fstream> ulanadi: ofstream yozadi, ifstream o‘qiydi, fstream ikkalasini ham bajaradi. @@ Для работы с файлами подключают <fstream>: ofstream пишет, ifstream читает, fstream делает и то и другое.',
            'ofstream f("a.txt"); faylni yangidan yaratadi va eski mazmunini o‘chiradi. ios::app rejimida ma’lumot fayl oxiriga qo‘shiladi. @@ ofstream f("a.txt"); создаёт файл заново и стирает старое содержимое. В режиме ios::app данные дописываются в конец файла.',
            'Ochilganini if (!f) yoki f.is_open() bilan tekshiring va oxirida f.close() chaqiring. @@ Проверяйте открытие через if (!f) или f.is_open(), а в конце вызывайте f.close().',
            'f >> x bo‘sh joygacha bo‘lgan qiymatni, getline(f, s) butun qatorni o‘qiydi. while (f >> x) fayl tugaguncha o‘qiydi. @@ f >> x читает значение до пробела, getline(f, s) — всю строку. while (f >> x) читает до конца файла.',
        ], ask('a.txt ichida 2 5 8 yozilgan. s qancha bo‘ladi?', 'В a.txt записано 2 5 8. Чему будет равно s?', 'ifstream f("a.txt");\nint x, s = 0;\nwhile (f >> x) s += x;'), [
            'Sikl 2, 5 va 8 ni ketma-ket o‘qiydi. @@ Цикл по очереди читает 2, 5 и 8.',
            's = 2 + 5 + 8 = 15. @@ s = 2 + 5 + 8 = 15.',
        ], '15', [
            n(ask('data.txt ichida 4 9 1 6 yozilgan. Ekranga nima chiqadi?', 'В data.txt записано 4 9 1 6. Что будет выведено на экран?', 'ifstream f("data.txt");\nint x, c = 0;\nwhile (f >> x)\n    if (x > 3) c++;\ncout << c;'), 3, [
                '3 dan katta sonlar: 4, 9, 6. @@ Числа больше 3: 4, 9, 6.', 'c = 3. @@ c = 3.'],
              'Yig‘indini chiqaradi deb o‘ylash. @@ Думают, что выводится сумма.',
              'c har mos son uchun 1 ga oshadi. @@ c растёт на 1 для каждого подходящего числа.', ok=lambda: sum(x > 3 for x in [4, 9, 1, 6])),
            s('a.txt da matn bor. ofstream f("a.txt", ios::app); f << "OK"; bajarilsa nima bo‘ladi? @@ В a.txt есть текст. Что произойдёт после ofstream f("a.txt", ios::app); f << "OK";?', [
                ('Eski matn saqlanadi, oxiriga OK qo‘shiladi @@ Старый текст сохранится, в конец добавится OK', 'ios::app oxiriga qo‘shadi. @@ ios::app дописывает в конец.'),
                ('Eski matn o‘chib, faqat OK qoladi @@ Старый текст сотрётся, останется только OK', 'Bu ios::app siz ochilganda bo‘ladi. @@ Так происходит при открытии без ios::app.'),
                ('OK fayl boshiga yoziladi @@ OK запишется в начало файла', 'app rejimi boshiga yozmaydi. @@ Режим app не пишет в начало.'),
            ], ['ios::app — qo‘shib yozish rejimi. @@ ios::app — режим дозаписи.',
                'Eski mazmun saqlanadi. @@ Старое содержимое сохраняется.'],
              'Har qanday ofstream faylni tozalaydi deb o‘ylash. @@ Считают, что любой ofstream очищает файл.',
              'app — append, ya’ni qo‘shish. @@ app — append, то есть добавить.'),
            n(ask('n.txt ichida 7 3 12 5 yozilgan. Ekranga nima chiqadi?', 'В n.txt записано 7 3 12 5. Что будет выведено на экран?', 'ifstream f("n.txt");\nint x, m = 0;\nwhile (f >> x)\n    if (x > m) m = x;\ncout << m;'), 12, [
                'm har kattaroq son uchrasa yangilanadi: 7, keyin 12. @@ m обновляется при большем числе: 7, затем 12.', 'Javob: 12. @@ Ответ: 12.'],
              'Oxirgi o‘qilgan sonni yozish. @@ Пишут последнее прочитанное число.',
              'm faqat kattaroq son kelganda o‘zgaradi. @@ m меняется только при большем числе.', ok=lambda: max([7, 3, 12, 5])),
            n(ask('m.txt ichida 14 6 9 2 yozilgan. Ekranga nima chiqadi?', 'В m.txt записано 14 6 9 2. Что будет выведено на экран?', 'ifstream f("m.txt");\nint x, m = 1000;\nwhile (f >> x)\n    if (x < m) m = x;\ncout << m;'), 2, [
                'm har kichikroq son uchrasa yangilanadi: 14, 6, keyin 2. @@ m обновляется при меньшем числе: 14, 6, затем 2.', 'Javob: 2. @@ Ответ: 2.'],
              'Birinchi o‘qilgan sonni yozish. @@ Пишут первое прочитанное число.',
              'm faqat kichikroq son kelganda o‘zgaradi. @@ m меняется только при меньшем числе.', ok=lambda: min([14, 6, 9, 2])),
        ], needs=['cpp-std-string']),
        lesson(13, 'cpp-sorting', 'Saralash algoritmlari @@ Алгоритмы сортировки', [
            'Saralash — elementlarni o‘sish yoki kamayish tartibida joylashtirish. Sodda usullar: pufakchasimon, tanlab va qo‘shib saralash. @@ Сортировка — расстановка элементов по возрастанию или убыванию. Простые методы: пузырьком, выбором и вставками.',
            'Pufakchasimon usulda qo‘shni juftlar solishtirilib, noto‘g‘ri tartibdagilari almashtiriladi. Birinchi o‘tishdan keyin eng katta element oxiriga chiqadi. @@ В пузырьковой сортировке сравнивают соседние пары и меняют местами неверно стоящие. После первого прохода наибольший элемент оказывается в конце.',
            'Tanlab saralashda qolgan qismdan eng kichik element topilib, qismning boshiga qo‘yiladi. Qo‘shib saralashda navbatdagi element chapdagi tartiblangan qismning kerakli joyiga kiritiladi. @@ В сортировке выбором из оставшейся части берут наименьший элемент и ставят в её начало. В сортировке вставками очередной элемент вставляют в нужное место отсортированной левой части.',
            'Uchala usulning murakkabligi O(n²): elementlar soni 2 marta oshsa, amallar taxminan 4 marta ko‘payadi. @@ Сложность всех трёх методов O(n²): при увеличении числа элементов в 2 раза операций становится примерно в 4 раза больше.',
        ], '5, 2, 9, 1 massivida pufakchasimon saralashning birinchi o‘tishidan keyin nima hosil bo‘ladi? @@ Что получится из массива 5, 2, 9, 1 после первого прохода пузырьковой сортировки?', [
            '5 > 2 — almashadi: 2, 5, 9, 1. @@ 5 > 2 — меняются: 2, 5, 9, 1.',
            '5 < 9 — qoladi; 9 > 1 — almashadi: 2, 5, 1, 9. @@ 5 < 9 — остаются; 9 > 1 — меняются: 2, 5, 1, 9.',
        ], '2, 5, 1, 9', [
            s('7, 3, 8, 2, 5 massivida pufakchasimon saralashning 1-o‘tishidan keyin (o‘sish tartibi) massiv qanday bo‘ladi? @@ Каким станет массив 7, 3, 8, 2, 5 после 1-го прохода пузырьковой сортировки по возрастанию?', [
                ('3, 7, 2, 5, 8', 'Qo‘shni juftlar ketma-ket almashtirilgan, 8 oxirida. @@ Соседние пары менялись по очереди, 8 в конце.'),
                ('2, 3, 5, 7, 8', 'Bu to‘liq saralangan massiv. @@ Это уже полностью отсортированный массив.'),
                ('3, 7, 8, 2, 5', 'Bu faqat birinchi almashtirish. @@ Это только первая перестановка.'),
            ], ['7, 3 almashadi; 7, 8 qoladi; 8, 2 almashadi; 8, 5 almashadi. @@ 7, 3 меняются; 7, 8 остаются; 8, 2 меняются; 8, 5 меняются.',
                'Natija: 3, 7, 2, 5, 8. @@ Результат: 3, 7, 2, 5, 8.'],
              'O‘tishni to‘liq saralash deb tushunish. @@ Считают один проход полной сортировкой.',
              'Har bir qo‘shni juftni navbat bilan tekshiring. @@ Проверяйте соседние пары по очереди.',
              ok=lambda: ', '.join(map(str, bubble([7, 3, 8, 2, 5], 1)))),
            s('29, 10, 14, 37, 13 massivida tanlab saralashning 1-o‘tishidan keyin massiv qanday bo‘ladi? @@ Каким станет массив 29, 10, 14, 37, 13 после 1-го прохода сортировки выбором?', [
                ('10, 29, 14, 37, 13', 'Eng kichik 10 birinchi element bilan almashgan. @@ Наименьшее 10 поменялось с первым элементом.'),
                ('10, 13, 14, 29, 37', 'Bu to‘liq saralangan massiv. @@ Это полностью отсортированный массив.'),
                ('10, 14, 29, 13, 37', 'Bu pufakchasimon usulning bitta o‘tishi. @@ Это один проход пузырьковой сортировки.'),
            ], ['Eng kichik element: 10. @@ Наименьший элемент: 10.',
                'U 29 bilan almashadi: 10, 29, 14, 37, 13. @@ Он меняется с 29: 10, 29, 14, 37, 13.'],
              'Tanlab saralashni pufakchasimon bilan adashtirish. @@ Путают сортировку выбором с пузырьковой.',
              '1-o‘tishda faqat bitta almashtirish bo‘ladi. @@ За 1-й проход делается только одна перестановка.',
              ok=lambda: ', '.join(map(str, selection([29, 10, 14, 37, 13], 1)))),
            n('4, 1, 3, 2 massivini pufakchasimon usulda to‘liq saralashda nechta almashtirish bajariladi? @@ Сколько перестановок выполнит пузырьковая сортировка массива 4, 1, 3, 2?', 4, [
                '1-o‘tish: 4 uch marta almashadi — 1, 3, 2, 4. @@ 1-й проход: 4 меняется три раза — 1, 3, 2, 4.',
                '2-o‘tish: 3 va 2 almashadi. Jami: 4. @@ 2-й проход: меняются 3 и 2. Всего: 4.'],
              'O‘tishlar sonini yozish. @@ Пишут число проходов.',
              'Har bir almashtirishni sanab boring. @@ Считайте каждую перестановку.', ok=lambda: swaps([4, 1, 3, 2])),
            n('5, 3, 1, 4, 2 massivini pufakchasimon usulda to‘liq saralashda nechta almashtirish bajariladi? @@ Сколько перестановок выполнит пузырьковая сортировка массива 5, 3, 1, 4, 2?', 7, [
                '1-o‘tishda 4 ta almashtirish: 3, 1, 4, 2, 5. @@ На 1-м проходе 4 перестановки: 3, 1, 4, 2, 5.',
                'Keyingi o‘tishlarda yana 3 ta. Jami: 7. @@ Далее ещё 3. Всего: 7.'],
              'O‘tishlar sonini yozish. @@ Пишут число проходов.',
              'Har bir almashtirishni sanab boring. @@ Считайте каждую перестановку.', ok=lambda: swaps([5, 3, 1, 4, 2])),
        ], needs=['cpp-files']),
        lesson(14, 'cpp-classes', 'Sinf, obyekt va konstruktorlar @@ Класс, объект и конструкторы', [
            'Sinf (class) — maydonlar va metodlarni birlashtiruvchi yangi tur; obyekt — sinfning aniq nusxasi. Har bir obyektning o‘z maydonlari bor. @@ Класс (class) — новый тип, объединяющий поля и методы; объект — конкретный экземпляр класса. У каждого объекта свои поля.',
            'private a’zolar faqat sinf ichidan, public a’zolar tashqaridan ham ko‘rinadi. class da hech narsa yozilmasa, a’zolar private bo‘ladi. @@ Члены private доступны только внутри класса, public — и снаружи. В class по умолчанию члены являются private.',
            'Konstruktor sinf bilan bir nomda, qaytariladigan tursiz bo‘ladi va obyekt yaratilganda avtomatik ishlaydi. Destruktor ~ bilan boshlanadi va obyekt yo‘q bo‘lganda ishlaydi. @@ Конструктор называется так же, как класс, не имеет типа результата и вызывается при создании объекта. Деструктор начинается с ~ и вызывается при уничтожении объекта.',
            'Inkapsulyatsiya — maydonlarni yashirib, ularga metodlar orqali murojaat qilish: metod noto‘g‘ri qiymatni o‘tkazmasligi mumkin. @@ Инкапсуляция — сокрытие полей и доступ к ним через методы: метод может не пропустить неверное значение.',
        ], ask('b.value() qancha?', 'Чему равно b.value()?', 'class Box {\n    int v;\npublic:\n    Box(int x) : v(x) {}\n    void twice() { v *= 2; }\n    int value() const { return v; }\n};\nBox b(6);\nb.twice();'), [
            'Konstruktor v = 6 qiladi. @@ Конструктор задаёт v = 6.',
            'twice() dan keyin v = 12. @@ После twice() v = 12.',
        ], '12', [
            n(ask(*PRINT, 'class Counter {\n    int c;\npublic:\n    Counter() : c(0) {}\n    void inc() { c++; }\n    int get() const { return c; }\n};\nint main() {\n    Counter a, b;\n    a.inc(); a.inc(); b.inc();\n    cout << a.get() * 10 + b.get();\n}'), 21, [
                'a uchun inc() 2 marta, b uchun 1 marta chaqirilgan. @@ Для a inc() вызван 2 раза, для b — 1 раз.',
                '2 · 10 + 1 = 21. @@ 2 · 10 + 1 = 21.'],
              'Ikkala obyekt bitta c ni bo‘lishadi deb o‘ylash. @@ Считают, что у объектов общее c.',
              'Har bir obyektning o‘z maydoni bor. @@ У каждого объекта своё поле.', ),
            s('class ichida kirish turi yozilmagan maydon qanday bo‘ladi? @@ Каким будет поле class, если тип доступа не указан?', [
                ('private', 'class da odatiy kirish turi private. @@ В class доступ по умолчанию — private.'),
                ('public', 'public odatiy holat struct uchun. @@ public по умолчанию у struct.'),
                ('protected', 'protected aniq yozilishi kerak. @@ protected нужно указывать явно.'),
            ], ['class va struct odatiy kirish turi bilan farqlanadi. @@ class и struct различаются доступом по умолчанию.',
                'class da bu private. @@ В class это private.'],
              'struct qoidasi bilan adashtirish. @@ Путают с правилом struct.',
              'Inkapsulyatsiya uchun yopiq holat odatiy qilingan. @@ Ради инкапсуляции по умолчанию доступ закрыт.'),
            n(ask(*PRINT, 'class Mark {\n    int v = 0;\npublic:\n    void set(int x) { if (x >= 0 && x <= 100) v = x; }\n    int get() const { return v; }\n};\nint main() {\n    Mark m;\n    m.set(85);\n    m.set(150);\n    cout << m.get();\n}'), 85, [
                'set(85) v ni 85 qiladi. @@ set(85) делает v равным 85.',
                '150 shartdan o‘tmaydi, v = 85 qoladi. @@ 150 не проходит проверку, v остаётся 85.'],
              'Oxirgi chaqiruv har doim qiymatni yozadi deb o‘ylash. @@ Считают, что последний вызов всегда записывает значение.',
              'set ichidagi shartni tekshiring. @@ Проверьте условие внутри set.', ),
            n(ask(*PRINT, 'class Age {\n    int v = 0;\npublic:\n    void set(int x) { if (x > 0 && x < 120) v = x; }\n    int get() const { return v; }\n};\nint main() {\n    Age a;\n    a.set(19);\n    a.set(-5);\n    cout << a.get();\n}'), 19, [
                'set(19) v ni 19 qiladi. @@ set(19) делает v равным 19.',
                '-5 shartdan o‘tmaydi, v = 19 qoladi. @@ -5 не проходит проверку, v остаётся 19.'],
              'Oxirgi chaqiruv har doim qiymatni yozadi deb o‘ylash. @@ Считают, что последний вызов всегда записывает значение.',
              'set ichidagi shartni tekshiring. @@ Проверьте условие внутри set.', ),
        ], needs=['cpp-sorting']),
        lesson(15, 'cpp-object-arrays', 'Obyektlar massivi va sinflar munosabati @@ Массив объектов и отношения классов', [
            'Obyektlar massivida har bir element — obyekt: t[i].metod() ko‘rinishida murojaat qilinadi. Ko‘rsatkich orqali p->metod() ishlatiladi. @@ В массиве объектов каждый элемент — объект: обращаются как t[i].метод(). Через указатель пишут p->метод().',
            'Initsializatsiya ro‘yxatida berilmagan elementlar parametrsiz konstruktor bilan yaratiladi; bunday konstruktor bo‘lmasa, kompilyatsiya xatosi chiqadi. @@ Элементы, не указанные в списке инициализации, создаются конструктором без параметров; если его нет, возникает ошибка компиляции.',
            'new T[n] bilan yaratilgan massiv delete[] bilan o‘chiriladi. O‘lchami o‘zgaradigan to‘plam uchun vector<T> qulay. @@ Массив, созданный через new T[n], удаляют через delete[]. Для набора переменного размера удобен vector<T>.',
            'Sinflar orasida bog‘liqlik, assotsiatsiya, agregatsiya, kompozitsiya va vorislik bo‘ladi. Kompozitsiyada qism butunsiz yashamaydi. @@ Между классами бывают зависимость, ассоциация, агрегация, композиция и наследование. При композиции часть не живёт без целого.',
        ], ask('t[2].get() qancha?', 'Чему равно t[2].get()?', 'class P {\n    int v;\npublic:\n    P() : v(1) {}\n    P(int x) : v(x) {}\n    int get() const { return v; }\n};\nP t[3] = { P(7), P(9) };'), [
            't[0] va t[1] parametrli konstruktor bilan yaratiladi. @@ t[0] и t[1] создаются конструктором с параметром.',
            't[2] berilmagan, P() ishlaydi: 1. @@ t[2] не указан, работает P(): 1.',
        ], '1', [
            n(ask(*PRINT, 'class P {\n    int v;\npublic:\n    P() : v(5) {}\n    P(int x) : v(x) {}\n    int get() const { return v; }\n};\nint main() {\n    P t[4] = { P(2), P(8) };\n    int s = 0;\n    for (int i = 0; i < 4; i++) s += t[i].get();\n    cout << s;\n}'), 20, [
                'Qiymatlar: 2, 8, 5, 5. @@ Значения: 2, 8, 5, 5.', 'Yig‘indi: 20. @@ Сумма: 20.'],
              'Berilmagan elementlarni 0 deb olish. @@ Считают неуказанные элементы равными 0.',
              'Parametrsiz konstruktor nima yozishiga qarang. @@ Посмотрите, что записывает конструктор без параметров.', ok=lambda: sum([2, 8, 5, 5])),
            s('P *d = new P[10]; bilan yaratilgan massiv qanday o‘chiriladi? @@ Как удаляют массив, созданный через P *d = new P[10];?', [
                ('delete[] d;', 'new[] ga delete[] mos keladi. @@ Паре new[] соответствует delete[].'),
                ('delete d;', 'Bu bitta obyekt uchun. @@ Это для одного объекта.'),
                ('free(d);', 'free new bilan ajratilgan xotira uchun emas. @@ free не для памяти из new.'),
            ], ['Massiv new[] bilan ajratilgan. @@ Массив выделен через new[].',
                'Demak delete[] d; kerak. @@ Значит, нужен delete[] d;.'],
              'Qavslarsiz delete ishlatish. @@ Используют delete без скобок.',
              'Ajratish va bo‘shatish shakli juft bo‘lishi kerak. @@ Формы выделения и освобождения должны быть парными.'),
            n(ask(*PRINT, 'class S {\npublic:\n    int ball;\n    S(int b) : ball(b) {}\n};\nint main() {\n    S g[3] = { S(70), S(91), S(84) };\n    int k = 0;\n    for (int i = 1; i < 3; i++)\n        if (g[i].ball > g[k].ball) k = i;\n    cout << g[k].ball;\n}'), 91, [
                'k eng katta balli obyekt indeksini saqlaydi. @@ k хранит индекс объекта с наибольшим баллом.',
                'Eng katta ball: 91. @@ Наибольший балл: 91.'],
              'Indeks bilan ballni adashtirish. @@ Путают индекс и балл.',
              'Oxirida g[k].ball chiqariladi. @@ В конце выводится g[k].ball.', ok=lambda: max([70, 91, 84])),
            n(ask(*PRINT, 'class S {\npublic:\n    int ball;\n    S(int b) : ball(b) {}\n};\nint main() {\n    S g[3] = { S(88), S(63), S(95) };\n    int k = 0;\n    for (int i = 1; i < 3; i++)\n        if (g[i].ball < g[k].ball) k = i;\n    cout << g[k].ball;\n}'), 63, [
                'k eng kichik balli obyekt indeksini saqlaydi. @@ k хранит индекс объекта с наименьшим баллом.',
                'Eng kichik ball: 63. @@ Наименьший балл: 63.'],
              'Indeks bilan ballni adashtirish. @@ Путают индекс и балл.',
              'Oxirida g[k].ball chiqariladi. @@ В конце выводится g[k].ball.', ok=lambda: min([88, 63, 95])),
        ], needs=['cpp-classes']),
    ])
