"""Hisob, 1st semester, lectures 17-21."""
import cmath

from authoring import lesson, module, n, s
from calc_common import at_infinity, exp, improper, integral, log, series


def coefficient(f, k, radius=0.5, points=256):
    """Maclaurin coefficient by the Cauchy integral formula."""
    total = 0
    for i in range(points):
        z = radius * cmath.exp(2j * cmath.pi * i / points)
        total += f(z) / z ** k
    return (total / points).real


def root_at_zero(f):
    """Integral over (0, 1] of a function with an integrable singularity at 0, using x = t*t."""
    return integral(lambda t: 2 * t * f(t * t), 1e-9, 1)


def radius(ratio):
    """Radius of convergence from |a_n / a_(n+1)|."""
    return at_infinity(ratio)


def build():
    return module('calc-improper-series', 'hisob', 1, 4,
                  'Hisob 1: xosmas integrallar va qatorlar @@ Вычисление 1: несобственные интегралы и ряды',
                  ['math'], lessons=[
        lesson(17, 'calc-improper', 'Xosmas integrallar @@ Несобственные интегралы', [
            'Cheksiz chegarali xosmas integral limit orqali aniqlanadi: ∫ₐ^∞ f(x)dx = lim ∫ₐᵇ f(x)dx, b → ∞. Limit chekli bo‘lsa, integral yaqinlashadi. @@ Интеграл с бесконечным пределом определяется через предел: ∫ₐ^∞ f(x)dx = lim ∫ₐᵇ f(x)dx при b → ∞. Если предел конечен, интеграл сходится.',
            'Cheksiz funksiya uchun maxsus nuqtaga chapdan yoki o‘ngdan yaqinlashib, limit olinadi. @@ Для неограниченной функции к особой точке подходят слева или справа и берут предел.',
            '∫₁^∞ dx/xᵖ faqat p > 1 da yaqinlashadi; ∫₀¹ dx/xᵖ esa faqat p < 1 da. @@ ∫₁^∞ dx/xᵖ сходится только при p > 1, а ∫₀¹ dx/xᵖ — только при p < 1.',
            '∫|f| yaqinlashsa, integral absolyut yaqinlashuvchi; ∫f yaqinlashib, ∫|f| uzoqlashsa, shartli yaqinlashuvchi. @@ Если сходится ∫|f|, интеграл сходится абсолютно; если ∫f сходится, а ∫|f| расходится — условно.',
        ], '∫₁^∞ dx/x³ ni hisoblang. @@ Вычислите ∫₁^∞ dx/x³.', [
            '∫₁ᵇ x⁻³dx = 1/2 − 1/(2b²). @@ ∫₁ᵇ x⁻³dx = 1/2 − 1/(2b²).',
            'b → ∞ da limit 1/2. @@ При b → ∞ предел равен 1/2.',
        ], '1/2', [
            n('∫₁^∞ dx/x² ni hisoblang. @@ Вычислите ∫₁^∞ dx/x².', 1, [
                '∫₁ᵇ x⁻²dx = 1 − 1/b. @@ ∫₁ᵇ x⁻²dx = 1 − 1/b.', 'Limit 1. @@ Предел равен 1.'],
              'Cheksiz chegara borligi uchun integralni uzoqlashuvchi deb aytish. @@ Считают интеграл расходящимся только из-за бесконечного предела.',
              'Avval ∫₁ᵇ ni hisoblab, keyin limit oling. @@ Сначала вычислите ∫₁ᵇ, затем возьмите предел.', ok=lambda: improper(lambda x: x ** -2, 1)),
            n('∫₀¹ dx/√x ni hisoblang. @@ Вычислите ∫₀¹ dx/√x.', 2, [
                'Boshlang‘ich funksiya 2√x. @@ Первообразная 2√x.', 'lim (2 − 2√ε) = 2, ε → 0. @@ lim (2 − 2√ε) = 2 при ε → 0.'],
              '0 da funksiya cheksiz bo‘lgani uchun uzoqlashuvchi deyish. @@ Считают расходящимся из-за неограниченности в 0.',
              'p = 1/2 < 1 holatiga qarang. @@ Обратите внимание: p = 1/2 < 1.', ok=lambda: root_at_zero(lambda x: x ** -0.5)),
            n('∫₁^∞ dx/x⁴ ni hisoblang. Javobni kasr ko‘rinishida yozing. @@ Вычислите ∫₁^∞ dx/x⁴. Ответ запишите дробью.', '1/3', [
                'Boshlang‘ich funksiya −1/(3x³). @@ Первообразная −1/(3x³).', '0 − (−1/3) = 1/3. @@ 0 − (−1/3) = 1/3.'],
              'Darajani noto‘g‘ri o‘zgartirish. @@ Неверно изменяют показатель степени.',
              'x⁻⁴ ning boshlang‘ich funksiyasini toping. @@ Найдите первообразную x⁻⁴.', ok=lambda: improper(lambda x: x ** -4, 1)),
            n('∫₀^∞ e⁻⁵ˣdx ni hisoblang. Javobni kasr ko‘rinishida yozing. @@ Вычислите ∫₀^∞ e⁻⁵ˣdx. Ответ запишите дробью.', '1/5', [
                'Boshlang‘ich funksiya −e⁻⁵ˣ/5. @@ Первообразная −e⁻⁵ˣ/5.', '0 − (−1/5) = 1/5. @@ 0 − (−1/5) = 1/5.'],
              'Koeffitsiyentga bo‘lishni unutish. @@ Забывают разделить на коэффициент.',
              'e⁻⁵ˣ ni integrallaganda koeffitsiyentga bo‘linadi. @@ При интегрировании e⁻⁵ˣ делят на коэффициент.', ok=lambda: improper(lambda x: exp(-5 * x), 0)),
        ]),
        lesson(18, 'calc-number-series', 'Sonli qatorlar @@ Числовые ряды', [
            'Qator — u₁ + u₂ + … + uₙ + … ko‘rinishidagi cheksiz yig‘indi. Sₙ — dastlabki n ta had yig‘indisi; Sₙ chekli limitga ega bo‘lsa, qator yaqinlashadi va shu limit qator yig‘indisi. @@ Ряд — бесконечная сумма вида u₁ + u₂ + … + uₙ + …. Sₙ — сумма первых n членов; если Sₙ имеет конечный предел, ряд сходится и этот предел — сумма ряда.',
            'Geometrik qator a + aq + aq² + … faqat |q| < 1 da yaqinlashadi va yig‘indisi a/(1 − q). @@ Геометрический ряд a + aq + aq² + … сходится только при |q| < 1, его сумма a/(1 − q).',
            'Zaruriy shart: qator yaqinlashsa, uₙ → 0. Aksi to‘g‘ri emas: garmonik qator Σ1/n uzoqlashadi. @@ Необходимое условие: если ряд сходится, то uₙ → 0. Обратное неверно: гармонический ряд Σ1/n расходится.',
            'Ba’zi qatorlarda had ayirmaga yoyiladi: 1/(n(n + 1)) = 1/n − 1/(n + 1), va oraliq hadlar qisqaradi. @@ В некоторых рядах член раскладывается в разность: 1/(n(n + 1)) = 1/n − 1/(n + 1), и промежуточные слагаемые сокращаются.',
        ], 'Σ 1/(n(n + 1)), n = 1, 2, … yig‘indisini toping. @@ Найдите сумму Σ 1/(n(n + 1)), n = 1, 2, ….', [
            'Sₙ = 1 − 1/(n + 1). @@ Sₙ = 1 − 1/(n + 1).', 'n → ∞ da Sₙ → 1. @@ При n → ∞ Sₙ → 1.',
        ], '1', [
            n('1/2 + 1/4 + 1/8 + … qatorining yig‘indisini toping. @@ Найдите сумму ряда 1/2 + 1/4 + 1/8 + ….', 1, [
                'a = 1/2, q = 1/2. @@ a = 1/2, q = 1/2.', 'S = (1/2)/(1 − 1/2) = 1. @@ S = (1/2)/(1 − 1/2) = 1.'],
              'Cheksiz yig‘indi cheksiz bo‘ladi deb o‘ylash. @@ Считают, что бесконечная сумма бесконечна.',
              'Geometrik qator formulasidan foydalaning. @@ Используйте формулу геометрического ряда.', ok=lambda: series(lambda k: 0.5 ** k)),
            n('Σ (1/3)ⁿ, n = 0, 1, 2, … yig‘indisini toping. Javobni kasr ko‘rinishida yozing. @@ Найдите сумму Σ (1/3)ⁿ, n = 0, 1, 2, …. Ответ запишите дробью.', '3/2', [
                'a = 1, q = 1/3. @@ a = 1, q = 1/3.', 'S = 1/(1 − 1/3) = 3/2. @@ S = 1/(1 − 1/3) = 3/2.'],
              'n = 0 hadini tashlab ketish. @@ Пропускают член n = 0.',
              'Birinchi had n = 0 da nechaga teng? @@ Чему равен первый член при n = 0?', ok=lambda: series(lambda k: (1 / 3) ** k, 0)),
            n('Σ (2/5)ⁿ, n = 0, 1, 2, … yig‘indisini toping. Javobni kasr ko‘rinishida yozing. @@ Найдите сумму Σ (2/5)ⁿ, n = 0, 1, 2, …. Ответ запишите дробью.', '5/3', [
                'a = 1, q = 2/5. @@ a = 1, q = 2/5.', 'S = 1/(1 − 2/5) = 5/3. @@ S = 1/(1 − 2/5) = 5/3.'],
              'n = 0 hadini tashlab ketish. @@ Пропускают член n = 0.',
              'S = a/(1 − q) formulasini qo‘llang. @@ Примените формулу S = a/(1 − q).', ok=lambda: series(lambda k: 0.4 ** k, 0)),
            n('Σ (3/4)ⁿ, n = 0, 1, 2, … yig‘indisini toping. @@ Найдите сумму Σ (3/4)ⁿ, n = 0, 1, 2, ….', 4, [
                'a = 1, q = 3/4. @@ a = 1, q = 3/4.', 'S = 1/(1 − 3/4) = 4. @@ S = 1/(1 − 3/4) = 4.'],
              'n = 0 hadini tashlab ketish. @@ Пропускают член n = 0.',
              'S = a/(1 − q) formulasini qo‘llang. @@ Примените формулу S = a/(1 − q).', ok=lambda: series(lambda k: 0.75 ** k, 0)),
        ], needs=['calc-improper']),
        lesson(19, 'calc-convergence-tests', 'Yaqinlashish alomatlari @@ Признаки сходимости', [
            'Taqqoslash alomati: 0 ≤ uₙ ≤ vₙ bo‘lib, Σvₙ yaqinlashsa, Σuₙ ham yaqinlashadi. @@ Признак сравнения: если 0 ≤ uₙ ≤ vₙ и Σvₙ сходится, то сходится и Σuₙ.',
            'Dalamber: l = lim uₙ₊₁/uₙ. l < 1 da yaqinlashadi, l > 1 da uzoqlashadi, l = 1 da alomat javob bermaydi. Koshi alomatida l = lim ⁿ√uₙ olinadi. @@ Даламбер: l = lim uₙ₊₁/uₙ. При l < 1 ряд сходится, при l > 1 расходится, при l = 1 признак не даёт ответа. В признаке Коши берут l = lim ⁿ√uₙ.',
            'Integral alomat: musbat kamayuvchi f uchun Σf(n) va ∫₁^∞ f(x)dx bir vaqtda yaqinlashadi yoki uzoqlashadi. @@ Интегральный признак: для положительной убывающей f ряд Σf(n) и ∫₁^∞ f(x)dx сходятся или расходятся одновременно.',
            'Leybnits: ishorasi almashinuvchi qatorda hadlar moduli kamayib nolga intilsa, qator yaqinlashadi. Σ|uₙ| uzoqlashsa, yaqinlashish shartli. @@ Лейбниц: знакочередующийся ряд сходится, если модули членов убывают к нулю. Если Σ|uₙ| расходится, сходимость условная.',
        ], 'Σ n/3ⁿ qatorini Dalamber alomati bilan tekshiring. @@ Исследуйте ряд Σ n/3ⁿ по признаку Даламбера.', [
            'uₙ₊₁/uₙ = (n + 1)/(3n). @@ uₙ₊₁/uₙ = (n + 1)/(3n).', 'l = 1/3 < 1, qator yaqinlashadi. @@ l = 1/3 < 1, ряд сходится.',
        ], 'l = 1/3', [
            n('uₙ = n/2ⁿ uchun l = lim uₙ₊₁/uₙ ni toping. Javobni kasr ko‘rinishida yozing. @@ Найдите l = lim uₙ₊₁/uₙ для uₙ = n/2ⁿ. Ответ запишите дробью.', '1/2', [
                'uₙ₊₁/uₙ = (n + 1)/(2n). @@ uₙ₊₁/uₙ = (n + 1)/(2n).', 'l = 1/2. @@ l = 1/2.'],
              'Had limitini l deb olish. @@ Принимают предел члена за l.',
              'Keyingi hadni joriy hadga bo‘ling. @@ Разделите следующий член на текущий.', ok=lambda: at_infinity(lambda k: (k + 1) / (2 * k))),
            s('Σ (−1)ⁿ⁺¹/n qatori qanday yaqinlashadi? @@ Как сходится ряд Σ (−1)ⁿ⁺¹/n?', [
                ('Shartli yaqinlashadi @@ Сходится условно', 'Leybnits sharti bajariladi, modullar qatori esa garmonik. @@ Условие Лейбница выполнено, а ряд из модулей гармонический.'),
                ('Absolyut yaqinlashadi @@ Сходится абсолютно', 'Buning uchun Σ1/n yaqinlashishi kerak edi. @@ Для этого должен был бы сходиться Σ1/n.'),
                ('Uzoqlashadi @@ Расходится', 'Hadlar kamayib nolga intiladi, qator yaqinlashadi. @@ Члены убывают к нулю, ряд сходится.'),
            ], ['1/n kamayib nolga intiladi — Leybnits bo‘yicha yaqinlashadi. @@ 1/n убывает к нулю — по Лейбницу сходится.',
                'Σ1/n uzoqlashadi, demak yaqinlashish shartli. @@ Σ1/n расходится, значит сходимость условная.'],
              'Yaqinlashuvchi har qanday qatorni absolyut deb o‘ylash. @@ Считают любой сходящийся ряд абсолютно сходящимся.',
              'Modullardan tuzilgan qatorni alohida tekshiring. @@ Отдельно проверьте ряд из модулей.'),
            n('uₙ = n²/5ⁿ uchun l = lim uₙ₊₁/uₙ ni toping. Javobni kasr ko‘rinishida yozing. @@ Найдите l = lim uₙ₊₁/uₙ для uₙ = n²/5ⁿ. Ответ запишите дробью.', '1/5', [
                'uₙ₊₁/uₙ = (n + 1)²/(5n²). @@ uₙ₊₁/uₙ = (n + 1)²/(5n²).', 'l = 1/5. @@ l = 1/5.'],
              'Had limitini l deb olish. @@ Принимают предел члена за l.',
              'Keyingi hadni joriy hadga bo‘ling. @@ Разделите следующий член на текущий.', ok=lambda: at_infinity(lambda k: (k + 1) ** 2 / (5 * k * k))),
            n('uₙ = 3ⁿ/n⁴ uchun l = lim uₙ₊₁/uₙ ni toping. @@ Найдите l = lim uₙ₊₁/uₙ для uₙ = 3ⁿ/n⁴.', 3, [
                'uₙ₊₁/uₙ = 3n⁴/(n + 1)⁴. @@ uₙ₊₁/uₙ = 3n⁴/(n + 1)⁴.', 'l = 3. @@ l = 3.'],
              'Had limitini l deb olish. @@ Принимают предел члена за l.',
              'Keyingi hadni joriy hadga bo‘ling. @@ Разделите следующий член на текущий.', ok=lambda: at_infinity(lambda k: 3 * k ** 4 / (k + 1) ** 4)),
        ], needs=['calc-number-series']),
        lesson(20, 'calc-power-series', 'Funksional va darajali qatorlar @@ Функциональные и степенные ряды', [
            'Funksional qatorning hadlari funksiyalardan iborat. Qator yaqinlashadigan x lar to‘plami — yaqinlashish sohasi. @@ Члены функционального ряда — функции. Множество x, при которых ряд сходится, — область сходимости.',
            'Darajali qator Σaₙxⁿ. Abel teoremasi: x = x₀ da yaqinlashsa, barcha |x| < |x₀| da absolyut yaqinlashadi. @@ Степенной ряд Σaₙxⁿ. Теорема Абеля: если он сходится при x = x₀, то абсолютно сходится при всех |x| < |x₀|.',
            'Yaqinlashish radiusi R = lim |aₙ/aₙ₊₁| (limit mavjud bo‘lsa). |x| < R da yaqinlashadi, |x| > R da uzoqlashadi. @@ Радиус сходимости R = lim |aₙ/aₙ₊₁| (если предел существует). При |x| < R ряд сходится, при |x| > R расходится.',
            'Interval uchlari x = ±R alohida tekshiriladi. @@ Концы интервала x = ±R проверяют отдельно.',
        ], 'Σ xⁿ/n ning yaqinlashish radiusini toping. @@ Найдите радиус сходимости Σ xⁿ/n.', [
            '|aₙ/aₙ₊₁| = (n + 1)/n. @@ |aₙ/aₙ₊₁| = (n + 1)/n.', 'R = 1. @@ R = 1.',
        ], 'R = 1', [
            n('Σ xⁿ/3ⁿ qatorining yaqinlashish radiusi R nechaga teng? @@ Чему равен радиус сходимости R ряда Σ xⁿ/3ⁿ?', 3, [
                'aₙ = 1/3ⁿ. @@ aₙ = 1/3ⁿ.', 'R = aₙ/aₙ₊₁ = 3. @@ R = aₙ/aₙ₊₁ = 3.'],
              'Teskari nisbatni olib R = 1/3 deyish. @@ Берут обратное отношение и получают R = 1/3.',
              'R = lim |aₙ/aₙ₊₁|. @@ R = lim |aₙ/aₙ₊₁|.', ok=lambda: radius(lambda k: 3.0)),
            n('Σ n·4ⁿ·xⁿ qatorining yaqinlashish radiusini toping. Javobni kasr ko‘rinishida yozing. @@ Найдите радиус сходимости ряда Σ n·4ⁿ·xⁿ. Ответ запишите дробью.', '1/4', [
                '|aₙ/aₙ₊₁| = n/(4(n + 1)). @@ |aₙ/aₙ₊₁| = n/(4(n + 1)).', 'R = 1/4. @@ R = 1/4.'],
              'R = 4 deb olish. @@ Берут R = 4.',
              'Koeffitsiyentlar nisbatini aₙ/aₙ₊₁ tartibida oling. @@ Берите отношение коэффициентов в порядке aₙ/aₙ₊₁.', ok=lambda: radius(lambda k: k / (4 * (k + 1)))),
            n('Σ xⁿ/(n·6ⁿ) qatorining yaqinlashish radiusini toping. @@ Найдите радиус сходимости ряда Σ xⁿ/(n·6ⁿ).', 6, [
                '|aₙ/aₙ₊₁| = 6(n + 1)/n. @@ |aₙ/aₙ₊₁| = 6(n + 1)/n.', 'R = 6. @@ R = 6.'],
              'R = 1/6 deb olish. @@ Берут R = 1/6.',
              'aₙ/aₙ₊₁ limitini hisoblang. @@ Вычислите предел aₙ/aₙ₊₁.', ok=lambda: radius(lambda k: 6 * (k + 1) / k)),
            n('Σ 2ⁿxⁿ/(n + 1) qatorining yaqinlashish radiusini toping. Javobni kasr ko‘rinishida yozing. @@ Найдите радиус сходимости ряда Σ 2ⁿxⁿ/(n + 1). Ответ запишите дробью.', '1/2', [
                '|aₙ/aₙ₊₁| = (n + 2)/(2(n + 1)). @@ |aₙ/aₙ₊₁| = (n + 2)/(2(n + 1)).', 'R = 1/2. @@ R = 1/2.'],
              'R = 2 deb olish. @@ Берут R = 2.',
              'aₙ/aₙ₊₁ limitini hisoblang. @@ Вычислите предел aₙ/aₙ₊₁.', ok=lambda: radius(lambda k: (k + 2) / (2 * (k + 1)))),
        ], needs=['calc-convergence-tests']),
        lesson(21, 'calc-taylor', 'Teylor va Makloren qatorlari @@ Ряды Тейлора и Маклорена', [
            'Teylor qatori: f(x) = Σ f⁽ⁿ⁾(a)(x − a)ⁿ/n!. a = 0 bo‘lsa, Makloren qatori deyiladi. @@ Ряд Тейлора: f(x) = Σ f⁽ⁿ⁾(a)(x − a)ⁿ/n!. При a = 0 его называют рядом Маклорена.',
            'eˣ = 1 + x + x²/2! + x³/3! + …; sin x = x − x³/3! + x⁵/5! − …; cos x = 1 − x²/2! + x⁴/4! − …. @@ eˣ = 1 + x + x²/2! + x³/3! + …; sin x = x − x³/3! + x⁵/5! − …; cos x = 1 − x²/2! + x⁴/4! − ….',
            'ln(1 + x) = x − x²/2 + x³/3 − … (−1 < x ≤ 1). 1/(1 − x) = 1 + x + x² + … (|x| < 1). @@ ln(1 + x) = x − x²/2 + x³/3 − … (−1 < x ≤ 1). 1/(1 − x) = 1 + x + x² + … (|x| < 1).',
            'Qatorning dastlabki hadlari funksiyani taqribiy hisoblashda va limitlarni topishda ishlatiladi. @@ Первые члены ряда используют для приближённых вычислений и нахождения пределов.',
        ], 'e^(2x) ning Makloren qatorida x² oldidagi koeffitsiyentni toping. @@ Найдите коэффициент при x² в ряде Маклорена для e^(2x).', [
            'eᵗ = 1 + t + t²/2 + …, t = 2x. @@ eᵗ = 1 + t + t²/2 + …, t = 2x.', '(2x)²/2 = 2x², koeffitsiyent 2. @@ (2x)²/2 = 2x², коэффициент 2.',
        ], '2', [
            n('eˣ ning Makloren qatorida x³ oldidagi koeffitsiyentni toping. Javobni kasr ko‘rinishida yozing. @@ Найдите коэффициент при x³ в ряде Маклорена для eˣ. Ответ запишите дробью.', '1/6', [
                'Koeffitsiyent 1/3!. @@ Коэффициент 1/3!.', '1/6. @@ 1/6.'],
              '1/3 deb olish. @@ Берут 1/3.',
              'Maxrajda faktorial turadi. @@ В знаменателе стоит факториал.', ok=lambda: coefficient(cmath.exp, 3)),
            n('cos x ning Makloren qatorida x² oldidagi koeffitsiyentni toping. Javobni kasr ko‘rinishida yozing. @@ Найдите коэффициент при x² в ряде Маклорена для cos x. Ответ запишите дробью.', '-1/2', [
                'cos x = 1 − x²/2! + …. @@ cos x = 1 − x²/2! + ….', 'Koeffitsiyent −1/2. @@ Коэффициент −1/2.'],
              'Minus ishorani tashlab ketish. @@ Теряют знак минус.',
              'cos x qatorida ishoralar almashadi. @@ В ряде cos x знаки чередуются.', ok=lambda: coefficient(cmath.cos, 2)),
            n('ln(1 + x) ning Makloren qatorida x³ oldidagi koeffitsiyentni toping. Javobni kasr ko‘rinishida yozing. @@ Найдите коэффициент при x³ в ряде Маклорена для ln(1 + x). Ответ запишите дробью.', '1/3', [
                'ln(1 + x) = x − x²/2 + x³/3 − …. @@ ln(1 + x) = x − x²/2 + x³/3 − ….', 'Koeffitsiyent 1/3. @@ Коэффициент 1/3.'],
              'Faktorialga bo‘lib 1/6 deyish. @@ Делят на факториал и получают 1/6.',
              'Logarifm qatorida maxrajda faktorial emas, daraja ko‘rsatkichi turadi. @@ В ряде логарифма в знаменателе не факториал, а показатель степени.', ok=lambda: coefficient(lambda z: cmath.log(1 + z), 3)),
            n('sin x ning Makloren qatorida x⁵ oldidagi koeffitsiyentni toping. Javobni kasr ko‘rinishida yozing. @@ Найдите коэффициент при x⁵ в ряде Маклорена для sin x. Ответ запишите дробью.', '1/120', [
                'sin x = x − x³/3! + x⁵/5! − …. @@ sin x = x − x³/3! + x⁵/5! − ….', '1/5! = 1/120. @@ 1/5! = 1/120.'],
              '1/5 deb olish. @@ Берут 1/5.',
              'Maxrajda faktorial turadi. @@ В знаменателе стоит факториал.', ok=lambda: coefficient(cmath.sin, 5)),
        ], needs=['calc-power-series']),
    ])
