"""Hisob, 1st semester, lectures 11-13, 15 and 16 (lecture 14 has no file)."""
from authoring import lesson, module, n
from calc_common import cos, exp, integral, limit, pi, sin


def residue(top, a, b):
    """A in top(x)/((x - a)(x - b)) = A/(x - a) + B/(x - b)."""
    return limit(lambda x: top(x) / (x - b), a)


def build():
    return module('calc-integrals', 'hisob', 1, 3,
                  'Hisob 1: aniqmas va aniq integral @@ Вычисление 1: неопределённый и определённый интеграл',
                  ['math'], lessons=[
        lesson(11, 'calc-antiderivative', 'Boshlang‘ich funksiya va integrallash usullari @@ Первообразная и методы интегрирования', [
            'F′(x) = f(x) bo‘lsa, F — f ning boshlang‘ich funksiyasi. Barcha boshlang‘ich funksiyalar F(x) + C ko‘rinishida: ∫f(x)dx = F(x) + C. @@ Если F′(x) = f(x), то F — первообразная f. Все первообразные имеют вид F(x) + C: ∫f(x)dx = F(x) + C.',
            'Jadval: ∫xⁿdx = xⁿ⁺¹/(n + 1) + C (n ≠ −1), ∫dx/x = ln|x| + C, ∫eˣdx = eˣ + C, ∫cos x dx = sin x + C, ∫sin x dx = −cos x + C. @@ Таблица: ∫xⁿdx = xⁿ⁺¹/(n + 1) + C (n ≠ −1), ∫dx/x = ln|x| + C, ∫eˣdx = eˣ + C, ∫cos x dx = sin x + C, ∫sin x dx = −cos x + C.',
            'O‘zgaruvchini almashtirish: u = g(x) bo‘lsa, ∫f(g(x))g′(x)dx = ∫f(u)du. @@ Замена переменной: при u = g(x) имеем ∫f(g(x))g′(x)dx = ∫f(u)du.',
            'Bo‘laklab integrallash: ∫u dv = uv − ∫v du. O‘zgarmas C ni topish uchun F ning bitta qiymati kerak. @@ Интегрирование по частям: ∫u dv = uv − ∫v du. Чтобы найти постоянную C, нужно одно значение F.',
        ], '∫2x(x² + 1)³dx integralni toping. @@ Найдите интеграл ∫2x(x² + 1)³dx.', [
            'u = x² + 1, du = 2x dx. @@ u = x² + 1, du = 2x dx.',
            '∫u³du = u⁴/4 + C. @@ ∫u³du = u⁴/4 + C.',
        ], '(x² + 1)⁴/4 + C', [
            n('F′(x) = 2x + 3 va F(0) = 1. F(2) nechaga teng? @@ F′(x) = 2x + 3 и F(0) = 1. Чему равно F(2)?', 11, [
                'F = x² + 3x + C, C = 1. @@ F = x² + 3x + C, C = 1.', 'F(2) = 4 + 6 + 1 = 11. @@ F(2) = 4 + 6 + 1 = 11.'],
              'C ni hisobga olmaslik. @@ Не учитывают C.',
              'Avval C ni F(0) dan toping. @@ Сначала найдите C по F(0).', ok=lambda: 1 + integral(lambda x: 2 * x + 3, 0, 2)),
            n('F′(x) = x·eˣ va F(0) = −1. F(1) nechaga teng? @@ F′(x) = x·eˣ и F(0) = −1. Чему равно F(1)?', 0, [
                'Bo‘laklab: F = (x − 1)eˣ + C. @@ По частям: F = (x − 1)eˣ + C.', 'F(0) = −1 dan C = 0; F(1) = 0. @@ Из F(0) = −1 получаем C = 0; F(1) = 0.'],
              'Ko‘paytuvchilarni alohida integrallash. @@ Интегрируют множители по отдельности.',
              'u = x, dv = eˣdx deb oling. @@ Возьмите u = x, dv = eˣdx.', ok=lambda: -1 + integral(lambda x: x * exp(x), 0, 1)),
            n('F′(x) = 3x² va F(1) = 5. F(2) nechaga teng? @@ F′(x) = 3x² и F(1) = 5. Чему равно F(2)?', 12, [
                'F = x³ + C, C = 4. @@ F = x³ + C, C = 4.', 'F(2) = 8 + 4 = 12. @@ F(2) = 8 + 4 = 12.'],
              'C ni 5 deb olish. @@ Берут C = 5.',
              'C ni berilgan qiymatdan toping. @@ Найдите C по данному значению.', ok=lambda: 5 + integral(lambda x: 3 * x * x, 1, 2)),
            n('F′(x) = 4x³ va F(1) = 3. F(2) nechaga teng? @@ F′(x) = 4x³ и F(1) = 3. Чему равно F(2)?', 18, [
                'F = x⁴ + C, C = 2. @@ F = x⁴ + C, C = 2.', 'F(2) = 16 + 2 = 18. @@ F(2) = 16 + 2 = 18.'],
              'C ni 3 deb olish. @@ Берут C = 3.',
              'C ni berilgan qiymatdan toping. @@ Найдите C по данному значению.', ok=lambda: 3 + integral(lambda x: 4 * x ** 3, 1, 2)),
        ]),
        lesson(12, 'calc-rational-integrals', 'Ratsional funksiyalarni integrallash @@ Интегрирование рациональных функций', [
            'Ratsional kasr — ikki ko‘phad nisbati. Surat darajasi maxrajnikidan kichik bo‘lmasa, avval butun qism ajratiladi. @@ Рациональная дробь — отношение двух многочленов. Если степень числителя не меньше степени знаменателя, сначала выделяют целую часть.',
            'To‘g‘ri kasr sodda kasrlarga yoyiladi: (px + q)/((x − a)(x − b)) = A/(x − a) + B/(x − b). @@ Правильную дробь раскладывают на простейшие: (px + q)/((x − a)(x − b)) = A/(x − a) + B/(x − b).',
            'A ni topish uchun ikkala tomonni (x − a) ga ko‘paytirib, x = a qo‘yiladi. @@ Чтобы найти A, умножают обе части на (x − a) и подставляют x = a.',
            'Sodda integrallar: ∫dx/(x − a) = ln|x − a| + C, ∫dx/(x² + a²) = (1/a) arctg(x/a) + C. @@ Простейшие интегралы: ∫dx/(x − a) = ln|x − a| + C, ∫dx/(x² + a²) = (1/a) arctg(x/a) + C.',
        ], '1/(x² − 1) ni sodda kasrlarga yoying. @@ Разложите 1/(x² − 1) на простейшие дроби.', [
            'x² − 1 = (x − 1)(x + 1). @@ x² − 1 = (x − 1)(x + 1).',
            'A = 1/2, B = −1/2. @@ A = 1/2, B = −1/2.',
        ], '(1/2)/(x − 1) − (1/2)/(x + 1)', [
            n('1/((x − 1)(x + 2)) = A/(x − 1) + B/(x + 2) yoyilmada A ni toping. Javobni kasr ko‘rinishida yozing. @@ Найдите A в разложении 1/((x − 1)(x + 2)) = A/(x − 1) + B/(x + 2). Ответ запишите дробью.', '1/3', [
                '(x − 1) ga ko‘paytirib, x = 1 qo‘yamiz. @@ Умножаем на (x − 1) и подставляем x = 1.', 'A = 1/(1 + 2) = 1/3. @@ A = 1/(1 + 2) = 1/3.'],
              'x = −2 qo‘yib B ni topib qo‘yish. @@ Подставляют x = −2 и находят B.',
              'A uchun x = 1 nuqtani oling. @@ Для A возьмите x = 1.', ok=lambda: residue(lambda x: 1, 1, -2)),
            n('(5x − 1)/((x − 2)(x + 1)) = A/(x − 2) + B/(x + 1) yoyilmada A ni toping. @@ Найдите A в разложении (5x − 1)/((x − 2)(x + 1)) = A/(x − 2) + B/(x + 1).', 3, [
                'x = 2: A = (5·2 − 1)/(2 + 1). @@ x = 2: A = (5·2 − 1)/(2 + 1).', 'A = 9/3 = 3. @@ A = 9/3 = 3.'],
              'Suratga x ni qo‘yishni unutish. @@ Забывают подставить x в числитель.',
              'x = 2 ni surat va qolgan ko‘paytuvchiga qo‘ying. @@ Подставьте x = 2 в числитель и второй множитель.', ok=lambda: residue(lambda x: 5 * x - 1, 2, -1)),
            n('(3x + 5)/((x − 1)(x + 3)) = A/(x − 1) + B/(x + 3) yoyilmada A ni toping. @@ Найдите A в разложении (3x + 5)/((x − 1)(x + 3)) = A/(x − 1) + B/(x + 3).', 2, [
                'x = 1: A = (3 + 5)/(1 + 3). @@ x = 1: A = (3 + 5)/(1 + 3).', 'A = 2. @@ A = 2.'],
              'B ni topib qo‘yish. @@ Находят B вместо A.',
              'A uchun x = 1 nuqtani oling. @@ Для A возьмите x = 1.', ok=lambda: residue(lambda x: 3 * x + 5, 1, -3)),
            n('(8x + 2)/((x − 2)(x + 4)) = A/(x − 2) + B/(x + 4) yoyilmada A ni toping. @@ Найдите A в разложении (8x + 2)/((x − 2)(x + 4)) = A/(x − 2) + B/(x + 4).', 3, [
                'x = 2: A = (16 + 2)/(2 + 4). @@ x = 2: A = (16 + 2)/(2 + 4).', 'A = 3. @@ A = 3.'],
              'B ni topib qo‘yish. @@ Находят B вместо A.',
              'A uchun x = 2 nuqtani oling. @@ Для A возьмите x = 2.', ok=lambda: residue(lambda x: 8 * x + 2, 2, -4)),
        ], needs=['calc-antiderivative']),
        lesson(13, 'calc-trig-integrals', 'Trigonometrik funksiyalarni integrallash @@ Интегрирование тригонометрических функций', [
            'sinᵐx·cosⁿx: daraja toq bo‘lsa, bitta ko‘paytuvchini ajratib, u = sin x yoki u = cos x almashtirish qilinadi. @@ sinᵐx·cosⁿx: если степень нечётна, отделяют один множитель и делают замену u = sin x или u = cos x.',
            'Juft darajalar pasaytiriladi: sin²x = (1 − cos 2x)/2, cos²x = (1 + cos 2x)/2. @@ Чётные степени понижают: sin²x = (1 − cos 2x)/2, cos²x = (1 + cos 2x)/2.',
            'Ko‘paytmalar yig‘indiga o‘tkaziladi: sin a·cos b = (sin(a − b) + sin(a + b))/2. @@ Произведения переводят в сумму: sin a·cos b = (sin(a − b) + sin(a + b))/2.',
            'Universal almashtirish t = tg(x/2): sin x = 2t/(1 + t²), cos x = (1 − t²)/(1 + t²), dx = 2dt/(1 + t²). @@ Универсальная подстановка t = tg(x/2): sin x = 2t/(1 + t²), cos x = (1 − t²)/(1 + t²), dx = 2dt/(1 + t²).',
        ], '∫cos³x dx integralni toping. @@ Найдите интеграл ∫cos³x dx.', [
            'cos³x = (1 − sin²x)·cos x. @@ cos³x = (1 − sin²x)·cos x.',
            'u = sin x: ∫(1 − u²)du = u − u³/3 + C. @@ u = sin x: ∫(1 − u²)du = u − u³/3 + C.',
        ], 'sin x − sin³x/3 + C', [
            n('F′(x) = sin²x·cos x va F(0) = 0. F(π/2) nechaga teng? Javobni kasr ko‘rinishida yozing. @@ F′(x) = sin²x·cos x и F(0) = 0. Чему равно F(π/2)? Ответ запишите дробью.', '1/3', [
                'u = sin x: F = sin³x/3. @@ u = sin x: F = sin³x/3.', 'F(π/2) = 1/3. @@ F(π/2) = 1/3.'],
              'Darajani oshirgach unga bo‘lishni unutish. @@ Забывают разделить на новую степень.',
              'u = sin x almashtirishini qiling. @@ Сделайте замену u = sin x.', ok=lambda: integral(lambda x: sin(x) ** 2 * cos(x), 0, pi / 2)),
            n('F′(x) = sin³x va F(0) = 0. F(π/2) nechaga teng? Javobni kasr ko‘rinishida yozing. @@ F′(x) = sin³x и F(0) = 0. Чему равно F(π/2)? Ответ запишите дробью.', '2/3', [
                'sin³x = (1 − cos²x)·sin x, F = −cos x + cos³x/3 + 2/3. @@ sin³x = (1 − cos²x)·sin x, F = −cos x + cos³x/3 + 2/3.', 'F(π/2) = 2/3. @@ F(π/2) = 2/3.'],
              'F(0) = 0 shartini unutish. @@ Забывают условие F(0) = 0.',
              'Bitta sin x ni ajrating. @@ Отделите один множитель sin x.', ok=lambda: integral(lambda x: sin(x) ** 3, 0, pi / 2)),
            n('F′(x) = cos³x·sin x va F(0) = 0. F(π/2) nechaga teng? Javobni kasr ko‘rinishida yozing. @@ F′(x) = cos³x·sin x и F(0) = 0. Чему равно F(π/2)? Ответ запишите дробью.', '1/4', [
                'u = cos x: F = (1 − cos⁴x)/4. @@ u = cos x: F = (1 − cos⁴x)/4.', 'F(π/2) = 1/4. @@ F(π/2) = 1/4.'],
              'du dagi minus ishorani yo‘qotish. @@ Теряют знак минус в du.',
              'u = cos x bo‘lsa, du = −sin x dx. @@ При u = cos x имеем du = −sin x dx.', ok=lambda: integral(lambda x: cos(x) ** 3 * sin(x), 0, pi / 2)),
            n('F′(x) = sin⁴x·cos x va F(0) = 0. F(π/2) nechaga teng? Javobni kasr ko‘rinishida yozing. @@ F′(x) = sin⁴x·cos x и F(0) = 0. Чему равно F(π/2)? Ответ запишите дробью.', '1/5', [
                'u = sin x: F = sin⁵x/5. @@ u = sin x: F = sin⁵x/5.', 'F(π/2) = 1/5. @@ F(π/2) = 1/5.'],
              'Darajani oshirgach unga bo‘lishni unutish. @@ Забывают разделить на новую степень.',
              'u = sin x almashtirishini qiling. @@ Сделайте замену u = sin x.', ok=lambda: integral(lambda x: sin(x) ** 4 * cos(x), 0, pi / 2)),
        ], needs=['calc-rational-integrals']),
        lesson(15, 'calc-definite-integral', 'Aniq integral va Nyuton-Leybnits formulasi @@ Определённый интеграл и формула Ньютона-Лейбница', [
            'Aniq integral — Riman yig‘indilarining limiti: kesma bo‘laklarga bo‘linadi, har bo‘lakda f(ξᵢ)·Δxᵢ olinadi va qo‘shiladi. @@ Определённый интеграл — предел сумм Римана: отрезок делят на части, на каждой берут f(ξᵢ)·Δxᵢ и складывают.',
            'Nyuton-Leybnits formulasi: ∫ₐᵇ f(x)dx = F(b) − F(a). @@ Формула Ньютона-Лейбница: ∫ₐᵇ f(x)dx = F(b) − F(a).',
            'Xossalar: chiziqlilik, kesma bo‘yicha qo‘shiluvchanlik, chegaralar almashsa ishora o‘zgaradi. @@ Свойства: линейность, аддитивность по отрезку, при перестановке пределов знак меняется.',
            'O‘rta qiymat haqidagi teorema: uzluksiz f uchun shunday c borki, ∫ₐᵇ f(x)dx = f(c)(b − a). f(c) — funksiyaning o‘rta qiymati. @@ Теорема о среднем: для непрерывной f есть такое c, что ∫ₐᵇ f(x)dx = f(c)(b − a). f(c) — среднее значение функции.',
        ], '∫₁² 3x²dx ni hisoblang. @@ Вычислите ∫₁² 3x²dx.', [
            'F(x) = x³. @@ F(x) = x³.', 'F(2) − F(1) = 8 − 1 = 7. @@ F(2) − F(1) = 8 − 1 = 7.',
        ], '7', [
            n('∫₀³ x²dx ni hisoblang. @@ Вычислите ∫₀³ x²dx.', 9, [
                'F = x³/3. @@ F = x³/3.', '27/3 − 0 = 9. @@ 27/3 − 0 = 9.'],
              '3 ga bo‘lishni unutish. @@ Забывают разделить на 3.',
              'Avval boshlang‘ich funksiyani toping. @@ Сначала найдите первообразную.', ok=lambda: integral(lambda x: x * x, 0, 3)),
            n('∫₁⁴ (2x − 1)dx ni hisoblang. @@ Вычислите ∫₁⁴ (2x − 1)dx.', 12, [
                'F = x² − x. @@ F = x² − x.', '(16 − 4) − (1 − 1) = 12. @@ (16 − 4) − (1 − 1) = 12.'],
              'Faqat F(4) ni hisoblash. @@ Вычисляют только F(4).',
              'F(b) − F(a) ni hisoblang. @@ Вычислите F(b) − F(a).', ok=lambda: integral(lambda x: 2 * x - 1, 1, 4)),
            n('f(x) = x² funksiyaning [0, 3] kesmadagi o‘rta qiymatini toping. @@ Найдите среднее значение f(x) = x² на отрезке [0, 3].', 3, [
                '∫₀³ x²dx = 9. @@ ∫₀³ x²dx = 9.', '9/3 = 3. @@ 9/3 = 3.'],
              'Integral qiymatini o‘rta qiymat deb yozish. @@ Принимают интеграл за среднее значение.',
              'Integralni kesma uzunligiga bo‘ling. @@ Разделите интеграл на длину отрезка.', ok=lambda: integral(lambda x: x * x, 0, 3) / 3),
            n('f(x) = 3x² funksiyaning [0, 4] kesmadagi o‘rta qiymatini toping. @@ Найдите среднее значение f(x) = 3x² на отрезке [0, 4].', 16, [
                '∫₀⁴ 3x²dx = 64. @@ ∫₀⁴ 3x²dx = 64.', '64/4 = 16. @@ 64/4 = 16.'],
              'Integral qiymatini o‘rta qiymat deb yozish. @@ Принимают интеграл за среднее значение.',
              'Integralni kesma uzunligiga bo‘ling. @@ Разделите интеграл на длину отрезка.', ok=lambda: integral(lambda x: 3 * x * x, 0, 4) / 4),
        ], needs=['calc-trig-integrals']),
        lesson(16, 'calc-areas', 'Aniq integralning tatbiqlari: yuzalar @@ Применения интеграла: площади', [
            '[a, b] da f(x) ≥ 0 bo‘lsa, egri chiziqli trapetsiya yuzi S = ∫ₐᵇ f(x)dx. f(x) ≤ 0 bo‘lsa, integralning moduli olinadi. @@ Если на [a, b] f(x) ≥ 0, площадь криволинейной трапеции S = ∫ₐᵇ f(x)dx. Если f(x) ≤ 0, берут модуль интеграла.',
            'Ikki egri chiziq orasidagi yuza: S = ∫ₐᵇ (f(x) − g(x))dx, bunda f(x) ≥ g(x). @@ Площадь между двумя кривыми: S = ∫ₐᵇ (f(x) − g(x))dx, где f(x) ≥ g(x).',
            'Chegaralar ko‘pincha chiziqlarning kesishish nuqtalari bo‘ladi: ular f(x) = g(x) tenglamadan topiladi. @@ Пределы часто являются точками пересечения: их находят из уравнения f(x) = g(x).',
            'Ox atrofida aylantirishdan hosil bo‘lgan jism hajmi: V = π∫ₐᵇ f²(x)dx. @@ Объём тела вращения вокруг Ox: V = π∫ₐᵇ f²(x)dx.',
        ], 'y = x², y = 0, x = 0, x = 3 chiziqlar bilan chegaralangan yuzani toping. @@ Найдите площадь, ограниченную y = x², y = 0, x = 0, x = 3.', [
            'S = ∫₀³ x²dx. @@ S = ∫₀³ x²dx.', 'S = 27/3 = 9. @@ S = 27/3 = 9.',
        ], '9', [
            n('y = x va y = x² chiziqlar orasidagi yuzani toping. Javobni kasr ko‘rinishida yozing. @@ Найдите площадь между y = x и y = x². Ответ запишите дробью.', '1/6', [
                'Kesishish: x = 0 va x = 1. @@ Пересечение: x = 0 и x = 1.', '∫₀¹ (x − x²)dx = 1/2 − 1/3 = 1/6. @@ ∫₀¹ (x − x²)dx = 1/2 − 1/3 = 1/6.'],
              'Qaysi funksiya yuqorida ekanini almashtirish. @@ Путают, какая функция выше.',
              'Avval kesishish nuqtalarini toping. @@ Сначала найдите точки пересечения.', ok=lambda: integral(lambda x: x - x * x, 0, 1)),
            n('y = 4 − x² va Ox o‘qi bilan chegaralangan yuzani toping. Javobni kasr ko‘rinishida yozing. @@ Найдите площадь, ограниченную y = 4 − x² и осью Ox. Ответ запишите дробью.', '32/3', [
                'Kesishish: x = ±2. @@ Пересечение: x = ±2.', '∫ (4 − x²)dx = 16 − 16/3 = 32/3. @@ ∫ (4 − x²)dx = 16 − 16/3 = 32/3.'],
              'Faqat 0 dan 2 gacha hisoblash. @@ Считают только от 0 до 2.',
              'Ikkala kesishish nuqtasini oling. @@ Возьмите обе точки пересечения.', ok=lambda: integral(lambda x: 4 - x * x, -2, 2)),
            n('y = 2x va y = x² chiziqlar orasidagi yuzani toping. Javobni kasr ko‘rinishida yozing. @@ Найдите площадь между y = 2x и y = x². Ответ запишите дробью.', '4/3', [
                'Kesishish: x = 0 va x = 2. @@ Пересечение: x = 0 и x = 2.', '4 − 8/3 = 4/3. @@ 4 − 8/3 = 4/3.'],
              'Chegaralarni noto‘g‘ri olish. @@ Неверно берут пределы.',
              'f(x) = g(x) tenglamani yeching. @@ Решите уравнение f(x) = g(x).', ok=lambda: integral(lambda x: 2 * x - x * x, 0, 2)),
            n('y = 3x va y = x² chiziqlar orasidagi yuzani toping. Javobni kasr ko‘rinishida yozing. @@ Найдите площадь между y = 3x и y = x². Ответ запишите дробью.', '9/2', [
                'Kesishish: x = 0 va x = 3. @@ Пересечение: x = 0 и x = 3.', '27/2 − 9 = 9/2. @@ 27/2 − 9 = 9/2.'],
              'Chegaralarni noto‘g‘ri olish. @@ Неверно берут пределы.',
              'f(x) = g(x) tenglamani yeching. @@ Решите уравнение f(x) = g(x).', ok=lambda: integral(lambda x: 3 * x - x * x, 0, 3)),
        ], needs=['calc-definite-integral']),
    ])
