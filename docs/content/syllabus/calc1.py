"""Hisob, 1st semester, lectures 1-5."""
from authoring import lesson, module, n, s
from calc_common import at_infinity, cos, exp, limit, log, sin, sqrt, tan


def build():
    return module('calc-limits-continuity', 'hisob', 1, 1,
                  'Hisob 1: limit, uzluksizlik va koordinatalar @@ Вычисление 1: предел, непрерывность и координаты',
                  ['math'], lessons=[
        lesson(1, 'calc-sequence-limit', 'Sonli ketma-ketlik va uning limiti @@ Числовая последовательность и её предел', [
            'Sonli ketma-ketlik — har bir natural n ga aₙ son mos qo‘yilgan qoida. Masalan, aₙ = 1/n: 1, 1/2, 1/3, … @@ Числовая последовательность — правило, сопоставляющее каждому натуральному n число aₙ. Например, aₙ = 1/n: 1, 1/2, 1/3, …',
            'a soni ketma-ketlikning limiti deyiladi, agar har qanday ε > 0 uchun shunday N topilsaki, n > N da |aₙ − a| < ε bo‘lsa. Limiti bor ketma-ketlik yaqinlashuvchi, aks holda uzoqlashuvchi. @@ Число a называют пределом последовательности, если для любого ε > 0 найдётся N, что при n > N выполняется |aₙ − a| < ε. Последовательность с пределом называется сходящейся, иначе — расходящейся.',
            'Yaqinlashuvchi ketma-ketliklar uchun yig‘indi, ko‘paytma va bo‘linmaning limiti limitlarning yig‘indisi, ko‘paytmasi va bo‘linmasiga teng (maxraj limiti noldan farqli). 1/n → 0, |q| < 1 bo‘lsa qⁿ → 0. @@ Для сходящихся последовательностей предел суммы, произведения и частного равен сумме, произведению и частному пределов (предел знаменателя не нуль). 1/n → 0, при |q| < 1 имеем qⁿ → 0.',
            'n ga bog‘liq kasrda surat va maxrajni n ning eng katta darajasiga bo‘ling. Monoton va chegaralangan ketma-ketlik albatta yaqinlashadi. @@ В дроби, зависящей от n, делите числитель и знаменатель на старшую степень n. Монотонная и ограниченная последовательность обязательно сходится.',
        ], 'lim (3n + 1)/(n + 2) ni toping (n → ∞). @@ Найдите lim (3n + 1)/(n + 2) при n → ∞.', [
            'Surat va maxrajni n ga bo‘lamiz: (3 + 1/n)/(1 + 2/n). @@ Делим числитель и знаменатель на n: (3 + 1/n)/(1 + 2/n).',
            '1/n → 0, shuning uchun limit 3/1 = 3. @@ 1/n → 0, поэтому предел равен 3/1 = 3.',
        ], '3', [
            n('lim (6n² − n)/(2n² + 5) ni hisoblang (n → ∞). @@ Вычислите lim (6n² − n)/(2n² + 5) при n → ∞.', 3, [
                'n² ga bo‘lamiz: (6 − 1/n)/(2 + 5/n²). @@ Делим на n²: (6 − 1/n)/(2 + 5/n²).', 'Limit: 6/2 = 3. @@ Предел: 6/2 = 3.'],
              'Faqat ozod hadlarni solishtirish. @@ Сравнивают только свободные члены.',
              'Eng katta darajaga bo‘ling. @@ Разделите на старшую степень.', ok=lambda: at_infinity(lambda k: (6 * k * k - k) / (2 * k * k + 5))),
            n('lim (4n + 7)/(n² + 1) ni hisoblang (n → ∞). @@ Вычислите lim (4n + 7)/(n² + 1) при n → ∞.', 0, [
                'n² ga bo‘lamiz: (4/n + 7/n²)/(1 + 1/n²). @@ Делим на n²: (4/n + 7/n²)/(1 + 1/n²).', 'Surat 0 ga intiladi: limit 0. @@ Числитель стремится к 0: предел 0.'],
              'Limitni 4 deb olish. @@ Берут предел равным 4.',
              'Surat va maxrajning darajalarini solishtiring. @@ Сравните степени числителя и знаменателя.', ok=lambda: at_infinity(lambda k: (4 * k + 7) / (k * k + 1))),
            n('lim (8n − 3)/(2n + 9) ni hisoblang (n → ∞). @@ Вычислите lim (8n − 3)/(2n + 9) при n → ∞.', 4, [
                'n ga bo‘lamiz: (8 − 3/n)/(2 + 9/n). @@ Делим на n: (8 − 3/n)/(2 + 9/n).', 'Limit: 8/2 = 4. @@ Предел: 8/2 = 4.'],
              'Ozod hadlar nisbatini olish. @@ Берут отношение свободных членов.',
              'n ga bo‘ling. @@ Разделите на n.', ok=lambda: at_infinity(lambda k: (8 * k - 3) / (2 * k + 9))),
            n('lim (15n + 4)/(5n − 1) ni hisoblang (n → ∞). @@ Вычислите lim (15n + 4)/(5n − 1) при n → ∞.', 3, [
                'n ga bo‘lamiz: (15 + 4/n)/(5 − 1/n). @@ Делим на n: (15 + 4/n)/(5 − 1/n).', 'Limit: 15/5 = 3. @@ Предел: 15/5 = 3.'],
              'Ozod hadlar nisbatini olish. @@ Берут отношение свободных членов.',
              'n ga bo‘ling. @@ Разделите на n.', ok=lambda: at_infinity(lambda k: (15 * k + 4) / (5 * k - 1))),
        ]),
        lesson(2, 'calc-function-limit', 'Funksiya limiti va noaniqliklar @@ Предел функции и неопределённости', [
            'x → a da f(x) → b bo‘lsa, b funksiyaning limiti deyiladi: x a ga yetarlicha yaqin bo‘lganda f(x) b ga istalgancha yaqin bo‘ladi. a nuqtaning o‘zida funksiya aniqlanmagan bo‘lishi mumkin. @@ Если при x → a значения f(x) → b, то b называют пределом функции: при x, достаточно близком к a, f(x) сколь угодно близко к b. В самой точке a функция может быть не определена.',
            'Chap (x → a − 0) va o‘ng (x → a + 0) limitlar mavjud va teng bo‘lsagina limit mavjud. @@ Предел существует тогда и только тогда, когда левый (x → a − 0) и правый (x → a + 0) пределы существуют и равны.',
            'Avval x = a ni qo‘yib ko‘ring. 0/0 noaniqlik chiqsa, surat va maxrajni ko‘paytuvchilarga ajrating yoki ildizli ifodani qo‘shmasiga ko‘paytiring. @@ Сначала подставьте x = a. Если получается неопределённость 0/0, разложите числитель и знаменатель на множители или домножьте на сопряжённое выражение.',
            'x → ∞ da ∞/∞ noaniqlik eng katta darajaga bo‘lish bilan ochiladi. @@ Неопределённость ∞/∞ при x → ∞ раскрывают делением на старшую степень.',
        ], 'lim (x² − 4)/(x − 2) ni toping (x → 2). @@ Найдите lim (x² − 4)/(x − 2) при x → 2.', [
            '0/0 noaniqlik: x² − 4 = (x − 2)(x + 2). @@ Неопределённость 0/0: x² − 4 = (x − 2)(x + 2).',
            'Qisqartirgach x + 2 qoladi, limit 4. @@ После сокращения остаётся x + 2, предел равен 4.',
        ], '4', [
            n('lim (x² − 9)/(x − 3) ni hisoblang (x → 3). @@ Вычислите lim (x² − 9)/(x − 3) при x → 3.', 6, [
                'x² − 9 = (x − 3)(x + 3). @@ x² − 9 = (x − 3)(x + 3).', 'Limit x + 3 → 6. @@ Предел x + 3 → 6.'],
              '0/0 ni 0 deb hisoblash. @@ Считают 0/0 равным 0.',
              'Suratni ko‘paytuvchilarga ajrating. @@ Разложите числитель на множители.', ok=lambda: limit(lambda x: (x * x - 9) / (x - 3), 3)),
            n('lim (√(x + 4) − 2)/x ni hisoblang (x → 0). Javobni kasr ko‘rinishida yozing. @@ Вычислите lim (√(x + 4) − 2)/x при x → 0. Ответ запишите дробью.', '1/4', [
                'Qo‘shmasiga ko‘paytiramiz: x/(x(√(x + 4) + 2)). @@ Домножаем на сопряжённое: x/(x(√(x + 4) + 2)).',
                '1/(√4 + 2) = 1/4. @@ 1/(√4 + 2) = 1/4.'],
              'Limitni 0 deb olish. @@ Берут предел равным 0.',
              'Ildizli ifodaning qo‘shmasidan foydalaning. @@ Используйте сопряжённое выражение.', ok=lambda: limit(lambda x: (sqrt(x + 4) - 2) / x, 0)),
            n('lim (x² + 4x − 5)/(x − 1) ni hisoblang (x → 1). @@ Вычислите lim (x² + 4x − 5)/(x − 1) при x → 1.', 6, [
                'x² + 4x − 5 = (x − 1)(x + 5). @@ x² + 4x − 5 = (x − 1)(x + 5).', 'x + 5 → 6. @@ x + 5 → 6.'],
              '0/0 ni 0 deb hisoblash. @@ Считают 0/0 равным 0.',
              'Kvadrat uchhadni ajrating. @@ Разложите квадратный трёхчлен.', ok=lambda: limit(lambda x: (x * x + 4 * x - 5) / (x - 1), 1)),
            n('lim (x² + 5x − 14)/(x − 2) ni hisoblang (x → 2). @@ Вычислите lim (x² + 5x − 14)/(x − 2) при x → 2.', 9, [
                'x² + 5x − 14 = (x − 2)(x + 7). @@ x² + 5x − 14 = (x − 2)(x + 7).', 'x + 7 → 9. @@ x + 7 → 9.'],
              '0/0 ni 0 deb hisoblash. @@ Считают 0/0 равным 0.',
              'Kvadrat uchhadni ajrating. @@ Разложите квадратный трёхчлен.', ok=lambda: limit(lambda x: (x * x + 5 * x - 14) / (x - 2), 2)),
        ], needs=['calc-sequence-limit']),
        lesson(3, 'calc-remarkable-limits', 'Ajoyib limitlar va ekvivalentlar @@ Замечательные пределы и эквивалентности', [
            'Birinchi ajoyib limit: x → 0 da sin x / x → 1 (x radianlarda). @@ Первый замечательный предел: при x → 0 sin x / x → 1 (x в радианах).',
            'Ikkinchi ajoyib limit: n → ∞ da (1 + 1/n)ⁿ → e ≈ 2,718. @@ Второй замечательный предел: при n → ∞ (1 + 1/n)ⁿ → e ≈ 2,718.',
            'x → 0 da ekvivalentlar: sin x ~ x, tg x ~ x, ln(1 + x) ~ x, eˣ − 1 ~ x, 1 − cos x ~ x²/2. @@ Эквивалентности при x → 0: sin x ~ x, tg x ~ x, ln(1 + x) ~ x, eˣ − 1 ~ x, 1 − cos x ~ x²/2.',
            'Ekvivalent bilan almashtirish faqat ko‘paytma va bo‘linmada xavfsiz; yig‘indi yoki ayirmada bosh hadlar qisqarib ketishi mumkin. @@ Замена на эквивалентную безопасна только в произведении и частном; в сумме или разности главные члены могут сократиться.',
        ], 'lim sin 3x / x ni toping (x → 0). @@ Найдите lim sin 3x / x при x → 0.', [
            'sin 3x ~ 3x. @@ sin 3x ~ 3x.', '3x/x = 3. @@ 3x/x = 3.',
        ], '3', [
            n('lim sin 5x / x ni hisoblang (x → 0). @@ Вычислите lim sin 5x / x при x → 0.', 5, [
                'sin 5x ~ 5x. @@ sin 5x ~ 5x.', '5x/x = 5. @@ 5x/x = 5.'],
              'Javobni 1 deb yozish. @@ Пишут ответ 1.',
              'Sinus argumentiga ekvivalent qo‘llang. @@ Примените эквивалентность к аргументу синуса.', ok=lambda: limit(lambda x: sin(5 * x) / x, 0)),
            n('lim (1 − cos 4x)/x² ni hisoblang (x → 0). @@ Вычислите lim (1 − cos 4x)/x² при x → 0.', 8, [
                '1 − cos 4x ~ (4x)²/2 = 8x². @@ 1 − cos 4x ~ (4x)²/2 = 8x².', '8x²/x² = 8. @@ 8x²/x² = 8.'],
              'Argumentni kvadratga oshirishni unutish. @@ Забывают возвести аргумент в квадрат.',
              '1 − cos t ~ t²/2 bo‘lib, t = 4x. @@ 1 − cos t ~ t²/2, где t = 4x.', ok=lambda: limit(lambda x: (1 - cos(4 * x)) / x ** 2, 0, h=1e-3)),
            n('lim tg 6x / sin 2x ni hisoblang (x → 0). @@ Вычислите lim tg 6x / sin 2x при x → 0.', 3, [
                'tg 6x ~ 6x, sin 2x ~ 2x. @@ tg 6x ~ 6x, sin 2x ~ 2x.', '6x/2x = 3. @@ 6x/2x = 3.'],
              'Argument koeffitsientlarini ayirish. @@ Вычитают коэффициенты аргументов.',
              'Ikkala funksiyani ekvivalenti bilan almashtiring. @@ Замените обе функции эквивалентными.', ok=lambda: limit(lambda x: tan(6 * x) / sin(2 * x), 0)),
            n('lim ln(1 + 8x)/(e²ˣ − 1) ni hisoblang (x → 0). @@ Вычислите lim ln(1 + 8x)/(e²ˣ − 1) при x → 0.', 4, [
                'ln(1 + 8x) ~ 8x, e²ˣ − 1 ~ 2x. @@ ln(1 + 8x) ~ 8x, e²ˣ − 1 ~ 2x.', '8x/2x = 4. @@ 8x/2x = 4.'],
              'Argument koeffitsientlarini ayirish. @@ Вычитают коэффициенты аргументов.',
              'Ikkala funksiyani ekvivalenti bilan almashtiring. @@ Замените обе функции эквивалентными.', ok=lambda: limit(lambda x: log(1 + 8 * x) / (exp(2 * x) - 1), 0)),
        ], needs=['calc-function-limit']),
        lesson(4, 'calc-continuity', 'Uzluksizlik va uzilish nuqtalari @@ Непрерывность и точки разрыва', [
            'f funksiya x₀ nuqtada uzluksiz, agar: f(x₀) aniqlangan, x → x₀ da limit mavjud va limit f(x₀) ga teng. @@ Функция f непрерывна в точке x₀, если f(x₀) определено, существует предел при x → x₀ и он равен f(x₀).',
            'Tuzatib bo‘ladigan uzilish: chap va o‘ng limitlar teng, lekin f(x₀) yo‘q yoki boshqacha. 1-tur (sakrash): chekli chap va o‘ng limitlar har xil. 2-tur: bir tomonlama limitlardan biri cheksiz yoki mavjud emas. @@ Устранимый разрыв: левый и правый пределы равны, но f(x₀) нет или отличается. Разрыв 1-го рода (скачок): конечные односторонние пределы различны. 2-го рода: один из односторонних пределов бесконечен или не существует.',
            'Bo‘lak-bo‘lak berilgan funksiya ulanish nuqtasida uzluksiz bo‘lishi uchun ikkala formula shu nuqtada bir xil qiymat berishi kerak. @@ Чтобы кусочно заданная функция была непрерывна в точке стыка, обе формулы должны давать там одно значение.',
            'Kesmada uzluksiz funksiya eng katta va eng kichik qiymatiga erishadi hamda oraliq qiymatlarning barchasini qabul qiladi. @@ Непрерывная на отрезке функция достигает наибольшего и наименьшего значения и принимает все промежуточные.',
        ], 'f(x) = (x² − 1)/(x − 1) funksiyaning x = 1 dagi uzilishi qanday tuzatiladi? @@ Как устранить разрыв функции f(x) = (x² − 1)/(x − 1) в точке x = 1?', [
            'x ≠ 1 da f(x) = x + 1. @@ При x ≠ 1 имеем f(x) = x + 1.',
            'Limit 2 ga teng, demak f(1) = 2 deb olinadi. @@ Предел равен 2, значит полагают f(1) = 2.',
        ], 'f(1) = 2', [
            n('f(x) = (x² − 25)/(x − 5), x ≠ 5, va f(5) = a. a ning qanday qiymatida f uzluksiz? @@ f(x) = (x² − 25)/(x − 5) при x ≠ 5 и f(5) = a. При каком a функция f непрерывна?', 10, [
                'x ≠ 5 da f(x) = x + 5. @@ При x ≠ 5 f(x) = x + 5.', 'Limit 10, demak a = 10. @@ Предел равен 10, значит a = 10.'],
              'a = 0 deb olish. @@ Берут a = 0.',
              'Uzluksizlik limit va qiymat tengligini talab qiladi. @@ Непрерывность требует равенства предела и значения.', ok=lambda: limit(lambda x: (x * x - 25) / (x - 5), 5)),
            s('f(x) = |x|/x funksiyaning x = 0 dagi uzilishi qaysi turga kiradi? @@ К какому типу относится разрыв функции f(x) = |x|/x в точке x = 0?', [
                ('1-tur (sakrash) @@ 1-го рода (скачок)', 'Chap limit −1, o‘ng limit 1: chekli va har xil. @@ Левый предел −1, правый 1: конечны и различны.'),
                ('Tuzatib bo‘ladigan @@ Устранимый', 'Buning uchun chap va o‘ng limitlar teng bo‘lishi kerak. @@ Для этого пределы слева и справа должны быть равны.'),
                ('2-tur @@ 2-го рода', '2-turda limit cheksiz yoki mavjud emas. @@ При 2-м роде предел бесконечен или не существует.'),
            ], ['x > 0 da f = 1, x < 0 da f = −1. @@ При x > 0 f = 1, при x < 0 f = −1.',
                'Chekli sakrash bor. @@ Есть конечный скачок.'],
              'Har qanday aniqlanmagan nuqtani tuzatib bo‘ladi deb o‘ylash. @@ Считают любую неопределённую точку устранимой.',
              'Chap va o‘ng limitlarni alohida hisoblang. @@ Вычислите пределы слева и справа отдельно.',
              ok=lambda: limit(lambda x: abs(x) / x, 0, 1) != limit(lambda x: abs(x) / x, 0, -1)),
            n('f(x) = kx + 1 (x ≤ 2) va f(x) = x² + 3 (x > 2). k ning qanday qiymatida f uzluksiz? @@ f(x) = kx + 1 (x ≤ 2) и f(x) = x² + 3 (x > 2). При каком k функция f непрерывна?', 3, [
                'x = 2 da: 2k + 1 = 2² + 3 = 7. @@ При x = 2: 2k + 1 = 2² + 3 = 7.', 'k = 3. @@ k = 3.'],
              'Faqat bitta formulaga qo‘yish. @@ Подставляют только в одну формулу.',
              'Ulanish nuqtasida ikkala qiymatni tenglang. @@ Приравняйте оба значения в точке стыка.', ok=lambda: (2 ** 2 + 3 - 1) / 2),
            n('f(x) = kx − 2 (x ≤ 3) va f(x) = x² + 1 (x > 3). k ning qanday qiymatida f uzluksiz? @@ f(x) = kx − 2 (x ≤ 3) и f(x) = x² + 1 (x > 3). При каком k функция f непрерывна?', 4, [
                'x = 3 da: 3k − 2 = 3² + 1 = 10. @@ При x = 3: 3k − 2 = 3² + 1 = 10.', 'k = 4. @@ k = 4.'],
              'Faqat bitta formulaga qo‘yish. @@ Подставляют только в одну формулу.',
              'Ulanish nuqtasida ikkala qiymatni tenglang. @@ Приравняйте оба значения в точке стыка.', ok=lambda: (3 ** 2 + 1 + 2) / 3),
        ], needs=['calc-remarkable-limits']),
        lesson(5, 'calc-polar-conics', 'Qutb koordinatalari va ikkinchi tartibli chiziqlar @@ Полярные координаты и кривые второго порядка', [
            'Qutb koordinatalari (r, φ): r — qutbgacha masofa, φ — qutb o‘qidan burchak. Bog‘lanish: x = r cos φ, y = r sin φ, r = √(x² + y²), tg φ = y/x (chorakni hisobga olib). @@ Полярные координаты (r, φ): r — расстояние до полюса, φ — угол от полярной оси. Связь: x = r cos φ, y = r sin φ, r = √(x² + y²), tg φ = y/x (с учётом четверти).',
            'Aylana: (x − a)² + (y − b)² = R². Umumiy ko‘rinishdagi tenglamada to‘la kvadrat ajratiladi. @@ Окружность: (x − a)² + (y − b)² = R². В уравнении общего вида выделяют полные квадраты.',
            'Ellips: x²/a² + y²/b² = 1 (a > b), fokuslar (±c, 0), c² = a² − b². Giperbola: x²/a² − y²/b² = 1, c² = a² + b². @@ Эллипс: x²/a² + y²/b² = 1 (a > b), фокусы (±c, 0), c² = a² − b². Гипербола: x²/a² − y²/b² = 1, c² = a² + b².',
            'Parabola y² = 2px: fokusi (p/2, 0), direktrisasi x = −p/2. @@ Парабола y² = 2px: фокус (p/2, 0), директриса x = −p/2.',
        ], '(1, √3) nuqtaning qutb koordinatalarini toping. @@ Найдите полярные координаты точки (1, √3).', [
            'r = √(1 + 3) = 2. @@ r = √(1 + 3) = 2.', 'tg φ = √3, nuqta 1-chorakda: φ = π/3. @@ tg φ = √3, точка в 1-й четверти: φ = π/3.',
        ], '(2, π/3)', [
            n('(6, 8) nuqtaning qutb radiusi r nechaga teng? @@ Чему равен полярный радиус r точки (6, 8)?', 10, [
                'r = √(6² + 8²). @@ r = √(6² + 8²).', '√100 = 10. @@ √100 = 10.'],
              'Koordinatalarni shunchaki qo‘shish. @@ Просто складывают координаты.',
              'Pifagor teoremasidan foydalaning. @@ Используйте теорему Пифагора.', ok=lambda: sqrt(6 ** 2 + 8 ** 2)),
            n('x²/25 + y²/9 = 1 ellips uchun c (markazdan fokusgacha masofa) nechaga teng? @@ Чему равно c (расстояние от центра до фокуса) для эллипса x²/25 + y²/9 = 1?', 4, [
                'a² = 25, b² = 9. @@ a² = 25, b² = 9.', 'c² = 25 − 9 = 16, c = 4. @@ c² = 25 − 9 = 16, c = 4.'],
              'c² = a² + b² deb olish. @@ Берут c² = a² + b².',
              'Ellipsda c² = a² − b². @@ Для эллипса c² = a² − b².', ok=lambda: sqrt(25 - 9)),
            n('x² + y² − 6x + 8y = 0 aylananing radiusi nechaga teng? @@ Чему равен радиус окружности x² + y² − 6x + 8y = 0?', 5, [
                '(x − 3)² + (y + 4)² = 9 + 16. @@ (x − 3)² + (y + 4)² = 9 + 16.', 'R² = 25, R = 5. @@ R² = 25, R = 5.'],
              'R² ni radius deb yozish. @@ Пишут R² вместо радиуса.',
              'To‘la kvadrat ajrating. @@ Выделите полные квадраты.', ok=lambda: sqrt(3 ** 2 + 4 ** 2)),
            n('x² + y² + 10x − 24y = 0 aylananing radiusi nechaga teng? @@ Чему равен радиус окружности x² + y² + 10x − 24y = 0?', 13, [
                '(x + 5)² + (y − 12)² = 25 + 144. @@ (x + 5)² + (y − 12)² = 25 + 144.', 'R² = 169, R = 13. @@ R² = 169, R = 13.'],
              'R² ni radius deb yozish. @@ Пишут R² вместо радиуса.',
              'To‘la kvadrat ajrating. @@ Выделите полные квадраты.', ok=lambda: sqrt(5 ** 2 + 12 ** 2)),
        ], needs=['calc-continuity']),
    ])
