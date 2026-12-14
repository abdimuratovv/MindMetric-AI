"""Dasturlash, 1st semester, lectures 1-5."""
import re

from authoring import lesson, module, n, s
from prog_common import NOTATION, ask, code

KEYWORDS = {'int', 'for', 'if', 'else', 'while', 'double', 'char', 'bool', 'return'}


def is_name(value):
    return bool(re.fullmatch(r'[A-Za-z_]\w*', value, re.ASCII)) and value not in KEYWORDS


def switch_sum(x):
    total = 0
    if x == 1:
        total += 1
    if x in (1, 2):
        total += 10
    if x in (1, 2, 3):
        total += 100
    else:
        total += 1000
    return total


def odd_sum():
    total = 0
    for i in range(1, 11):
        if i % 2 == 0:
            continue
        if i > 7:
            break
        total += i
    return total


PRINT = 'Ekranga nima chiqadi?', 'Что будет выведено на экран?'


def build():
    return module('cpp-foundations-control', 'dasturlash', 2, 1,
                  'Dasturlash 1: asoslar, tarmoqlanish, sikllar va massivlar @@ Программирование 1: основы, ветвление, циклы и массивы',
                  ['algorithmic', 'problem_solving'], notation=NOTATION, lessons=[
        lesson(1, 'cpp-algorithm-basics', 'Algoritm, kompilyator va identifikatorlar @@ Алгоритм, компилятор и идентификаторы', [
            'Algoritm — masalani yechish uchun bajariladigan amallarning aniq ketma-ketligi. Xossalari: diskretlik (alohida qadamlar), aniqlik (har bir qadam bir ma’noli), natijaviylik (chekli qadamdan keyin tugaydi), ommaviylik (shu turdagi barcha masalalarga yaraydi). @@ Алгоритм — точная последовательность действий для решения задачи. Свойства: дискретность (отдельные шаги), определённость (каждый шаг однозначен), результативность (завершается за конечное число шагов), массовость (годится для всех задач этого типа).',
            'Algoritm so‘zlar bilan, blok-sxema, psevdokod yoki dasturlash tilida ifodalanadi. Blok-sxemada oval boshlash va tugatishni, parallelogramm kiritish va chiqarishni, to‘rtburchak amalni, romb esa shartni bildiradi. @@ Алгоритм записывают словами, блок-схемой, псевдокодом или на языке программирования. В блок-схеме овал означает начало и конец, параллелограмм — ввод и вывод, прямоугольник — действие, ромб — условие.',
            'Kompilyator butun dasturni bajarishdan oldin mashina kodiga o‘giradi; sintaksis xatosi bo‘lsa, bajariladigan fayl yaratilmaydi. Interpretator kodni ketma-ket o‘qib darhol bajaradi. C++ kompilyatsiya qilinadigan tildir. @@ Компилятор переводит всю программу в машинный код до запуска; при синтаксической ошибке исполняемый файл не создаётся. Интерпретатор читает и сразу выполняет код по частям. C++ — компилируемый язык.',
            'Identifikator (nom) lotin harfi yoki _ bilan boshlanadi, keyin harf, raqam va _ keladi. Bo‘sh joy va - ishlatilmaydi, int yoki for kabi kalit so‘zlar nom bo‘la olmaydi. Katta va kichik harflar farqlanadi: sum va Sum — ikki xil nom. @@ Идентификатор (имя) начинается с латинской буквы или _, далее идут буквы, цифры и _. Пробел и - запрещены, ключевые слова вроде int или for не могут быть именами. Регистр различается: sum и Sum — разные имена.',
        ], '2x, _x2, for, total-sum yozuvlaridan qaysi biri to‘g‘ri nom? @@ Какая из записей 2x, _x2, for, total-sum является правильным именем?', [
            '2x raqam bilan boshlanadi — noto‘g‘ri. @@ 2x начинается с цифры — неверно.',
            '_x2 pastki chiziq bilan boshlanadi — to‘g‘ri. @@ _x2 начинается с подчёркивания — верно.',
            'for kalit so‘z, total-sum ichida esa - bor — ikkalasi ham noto‘g‘ri. @@ for — ключевое слово, а в total-sum есть - — оба варианта неверны.',
        ], '_x2', [
            s('Qaysi biri C++ da to‘g‘ri o‘zgaruvchi nomi? @@ Какое имя переменной правильно в C++?', [
                ('max_ball2', 'Harf bilan boshlanadi va faqat harf, raqam, _ dan iborat. @@ Начинается с буквы и состоит только из букв, цифр и _.'),
                ('2ball', 'Nom raqam bilan boshlana olmaydi. @@ Имя не может начинаться с цифры.'),
                ('max-ball', '- belgisi ayirish amali deb o‘qiladi. @@ Знак - читается как вычитание.'),
            ], ['Birinchi belgi harf yoki _ bo‘lishi kerak. @@ Первый символ должен быть буквой или _.',
                'Faqat max_ball2 barcha qoidalarga mos. @@ Всем правилам отвечает только max_ball2.'],
              'Raqam yoki - belgisiga ruxsat berilgan joyni adashtirish. @@ Путают, где разрешены цифры и знак -.',
              'Birinchi belgiga va ishlatilgan belgilarga qarang. @@ Посмотрите на первый символ и на использованные знаки.',
              ok=lambda: is_name('max_ball2') and not is_name('2ball') and not is_name('max-ball')),
            n('sum, _sum, 2sum, int, Sum2, s-um yozuvlaridan nechtasi o‘zgaruvchi nomi bo‘la oladi? @@ Сколько из записей sum, _sum, 2sum, int, Sum2, s-um могут быть именем переменной?', 3, [
                'sum, _sum va Sum2 qoidaga mos. @@ sum, _sum и Sum2 соответствуют правилам.',
                '2sum raqam bilan boshlanadi, int kalit so‘z, s-um ichida - bor. @@ 2sum начинается с цифры, int — ключевое слово, в s-um есть -.',
                'Javob: 3. @@ Ответ: 3.'],
              'Kalit so‘zni ham nom deb sanash. @@ Считают ключевое слово именем.',
              'Kalit so‘zlarni alohida tekshiring. @@ Отдельно проверьте ключевые слова.',
              ok=lambda: sum(is_name(x) for x in ['sum', '_sum', '2sum', 'int', 'Sum2', 's-um'])),
            s('Qaysi xossa algoritm chekli sondagi qadamdan keyin tugashini talab qiladi? @@ Какое свойство требует, чтобы алгоритм завершался за конечное число шагов?', [
                ('Natijaviylik @@ Результативность', 'Chekli qadamda natija berish — natijaviylik. @@ Получение результата за конечное число шагов — результативность.'),
                ('Diskretlik @@ Дискретность', 'Diskretlik qadamlarga bo‘linishni bildiradi. @@ Дискретность означает разбиение на шаги.'),
                ('Ommaviylik @@ Массовость', 'Ommaviylik masalalar sinfiga yaroqlilikni bildiradi. @@ Массовость — пригодность для класса задач.'),
            ], ['Talab tugash va natija haqida. @@ Требование касается завершения и результата.',
                'Bu natijaviylik xossasi. @@ Это свойство результативности.'],
              'Diskretlik bilan adashtirish. @@ Путают с дискретностью.',
              'Xossa natija olinishiga bog‘liq. @@ Свойство связано с получением результата.'),
            s('Algoritm faqat 5 va 7 uchun emas, istalgan ikki butun son uchun ishlaydi. Bu qaysi xossa? @@ Алгоритм работает не только для 5 и 7, а для любых двух целых чисел. Какое это свойство?', [
                ('Ommaviylik @@ Массовость', 'Bir turdagi barcha masalalarga yaraydi. @@ Подходит для всех задач одного типа.'),
                ('Aniqlik @@ Определённость', 'Aniqlik har bir qadamning bir ma’noliligi. @@ Определённость — однозначность каждого шага.'),
                ('Natijaviylik @@ Результативность', 'Natijaviylik tugash haqida. @@ Результативность — о завершении.'),
            ], ['Gap kirish ma’lumotlarining keng to‘plami haqida. @@ Речь о широком наборе входных данных.',
                'Bu ommaviylik. @@ Это массовость.'],
              'Umumiylikni aniqlik bilan adashtirish. @@ Путают общность с определённостью.',
              'Turli kirishlarga yaroqlilik haqida o‘ylang. @@ Подумайте о пригодности для разных входных данных.'),
        ]),
        lesson(2, 'cpp-types-io', 'Ma’lumot turlari, kirish-chiqarish va amallar @@ Типы данных, ввод-вывод и операции', [
            'C++ dasturi #include satrlari, using namespace std; va int main() funksiyasidan iborat. Har bir buyruq ; bilan tugaydi. @@ Программа на C++ состоит из строк #include, using namespace std; и функции int main(). Каждая команда заканчивается знаком ;.',
            code('#include <iostream>\nusing namespace std;\n\nint main() {\n    int a, b;\n    cin >> a >> b;\n    cout << a + b << endl;\n    return 0;\n}'),
            'int butun son, double kasr son, char bitta belgi, bool esa true yoki false saqlaydi. cin >> x qiymatni o‘qiydi, cout << x chiqaradi. @@ int хранит целое число, double — дробное, char — один символ, bool — true или false. cin >> x считывает значение, cout << x выводит его.',
            'Amallar: +, -, *, /, %. Ikkala operand butun bo‘lsa, / bo‘linmaning kasr qismini tashlaydi: 7 / 2 = 3, ammo 7.0 / 2 = 3.5. % qoldiqni beradi: 7 % 2 = 1. @@ Операции: +, -, *, /, %. Если оба операнда целые, / отбрасывает дробную часть: 7 / 2 = 3, но 7.0 / 2 = 3.5. % даёт остаток: 7 % 2 = 1.',
            'Chiziqli algoritmda buyruqlar yozilgan tartibda bajariladi. a = a + 3; avval o‘ng tomonni hisoblab, natijani a ga yozadi; a += 3; shuning qisqa yozuvi. @@ В линейном алгоритме команды выполняются по порядку. a = a + 3; сначала вычисляет правую часть и записывает результат в a; a += 3; — краткая запись того же.',
        ], 'int x = 17; bo‘lsa, x / 5 va x % 5 qancha? @@ Пусть int x = 17;. Чему равны x / 5 и x % 5?', [
            '17 ichida 5 soni 3 marta to‘liq bor: 17 / 5 = 3. @@ В 17 число 5 помещается 3 раза: 17 / 5 = 3.',
            'Qoldiq: 17 − 3 · 5 = 2, ya’ni 17 % 5 = 2. @@ Остаток: 17 − 3 · 5 = 2, то есть 17 % 5 = 2.',
        ], '3; 2', [
            n(ask(*PRINT, 'int a = 29, b = 4;\ncout << a / b;'), 7, [
                'a va b butun, shuning uchun kasr qism tashlanadi. @@ a и b целые, поэтому дробная часть отбрасывается.',
                '29 / 4 = 7. @@ 29 / 4 = 7.'],
              'Natijani 7.25 deb yozish. @@ Пишут результат 7.25.',
              'Ikkala operandning turiga qarang. @@ Посмотрите на тип обоих операндов.', ok=lambda: 29 // 4),
            n(ask(*PRINT, 'int n = 5827;\ncout << n / 100 % 10;'), 8, [
                '5827 / 100 = 58. @@ 5827 / 100 = 58.',
                '58 % 10 = 8. @@ 58 % 10 = 8.'],
              'Oxirgi ikki raqamni olish. @@ Берут две последние цифры.',
              'Amallar chapdan o‘ngga bajariladi. @@ Операции выполняются слева направо.', ok=lambda: 5827 // 100 % 10),
            n(ask(*PRINT, 'int s = 135;\ncout << s % 60;'), 15, [
                '135 ichida 60 soni 2 marta to‘liq bor. @@ В 135 число 60 помещается 2 раза.',
                'Qoldiq: 135 − 120 = 15. @@ Остаток: 135 − 120 = 15.'],
              'Qoldiq o‘rniga bo‘linmani yozish. @@ Вместо остатка пишут частное.',
              '% qoldiqni beradi. @@ % даёт остаток.', ok=lambda: 135 % 60),
            n(ask(*PRINT, 'int m = 250;\ncout << m % 60;'), 10, [
                '250 ichida 60 soni 4 marta to‘liq bor. @@ В 250 число 60 помещается 4 раза.',
                'Qoldiq: 250 − 240 = 10. @@ Остаток: 250 − 240 = 10.'],
              'Qoldiq o‘rniga bo‘linmani yozish. @@ Вместо остатка пишут частное.',
              '% qoldiqni beradi. @@ % даёт остаток.', ok=lambda: 250 % 60),
        ], needs=['cpp-algorithm-basics']),
        lesson(3, 'cpp-branching', 'Tarmoqlanish: if va switch @@ Ветвление: if и switch', [
            'if (shart) ichidagi buyruq faqat shart rost bo‘lganda bajariladi, else esa yolg‘on holat uchun. Bir nechta buyruq { } ichiga olinadi. else if zanjirida faqat birinchi rost tarmoq bajariladi. @@ Команда внутри if (условие) выполняется только при истинном условии, else — для ложного случая. Несколько команд берут в { }. В цепочке else if выполняется только первая истинная ветвь.',
            'Taqqoslash amallari: ==, !=, <, >, <=, >=. Mantiqiy amallar: && (va), || (yoki), ! (inkor). = qiymat beradi, == esa tenglikni tekshiradi. @@ Операции сравнения: ==, !=, <, >, <=, >=. Логические: && (и), || (или), ! (не). = присваивает, а == проверяет равенство.',
            'switch (n) mos case dan boshlab bajaradi. break bo‘lmasa, bajarilish keyingi case ga o‘tib ketadi; mos qiymat topilmasa default ishlaydi. @@ switch (n) начинает выполнение с подходящего case. Без break выполнение переходит в следующий case; если подходящего значения нет, работает default.',
            'Ternar amali qisqa tanlov uchun: shart ? a : b — shart rost bo‘lsa a, aks holda b olinadi. @@ Тернарная операция — для краткого выбора: условие ? a : b — при истинном условии берётся a, иначе b.',
        ], ask('Kodda ball = 72 bo‘lsa, nima chiqadi?', 'Что выведет код при ball = 72?', "if (ball >= 86) cout << 'A';\nelse if (ball >= 71) cout << 'B';\nelse cout << 'C';"), [
            '72 >= 86 yolg‘on. @@ 72 >= 86 ложно.',
            '72 >= 71 rost, shuning uchun B chiqadi va zanjir tugaydi. @@ 72 >= 71 истинно, поэтому выводится B и цепочка заканчивается.',
        ], 'B', [
            n(ask(*PRINT, 'int x = -8;\nif (x < 0) x = -x;\ncout << x;'), 8, [
                '-8 < 0 rost. @@ -8 < 0 истинно.',
                'x = -(-8) = 8. @@ x = -(-8) = 8.'],
              'Ishorani o‘zgartirishni unutish. @@ Забывают сменить знак.',
              'Avval shartni tekshiring. @@ Сначала проверьте условие.', ok=lambda: abs(-8)),
            n(ask(*PRINT, 'int n = 2, s = 0;\nswitch (n) {\n    case 1: s += 1;\n    case 2: s += 10;\n    case 3: s += 100; break;\n    default: s += 1000;\n}\ncout << s;'), 110, [
                'Bajarilish case 2 dan boshlanadi: s = 10. @@ Выполнение начинается с case 2: s = 10.',
                'break yo‘q, shuning uchun case 3 ham bajariladi: s = 110. @@ Нет break, поэтому выполняется и case 3: s = 110.'],
              'Faqat case 2 bajarildi deb o‘ylash. @@ Считают, что выполнился только case 2.',
              'break qayerda turganiga qarang. @@ Посмотрите, где стоит break.', ok=lambda: switch_sum(2)),
            n(ask(*PRINT, 'int a = 9, b = 4;\nif (a % 2 == 0 || b % 2 == 0) a -= b;\nelse a += b;\ncout << a;'), 5, [
                'b % 2 == 0 rost, || uchun bittasi yetarli. @@ b % 2 == 0 истинно, для || достаточно одного.',
                'a = 9 − 4 = 5. @@ a = 9 − 4 = 5.'],
              '|| ni && deb o‘qish. @@ Читают || как &&.',
              '|| kamida bitta rost shartni talab qiladi. @@ || требует хотя бы одно истинное условие.',
              ok=lambda: 9 - 4 if (9 % 2 == 0 or 4 % 2 == 0) else 9 + 4),
            n(ask(*PRINT, 'int a = 8, b = 5;\nif (a % 2 == 0 && b % 2 == 0) a -= b;\nelse a += b;\ncout << a;'), 13, [
                'b toq, && uchun ikkalasi ham rost bo‘lishi kerak. @@ b нечётно, а для && должны быть истинны оба.',
                'else bajariladi: a = 8 + 5 = 13. @@ Выполняется else: a = 8 + 5 = 13.'],
              '&& ni || deb o‘qish. @@ Читают && как ||.',
              '&& ikkala shartni talab qiladi. @@ && требует оба условия.',
              ok=lambda: 8 - 5 if (8 % 2 == 0 and 5 % 2 == 0) else 8 + 5),
        ], needs=['cpp-types-io']),
        lesson(4, 'cpp-loops', 'Takrorlash: for, while, do-while @@ Циклы: for, while, do-while', [
            'for (boshlash; shart; qadam) takrorlashlar soni oldindan ma’lum bo‘lganda qulay. Shart har bir takrorlashdan oldin tekshiriladi, qadam esa tanadan keyin bajariladi. @@ for (начало; условие; шаг) удобен, когда число повторений известно заранее. Условие проверяется перед каждым повторением, а шаг выполняется после тела.',
            'while (shart) avval shartni tekshiradi, shuning uchun tana bir marta ham bajarilmasligi mumkin. do { } while (shart); tanani kamida bir marta bajaradi. @@ while (условие) сначала проверяет условие, поэтому тело может не выполниться ни разу. do { } while (условие); выполняет тело хотя бы один раз.',
            'break siklni to‘xtatadi, continue esa joriy takrorlashning qolgan qismini o‘tkazib yuboradi. @@ break прерывает цикл, а continue пропускает остаток текущего повторения.',
            'Yig‘indi s = 0 dan, ko‘paytma p = 1 dan boshlanadi. n % 10 sonning oxirgi raqamini beradi, n / 10 esa uni olib tashlaydi. @@ Сумму начинают с s = 0, произведение — с p = 1. n % 10 даёт последнюю цифру числа, а n / 10 отбрасывает её.',
        ], ask('s qiymati qancha bo‘ladi?', 'Чему будет равно s?', 'int s = 0;\nfor (int i = 1; i <= 4; i++) s += i;'), [
            'i qiymatlari: 1, 2, 3, 4. @@ Значения i: 1, 2, 3, 4.',
            's = 1 + 2 + 3 + 4 = 10. @@ s = 1 + 2 + 3 + 4 = 10.',
        ], '10', [
            n(ask(*PRINT, 'int k = 0;\nfor (int i = 2; i <= 10; i += 3) k++;\ncout << k;'), 3, [
                'i qiymatlari: 2, 5, 8. @@ Значения i: 2, 5, 8.',
                'Keyingi 11 shartga mos emas, k = 3. @@ Следующее значение 11 не проходит условие, k = 3.'],
              '11 ni ham sanash. @@ Считают и 11.',
              'i ning barcha qiymatlarini yozib chiqing. @@ Выпишите все значения i.', ok=lambda: len(range(2, 11, 3))),
            n(ask(*PRINT, 'int s = 0;\nfor (int i = 1; i <= 10; i++) {\n    if (i % 2 == 0) continue;\n    if (i > 7) break;\n    s += i;\n}\ncout << s;'), 16, [
                'Juft i lar continue bilan o‘tkaziladi. @@ Чётные i пропускаются через continue.',
                '1 + 3 + 5 + 7 = 16; i = 9 da break ishlaydi. @@ 1 + 3 + 5 + 7 = 16; при i = 9 срабатывает break.'],
              '9 ni ham qo‘shish. @@ Прибавляют и 9.',
              'continue va break qaysi i da ishlashini kuzating. @@ Проследите, при каких i срабатывают continue и break.', ok=odd_sum),
            n(ask(*PRINT, 'int n = 4721, s = 0;\nwhile (n > 0) {\n    s += n % 10;\n    n /= 10;\n}\ncout << s;'), 14, [
                'Raqamlar birma-bir ajratiladi: 1, 2, 7, 4. @@ Цифры выделяются по очереди: 1, 2, 7, 4.',
                'Yig‘indi: 14. @@ Сумма: 14.'],
              'Raqamlar sonini yozish. @@ Пишут количество цифр.',
              'Har takrorlashda oxirgi raqam olinadi. @@ На каждом шаге берётся последняя цифра.', ok=lambda: sum(map(int, '4721'))),
            n(ask(*PRINT, 'int n = 6358, s = 0;\nwhile (n > 0) {\n    s += n % 10;\n    n /= 10;\n}\ncout << s;'), 22, [
                'Raqamlar birma-bir ajratiladi: 8, 5, 3, 6. @@ Цифры выделяются по очереди: 8, 5, 3, 6.',
                'Yig‘indi: 22. @@ Сумма: 22.'],
              'Raqamlar sonini yozish. @@ Пишут количество цифр.',
              'Har takrorlashda oxirgi raqam olinadi. @@ На каждом шаге берётся последняя цифра.', ok=lambda: sum(map(int, '6358'))),
        ], needs=['cpp-branching']),
        lesson(5, 'cpp-arrays-1d', 'Bir o‘lchovli massivlar @@ Одномерные массивы', [
            'Massiv — bir xil turdagi, ketma-ket joylashgan elementlar to‘plami. int a[5]; e’lonida 5 ta element bor, indekslari 0 dan 4 gacha. @@ Массив — набор элементов одного типа, расположенных подряд. В объявлении int a[5]; есть 5 элементов с индексами от 0 до 4.',
            'int a[5] = {1, 2}; yozuvida qolgan elementlar 0 bo‘ladi. a[5] ga murojaat chegaradan chiqish hisoblanadi: kompilyator buni ushlamaydi, lekin dastur noto‘g‘ri ishlaydi. @@ При записи int a[5] = {1, 2}; остальные элементы равны 0. Обращение к a[5] — выход за границу: компилятор это не ловит, но программа работает неверно.',
            'Elementlar odatda for sikli bilan aylanib chiqiladi: i = 0 dan n − 1 gacha. @@ Элементы обычно перебирают циклом for: от i = 0 до n − 1.',
            'Eng katta elementni topishda birinchi element boshlang‘ich maksimum deb olinadi va qolganlari bilan solishtiriladi. Chiziqli qidiruv elementlarni birma-bir tekshiradi. @@ При поиске наибольшего элемента первый принимают за начальный максимум и сравнивают с остальными. Линейный поиск проверяет элементы по одному.',
        ], 'int a[] = {3, 9, 4}; massivining eng katta elementini toping. @@ Найдите наибольший элемент массива int a[] = {3, 9, 4};.', [
            'm = 3 deb boshlaymiz. @@ Начинаем с m = 3.',
            '9 > 3, shuning uchun m = 9; 4 esa kichik. @@ 9 > 3, поэтому m = 9; а 4 меньше.',
        ], '9', [
            n(ask(*PRINT, 'int a[] = {4, 7, 1, 8, 3};\ncout << a[1] + a[3];'), 15, [
                'Indeks 0 dan boshlanadi: a[1] = 7, a[3] = 8. @@ Индексы начинаются с 0: a[1] = 7, a[3] = 8.',
                '7 + 8 = 15. @@ 7 + 8 = 15.'],
              'Indeksni 1 dan sanash. @@ Считают индексы с 1.',
              'Birinchi elementning indeksi 0. @@ Индекс первого элемента равен 0.', ok=lambda: [4, 7, 1, 8, 3][1] + [4, 7, 1, 8, 3][3]),
            n(ask(*PRINT, 'int a[6] = {5, 2};\nint s = 0;\nfor (int i = 0; i < 6; i++) s += a[i];\ncout << s;'), 7, [
                'Berilmagan 4 ta element 0 ga teng. @@ Остальные 4 элемента равны 0.',
                's = 5 + 2 = 7. @@ s = 5 + 2 = 7.'],
              'Qolgan elementlarni tasodifiy deb o‘ylash. @@ Считают остальные элементы случайными.',
              'Qisman boshlang‘ich qiymat berilganda qolganlari nima bo‘lishini eslang. @@ Вспомните, чему равны остальные элементы при неполной инициализации.',
              ok=lambda: sum([5, 2, 0, 0, 0, 0])),
            n(ask(*PRINT, 'int a[] = {12, 5, 27, 9, 14};\nint k = 0;\nfor (int i = 1; i < 5; i++)\n    if (a[i] > a[k]) k = i;\ncout << k;'), 2, [
                'k eng katta element indeksini saqlaydi. @@ k хранит индекс наибольшего элемента.',
                'Eng katta element 27, uning indeksi 2. @@ Наибольший элемент 27, его индекс 2.'],
              'Indeks o‘rniga elementni yozish. @@ Вместо индекса пишут значение.',
              'cout k ni chiqaradi, a[k] ni emas. @@ Выводится k, а не a[k].',
              ok=lambda: max(range(5), key=[12, 5, 27, 9, 14].__getitem__)),
            n(ask(*PRINT, 'int a[] = {31, 18, 42, 7, 25};\nint k = 0;\nfor (int i = 1; i < 5; i++)\n    if (a[i] < a[k]) k = i;\ncout << k;'), 3, [
                'k eng kichik element indeksini saqlaydi. @@ k хранит индекс наименьшего элемента.',
                'Eng kichik element 7, uning indeksi 3. @@ Наименьший элемент 7, его индекс 3.'],
              'Indeks o‘rniga elementni yozish. @@ Вместо индекса пишут значение.',
              'cout k ni chiqaradi, a[k] ni emas. @@ Выводится k, а не a[k].',
              ok=lambda: min(range(5), key=[31, 18, 42, 7, 25].__getitem__)),
        ], needs=['cpp-loops']),
    ])
