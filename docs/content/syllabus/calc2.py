"""Hisob, 1st semester, lectures 6-10."""
from authoring import lesson, module, n
from calc_common import at_infinity, derivative, exp, limit, second, sqrt


def extremum(f, a, b, pick=min, steps=100000):
    return pick(f(a + (b - a) * i / steps) for i in range(steps + 1))


def grid_argmin(f):
    return min(range(-1000, 1001), key=lambda i: f(i / 100)) / 100


def build():
    return module('calc-derivatives', 'hisob', 1, 2,
                  'Hisob 1: hosila va uning tatbiqlari @@ Вычисление 1: производная и её применения',
                  ['math'], lessons=[
        lesson(6, 'calc-derivative', 'Hosila va differensiallash qoidalari @@ Производная и правила дифференцирования', [
            'Hosila — funksiya orttirmasining argument orttirmasiga nisbati limiti: f′(x) = lim Δy/Δx, Δx → 0. @@ Производная — предел отношения приращения функции к приращению аргумента: f′(x) = lim Δy/Δx при Δx → 0.',
            'Geometrik ma’nosi: urinmaning burchak koeffitsiyenti. Mexanik ma’nosi: s(t) yo‘lning hosilasi — tezlik. @@ Геометрический смысл: угловой коэффициент касательной. Механический: производная пути s(t) — скорость.',
            'Jadval: (xⁿ)′ = nxⁿ⁻¹, (eˣ)′ = eˣ, (ln x)′ = 1/x, (sin x)′ = cos x, (cos x)′ = −sin x, o‘zgarmasning hosilasi 0. @@ Таблица: (xⁿ)′ = nxⁿ⁻¹, (eˣ)′ = eˣ, (ln x)′ = 1/x, (sin x)′ = cos x, (cos x)′ = −sin x, производная постоянной равна 0.',
            'Qoidalar: (u ± v)′ = u′ ± v′, (uv)′ = u′v + uv′, (u/v)′ = (u′v − uv′)/v². Differensiallanuvchi funksiya uzluksiz, aksi har doim ham to‘g‘ri emas. @@ Правила: (u ± v)′ = u′ ± v′, (uv)′ = u′v + uv′, (u/v)′ = (u′v − uv′)/v². Дифференцируемая функция непрерывна, обратное не всегда верно.',
        ], 'f(x) = x²·sin x funksiyaning hosilasini toping. @@ Найдите производную f(x) = x²·sin x.', [
            'Ko‘paytma qoidasi: u = x², v = sin x. @@ Правило произведения: u = x², v = sin x.',
            'f′ = 2x sin x + x² cos x. @@ f′ = 2x sin x + x² cos x.',
        ], '2x sin x + x² cos x', [
            n('f(x) = x³ − 4x bo‘lsa, f′(2) nechaga teng? @@ Чему равно f′(2) для f(x) = x³ − 4x?', 8, [
                'f′(x) = 3x² − 4. @@ f′(x) = 3x² − 4.', 'f′(2) = 12 − 4 = 8. @@ f′(2) = 12 − 4 = 8.'],
              'f(2) ni hisoblab qo‘yish. @@ Вычисляют f(2) вместо производной.',
              'Avval hosilani toping, keyin x ni qo‘ying. @@ Сначала найдите производную, потом подставьте x.', ok=lambda: derivative(lambda x: x ** 3 - 4 * x, 2)),
            n('f(x) = (x² + 1)(x − 3) bo‘lsa, f′(1) nechaga teng? @@ Чему равно f′(1) для f(x) = (x² + 1)(x − 3)?', -2, [
                'f′ = 2x(x − 3) + (x² + 1). @@ f′ = 2x(x − 3) + (x² + 1).', 'f′(1) = 2·(−2) + 2 = −2. @@ f′(1) = 2·(−2) + 2 = −2.'],
              'Ko‘paytma hosilasini hosilalar ko‘paytmasi deb olish. @@ Берут производную произведения как произведение производных.',
              '(uv)′ = u′v + uv′ qoidasini qo‘llang. @@ Примените правило (uv)′ = u′v + uv′.', ok=lambda: derivative(lambda x: (x * x + 1) * (x - 3), 1)),
            n('Jism s(t) = 2t² + 3t qonuni bilan harakatlanadi. t = 4 dagi tezligi nechaga teng? @@ Тело движется по закону s(t) = 2t² + 3t. Чему равна скорость при t = 4?', 19, [
                'v(t) = s′(t) = 4t + 3. @@ v(t) = s′(t) = 4t + 3.', 'v(4) = 19. @@ v(4) = 19.'],
              's(4) ni tezlik deb olish. @@ Принимают s(4) за скорость.',
              'Tezlik — yo‘lning hosilasi. @@ Скорость — производная пути.', ok=lambda: derivative(lambda t: 2 * t * t + 3 * t, 4)),
            n('Jism s(t) = 3t² + 5t qonuni bilan harakatlanadi. t = 2 dagi tezligi nechaga teng? @@ Тело движется по закону s(t) = 3t² + 5t. Чему равна скорость при t = 2?', 17, [
                'v(t) = s′(t) = 6t + 5. @@ v(t) = s′(t) = 6t + 5.', 'v(2) = 17. @@ v(2) = 17.'],
              's(2) ni tezlik deb olish. @@ Принимают s(2) за скорость.',
              'Tezlik — yo‘lning hosilasi. @@ Скорость — производная пути.', ok=lambda: derivative(lambda t: 3 * t * t + 5 * t, 2)),
        ]),
        lesson(7, 'calc-chain-higher', 'Murakkab funksiya va yuqori tartibli hosila @@ Сложная функция и производные высших порядков', [
            'Murakkab funksiya: y = f(u), u = g(x) bo‘lsa, y′ = f′(u)·g′(x). Tashqi hosila ichki hosilaga ko‘paytiriladi. @@ Сложная функция: если y = f(u), u = g(x), то y′ = f′(u)·g′(x). Внешняя производная умножается на внутреннюю.',
            'Ikkinchi tartibli hosila y″ — hosilaning hosilasi; mexanikada u tezlanishni bildiradi. @@ Производная второго порядка y″ — производная от производной; в механике это ускорение.',
            'Oshkormas funksiyada tenglikning ikkala tomoni x bo‘yicha differensiallanadi va y′ ajratib olinadi. @@ Для неявной функции дифференцируют обе части равенства по x и выражают y′.',
            'Parametrik berilganda y′ₓ = y′ₜ / x′ₜ. Teskari funksiya uchun x′ᵧ = 1/y′ₓ. @@ При параметрическом задании y′ₓ = y′ₜ / x′ₜ. Для обратной функции x′ᵧ = 1/y′ₓ.',
        ], 'y = (x² + 1)³ ning hosilasini toping. @@ Найдите производную y = (x² + 1)³.', [
            'Tashqi funksiya u³, ichki u = x² + 1. @@ Внешняя функция u³, внутренняя u = x² + 1.',
            'y′ = 3(x² + 1)²·2x = 6x(x² + 1)². @@ y′ = 3(x² + 1)²·2x = 6x(x² + 1)².',
        ], '6x(x² + 1)²', [
            n('f(x) = (2x + 1)⁵ bo‘lsa, f′(0) nechaga teng? @@ Чему равно f′(0) для f(x) = (2x + 1)⁵?', 10, [
                'f′ = 5(2x + 1)⁴·2. @@ f′ = 5(2x + 1)⁴·2.', 'f′(0) = 10. @@ f′(0) = 10.'],
              'Ichki funksiya hosilasini unutish. @@ Забывают производную внутренней функции.',
              'Tashqi hosilani ichki hosilaga ko‘paytiring. @@ Умножьте внешнюю производную на внутреннюю.', ok=lambda: derivative(lambda x: (2 * x + 1) ** 5, 0)),
            n('y = x⁴ − 2x² bo‘lsa, y″(1) nechaga teng? @@ Чему равно y″(1) для y = x⁴ − 2x²?', 8, [
                'y′ = 4x³ − 4x, y″ = 12x² − 4. @@ y′ = 4x³ − 4x, y″ = 12x² − 4.', 'y″(1) = 8. @@ y″(1) = 8.'],
              'Birinchi hosilada to‘xtash. @@ Останавливаются на первой производной.',
              'Hosilani ikki marta oling. @@ Возьмите производную дважды.', ok=lambda: second(lambda x: x ** 4 - 2 * x * x, 1)),
            n('f(x) = √(x² + 9) bo‘lsa, f′(4) nechaga teng? Javobni kasr ko‘rinishida yozing. @@ Чему равно f′(4) для f(x) = √(x² + 9)? Ответ запишите дробью.', '4/5', [
                'f′ = x/√(x² + 9). @@ f′ = x/√(x² + 9).', 'f′(4) = 4/5. @@ f′(4) = 4/5.'],
              'Ichki hosila 2x ni unutish. @@ Забывают внутреннюю производную 2x.',
              '(√u)′ = u′/(2√u) formulasidan foydalaning. @@ Используйте формулу (√u)′ = u′/(2√u).', ok=lambda: derivative(lambda x: sqrt(x * x + 9), 4)),
            n('f(x) = √(x² + 144) bo‘lsa, f′(5) nechaga teng? Javobni kasr ko‘rinishida yozing. @@ Чему равно f′(5) для f(x) = √(x² + 144)? Ответ запишите дробью.', '5/13', [
                'f′ = x/√(x² + 144). @@ f′ = x/√(x² + 144).', 'f′(5) = 5/13. @@ f′(5) = 5/13.'],
              'Ichki hosila 2x ni unutish. @@ Забывают внутреннюю производную 2x.',
              '(√u)′ = u′/(2√u) formulasidan foydalaning. @@ Используйте формулу (√u)′ = u′/(2√u).', ok=lambda: derivative(lambda x: sqrt(x * x + 144), 5)),
        ], needs=['calc-derivative']),
        lesson(8, 'calc-lhopital-theorems', 'Lopital qoidasi, differensial va o‘rta qiymat @@ Правило Лопиталя, дифференциал и теоремы о среднем', [
            'Lopital qoidasi: 0/0 yoki ∞/∞ noaniqlikda lim f/g = lim f′/g′ (o‘ng limit mavjud bo‘lsa). Surat va maxraj alohida differensiallanadi. @@ Правило Лопиталя: при неопределённости 0/0 или ∞/∞ lim f/g = lim f′/g′ (если правый предел существует). Числитель и знаменатель дифференцируют по отдельности.',
            'Differensial: dy = f′(x)·dx — orttirmaning chiziqli bosh qismi; kichik dx da Δy ≈ dy. @@ Дифференциал: dy = f′(x)·dx — главная линейная часть приращения; при малом dx Δy ≈ dy.',
            'Roll teoremasi: [a, b] da uzluksiz, ichida differensiallanuvchi f uchun f(a) = f(b) bo‘lsa, (a, b) da f′(c) = 0 bo‘lgan c bor. @@ Теорема Ролля: если f непрерывна на [a, b], дифференцируема внутри и f(a) = f(b), то в (a, b) есть c с f′(c) = 0.',
            'Lagranj teoremasi: xuddi shu shartlarda f(b) − f(a) = f′(c)(b − a), c ∈ (a, b). @@ Теорема Лагранжа: при тех же условиях f(b) − f(a) = f′(c)(b − a), c ∈ (a, b).',
        ], 'lim (ln x)/(x − 1) ni toping (x → 1). @@ Найдите lim (ln x)/(x − 1) при x → 1.', [
            '0/0 noaniqlik, Lopital: (1/x)/1. @@ Неопределённость 0/0, по Лопиталю: (1/x)/1.',
            'x → 1 da limit 1. @@ При x → 1 предел равен 1.',
        ], '1', [
            n('lim (eˣ − 1 − x)/x² ni hisoblang (x → 0). Javobni kasr ko‘rinishida yozing. @@ Вычислите lim (eˣ − 1 − x)/x² при x → 0. Ответ запишите дробью.', '1/2', [
                'Lopital: (eˣ − 1)/(2x). @@ По Лопиталю: (eˣ − 1)/(2x).', 'Yana bir marta: eˣ/2 → 1/2. @@ Ещё раз: eˣ/2 → 1/2.'],
              'Bir marta qo‘llab to‘xtash. @@ Останавливаются после одного применения.',
              'Noaniqlik saqlansa, qoidani takrorlang. @@ Если неопределённость осталась, примените правило ещё раз.', ok=lambda: limit(lambda x: (exp(x) - 1 - x) / x ** 2, 0, h=1e-3)),
            n('y = x³, x = 2, dx = 0,1 uchun dy ni hisoblang. @@ Вычислите dy для y = x³ при x = 2, dx = 0,1.', '1.2', [
                'dy = 3x²·dx. @@ dy = 3x²·dx.', '3·4·0,1 = 1,2. @@ 3·4·0,1 = 1,2.'],
              'Δy ni aniq hisoblash. @@ Вычисляют точное Δy.',
              'dy = f′(x)·dx formulasini qo‘llang. @@ Примените формулу dy = f′(x)·dx.', ok=lambda: derivative(lambda x: x ** 3, 2) * 0.1),
            n('f(x) = x² uchun [1, 5] kesmada Lagranj teoremasidagi c ni toping. @@ Найдите c из теоремы Лагранжа для f(x) = x² на отрезке [1, 5].', 3, [
                '(25 − 1)/(5 − 1) = 6. @@ (25 − 1)/(5 − 1) = 6.', '2c = 6, c = 3. @@ 2c = 6, c = 3.'],
              'O‘rtacha o‘zgarish 6 ni c deb yozish. @@ Пишут среднее изменение 6 вместо c.',
              'f′(c) ni o‘rtacha o‘zgarishga tenglang. @@ Приравняйте f′(c) к среднему изменению.', ok=lambda: (5 ** 2 - 1 ** 2) / (5 - 1) / 2),
            n('f(x) = x² uchun [2, 8] kesmada Lagranj teoremasidagi c ni toping. @@ Найдите c из теоремы Лагранжа для f(x) = x² на отрезке [2, 8].', 5, [
                '(64 − 4)/(8 − 2) = 10. @@ (64 − 4)/(8 − 2) = 10.', '2c = 10, c = 5. @@ 2c = 10, c = 5.'],
              'O‘rtacha o‘zgarishni c deb yozish. @@ Пишут среднее изменение вместо c.',
              'f′(c) ni o‘rtacha o‘zgarishga tenglang. @@ Приравняйте f′(c) к среднему изменению.', ok=lambda: (8 ** 2 - 2 ** 2) / (8 - 2) / 2),
        ], needs=['calc-chain-higher']),
        lesson(9, 'calc-monotonicity', 'Monotonlik, ekstremum va qavariqlik @@ Монотонность, экстремум и выпуклость', [
            'Intervalda f′(x) > 0 bo‘lsa funksiya o‘sadi, f′(x) < 0 bo‘lsa kamayadi. @@ Если на интервале f′(x) > 0, функция возрастает, если f′(x) < 0 — убывает.',
            'f′(x) = 0 yoki mavjud bo‘lmagan nuqtalar kritik nuqtalar. f′ ishorasi + dan − ga o‘zgarsa maksimum, − dan + ga o‘zgarsa minimum. @@ Точки, где f′(x) = 0 или не существует, — критические. Смена знака f′ с + на − даёт максимум, с − на + — минимум.',
            'Kesmadagi eng katta va eng kichik qiymat kritik nuqtalar va uchlardagi qiymatlar orasidan tanlanadi. @@ Наибольшее и наименьшее значения на отрезке выбирают среди значений в критических точках и на концах.',
            'f″ > 0 bo‘lsa grafikning qavariqligi pastga (botiq), f″ < 0 bo‘lsa qavariqligi yuqoriga. @@ Если f″ > 0, график выпуклый вниз, если f″ < 0 — выпуклый вверх.',
        ], 'f(x) = x² − 4x ning o‘sish oralig‘ini toping. @@ Найдите промежуток возрастания f(x) = x² − 4x.', [
            'f′ = 2x − 4. @@ f′ = 2x − 4.', 'f′ > 0 bo‘lganda x > 2. @@ f′ > 0 при x > 2.',
        ], '(2; ∞)', [
            n('f(x) = x² − 6x + 1 funksiyaning minimum nuqtasi x nechaga teng? @@ В какой точке x функция f(x) = x² − 6x + 1 имеет минимум?', 3, [
                'f′ = 2x − 6 = 0. @@ f′ = 2x − 6 = 0.', 'x = 3. @@ x = 3.'],
              'Minimum qiymatni nuqta o‘rniga yozish. @@ Пишут значение минимума вместо точки.',
              'Hosilani nolga tenglang. @@ Приравняйте производную нулю.', ok=lambda: grid_argmin(lambda x: x * x - 6 * x + 1)),
            n('f(x) = x³ − 3x funksiyaning lokal maksimum qiymatini toping. @@ Найдите значение локального максимума f(x) = x³ − 3x.', 2, [
                'f′ = 3x² − 3 = 0, x = ±1; maksimum x = −1 da. @@ f′ = 3x² − 3 = 0, x = ±1; максимум при x = −1.', 'f(−1) = 2. @@ f(−1) = 2.'],
              'Maksimum nuqtasi −1 ni javob deb yozish. @@ Пишут точку −1 вместо значения.',
              'Savol nuqtani emas, qiymatni so‘rayapti. @@ Спрашивают значение, а не точку.', ok=lambda: extremum(lambda x: x ** 3 - 3 * x, -1.5, 0.5, max)),
            n('f(x) = x³ − 12x funksiyaning [0, 3] kesmadagi eng kichik qiymatini toping. @@ Найдите наименьшее значение f(x) = x³ − 12x на отрезке [0, 3].', -16, [
                'f′ = 3x² − 12 = 0, kesmada x = 2. @@ f′ = 3x² − 12 = 0, на отрезке x = 2.', 'f(0) = 0, f(2) = −16, f(3) = −9. Eng kichigi −16. @@ f(0) = 0, f(2) = −16, f(3) = −9. Наименьшее −16.'],
              'Faqat kesma uchlarini tekshirish. @@ Проверяют только концы отрезка.',
              'Kritik nuqta va uchlarni solishtiring. @@ Сравните критическую точку и концы.', ok=lambda: extremum(lambda x: x ** 3 - 12 * x, 0, 3)),
            n('f(x) = x³ − 27x funksiyaning [0, 4] kesmadagi eng kichik qiymatini toping. @@ Найдите наименьшее значение f(x) = x³ − 27x на отрезке [0, 4].', -54, [
                'f′ = 3x² − 27 = 0, kesmada x = 3. @@ f′ = 3x² − 27 = 0, на отрезке x = 3.', 'f(0) = 0, f(3) = −54, f(4) = −44. Eng kichigi −54. @@ f(0) = 0, f(3) = −54, f(4) = −44. Наименьшее −54.'],
              'Faqat kesma uchlarini tekshirish. @@ Проверяют только концы отрезка.',
              'Kritik nuqta va uchlarni solishtiring. @@ Сравните критическую точку и концы.', ok=lambda: extremum(lambda x: x ** 3 - 27 * x, 0, 4)),
        ], needs=['calc-lhopital-theorems']),
        lesson(10, 'calc-full-study', 'Funksiyani to‘la tekshirish va asimptotalar @@ Полное исследование функции и асимптоты', [
            'Tekshirish tartibi: aniqlanish sohasi, juft-toqlik, o‘qlar bilan kesishish, monotonlik va ekstremum, qavariqlik va egilish nuqtalari, asimptotalar, grafik. @@ Порядок исследования: область определения, чётность, пересечения с осями, монотонность и экстремумы, выпуклость и точки перегиба, асимптоты, график.',
            'Egilish nuqtasi — f″ ishorasi o‘zgaradigan nuqta. @@ Точка перегиба — точка, где f″ меняет знак.',
            'Vertikal asimptota x = a: x → a da f(x) cheksizlikka intiladi. Gorizontal asimptota y = b: x → ∞ da f(x) → b. @@ Вертикальная асимптота x = a: при x → a значения f(x) уходят в бесконечность. Горизонтальная y = b: при x → ∞ f(x) → b.',
            'Og‘ma asimptota y = kx + b: k = lim f(x)/x, b = lim (f(x) − kx). @@ Наклонная асимптота y = kx + b: k = lim f(x)/x, b = lim (f(x) − kx).',
        ], 'y = (x² + 1)/x funksiyaning og‘ma asimptotasini toping. @@ Найдите наклонную асимптоту y = (x² + 1)/x.', [
            'y = x + 1/x. @@ y = x + 1/x.', 'x → ∞ da 1/x → 0, asimptota y = x. @@ При x → ∞ 1/x → 0, асимптота y = x.',
        ], 'y = x', [
            n('y = (2x + 1)/(x − 3) funksiyaning vertikal asimptotasi x = a. a ni toping. @@ Вертикальная асимптота y = (2x + 1)/(x − 3) имеет вид x = a. Найдите a.', 3, [
                'Maxraj x = 3 da nol, surat esa 7 ga teng, ya’ni nol emas. @@ Знаменатель равен нулю при x = 3, а числитель равен 7, то есть не нуль.', 'Asimptota x = 3. @@ Асимптота x = 3.'],
              'Gorizontal asimptota 2 ni yozish. @@ Пишут горизонтальную асимптоту 2.',
              'Maxraj nolga aylanadigan nuqtani toping. @@ Найдите, где знаменатель равен нулю.', ok=lambda: grid_argmin(lambda x: abs(x - 3))),
            n('y = (6x² + 1)/(2x² − x) funksiyaning gorizontal asimptotasi y = b. b ni toping. @@ Горизонтальная асимптота y = (6x² + 1)/(2x² − x) имеет вид y = b. Найдите b.', 3, [
                'x² ga bo‘lamiz: (6 + 1/x²)/(2 − 1/x). @@ Делим на x²: (6 + 1/x²)/(2 − 1/x).', 'Limit 6/2 = 3. @@ Предел 6/2 = 3.'],
              'Vertikal asimptota qiymatini yozish. @@ Пишут значение вертикальной асимптоты.',
              'x → ∞ dagi limitni hisoblang. @@ Вычислите предел при x → ∞.', ok=lambda: at_infinity(lambda x: (6 * x * x + 1) / (2 * x * x - x))),
            n('y = x³ − 6x² + 5 egilish nuqtasining abssissasini toping. @@ Найдите абсциссу точки перегиба y = x³ − 6x² + 5.', 2, [
                'y″ = 6x − 12. @@ y″ = 6x − 12.', 'y″ = 0 va ishora o‘zgaradi: x = 2. @@ y″ = 0 и знак меняется: x = 2.'],
              'Ekstremum nuqtasi bilan adashtirish. @@ Путают с точкой экстремума.',
              'Ikkinchi hosilani nolga tenglang. @@ Приравняйте вторую производную нулю.', ok=lambda: grid_argmin(lambda x: abs(second(lambda t: t ** 3 - 6 * t * t + 5, x)))),
            n('y = x³ + 9x² − 4 egilish nuqtasining abssissasini toping. @@ Найдите абсциссу точки перегиба y = x³ + 9x² − 4.', -3, [
                'y″ = 6x + 18. @@ y″ = 6x + 18.', 'y″ = 0 va ishora o‘zgaradi: x = −3. @@ y″ = 0 и знак меняется: x = −3.'],
              'Ekstremum nuqtasi bilan adashtirish. @@ Путают с точкой экстремума.',
              'Ikkinchi hosilani nolga tenglang. @@ Приравняйте вторую производную нулю.', ok=lambda: grid_argmin(lambda x: abs(second(lambda t: t ** 3 + 9 * t * t - 4, x)))),
        ], needs=['calc-monotonicity']),
    ])
