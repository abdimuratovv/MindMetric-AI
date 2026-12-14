"""
Lecture topics of the university's approved syllabi, transcribed from the
scanned documents. The scans and the lecture PDFs themselves live only in the
database (see models.CurriculumFile): this repository is public, and they carry
staff names and signatures.

Each lecture is (title_uz, details_uz, title_ru, details_ru). The Hisob
syllabus has an official Russian edition; the Russian text of Dasturlash is our
own translation, which the API flags with `translated`.

`modules` maps a lecture number to (platform module, partial). `partial` marks
modules that cover only part or the groundwork of the lecture, so the page never
claims more than the content supports.
"""

LECTURE_HOURS = 2  # every lecture in both syllabi

_DASTURLASH_1 = [
    ('Dasturlashning asosiy tushunchalari', 'Algoritmlarning xossalari va ifodalash usullari. Dasturlashga kirish. Kompilyator turlari. Identifikator va ularning turlari.',
     'Основные понятия программирования', 'Свойства алгоритмов и способы их представления. Введение в программирование. Виды компиляторов. Идентификаторы и их виды.'),
    ('Dasturlash tillarining tuzilmasi', 'Ma’lumot turlari. Kirish/chiqarish funksiyalari. Operatorlar. Chiziqli algoritmlarni tashkil qilish.',
     'Структура языков программирования', 'Типы данных. Функции ввода/вывода. Операторы. Организация линейных алгоритмов.'),
    ('Tarmoqlanuvchi jarayonlarni tashkil etish', 'Shartli o‘tish operatori. Shartsiz o‘tish operatori. Tanlash operatori. Ternar operatori.',
     'Организация ветвящихся процессов', 'Условный оператор. Оператор безусловного перехода. Оператор выбора. Тернарный оператор.'),
    ('Takrorlanuvchi jarayonlarni tashkil etish', 'Parametrli takrorlash operatori (for). Old shartli va so‘ng shartli takrorlanuvchi operatorlar (while va do while).',
     'Организация циклических процессов', 'Цикл с параметром (for). Циклы с предусловием и постусловием (while и do while).'),
    ('Bir o‘lchovli massivlar', 'Statik massivlar. Elementlarini qidirish usuli. Elementlar ustida amallar.',
     'Одномерные массивы', 'Статические массивы. Поиск элементов. Операции над элементами.'),
    ('Ko‘p o‘lchovli massivlar', 'Statik massivlar. Elementlarini qidirish usuli. Elementlar ustida amallar.',
     'Многомерные массивы', 'Статические массивы. Поиск элементов. Операции над элементами.'),
    ('Funksiyalar bilan ishlash', 'Funksiya tavsifi. Funksiyalarni qayta yuklash.',
     'Работа с функциями', 'Описание функции. Перегрузка функций.'),
    ('Rekursiv funksiyalar bilan ishlash', 'Funksiya tavsifi. Rekursiv funksiya. Foydalanuvchi kutubxonasini tashkil etish.',
     'Работа с рекурсивными функциями', 'Описание функции. Рекурсивная функция. Создание пользовательской библиотеки.'),
    ('Dinamik xotira bilan ishlash', 'Ko‘rsatkichlar. Xotirani taqsimlovchi funksiyalar.',
     'Работа с динамической памятью', 'Указатели. Функции распределения памяти.'),
    ('Satrlar va kengaytirilgan belgilar: char', 'Char toifasidagi satrlar haqida umumiy tushuncha. Satr standart funksiyalari va ular yordamida satrlarga ishlov berish.',
     'Строки и расширенные символы: char', 'Общее понятие о строках типа char. Стандартные строковые функции и обработка строк с их помощью.'),
    ('Satrlar va kengaytirilgan belgilar: string', 'String toifasidagi satrlar haqida umumiy tushuncha. Satr standart funksiyalari va ular yordamida satrlarga ishlov berish.',
     'Строки и расширенные символы: string', 'Общее понятие о строках типа string. Стандартные строковые функции и обработка строк с их помощью.'),
    ('Fayllar bilan ishlash', 'Matnli fayllar haqida umumiy tushuncha. Fayllar va oqimlar.',
     'Работа с файлами', 'Общее понятие о текстовых файлах. Файлы и потоки.'),
    ('Saralash algoritmlari', 'Saralash algoritmlari haqida. Pufakcha saralash usuli. Qo‘shib saralash usuli. Tanlab saralash usuli.',
     'Алгоритмы сортировки', 'Об алгоритмах сортировки. Сортировка пузырьком. Сортировка слиянием. Сортировка выбором.'),
    ('Obyektga yo‘naltirilgan dasturlash asoslari', 'Sinf va obyekt tushunchalari. Konstruktorlar va destruktorlar.',
     'Основы объектно-ориентированного программирования', 'Понятия класса и объекта. Конструкторы и деструкторы.'),
    ('Obyektlar massivi', 'Sinflar orasidagi munosabatlar. Obyektlar massivi bilan ishlash ko‘nikmalari.',
     'Массив объектов', 'Отношения между классами. Навыки работы с массивом объектов.'),
]

_DASTURLASH_2 = [
    ('Inkapsulyatsiya va merosxo‘rlik. Polimorfizm', 'Asos sinf a’zolariga murojaatlarni boshqarish. Virtual funksiya. Polimorfizm. Abstrakt sinf.',
     'Инкапсуляция и наследование. Полиморфизм', 'Управление доступом к членам базового класса. Виртуальная функция. Полиморфизм. Абстрактный класс.'),
    ('Shablonlar bilan ishlash', 'Funksiya shablon (template)larini yaratish usullari va ularga doir masalalar yechish.',
     'Работа с шаблонами', 'Способы создания шаблонов (template) функций и решение задач.'),
    ('Konteynerlar (Kolleksiyalar)', 'STL kutubxonalari. Konteyner sinflar. Chiziqli konteynerlar (array, vector, deque, list, forward_list).',
     'Контейнеры (коллекции)', 'Библиотеки STL. Контейнерные классы. Линейные контейнеры (array, vector, deque, list, forward_list).'),
    ('Assotsiativ konteynerlar', 'Assotsiativ konteynerlar (set, map, multiset, multimap).',
     'Ассоциативные контейнеры', 'Ассоциативные контейнеры (set, map, multiset, multimap).'),
    ('Visual Studio muhitida dasturlash', 'Visual Studio muhitida menyular va uskunalar paneli.',
     'Программирование в среде Visual Studio', 'Меню и панель инструментов в среде Visual Studio.'),
    ('Komponentalar bilan ishlash: kiritish va chiqarish', 'Komponenta tushunchasi va xususiyatlari. Ma’lumotlarni kiritish va chiqarish komponentalari.',
     'Работа с компонентами: ввод и вывод', 'Понятие и свойства компонента. Компоненты ввода и вывода данных.'),
    ('GUI muhitida grafik imkoniyatlar', 'GUI muhitida grafik holat, tasvirlarni va funksiya grafiklarini qurish (Chart).',
     'Графические возможности среды GUI', 'Графический режим в GUI, построение изображений и графиков функций (Chart).'),
    ('Komponentalar bilan ishlash: tarmoqlanish va massivlar', 'Tarmoqlanish va tanlash uchun mo‘ljallangan komponentalar. Massivlar bilan ishlash komponentalari.',
     'Работа с компонентами: ветвление и массивы', 'Компоненты для ветвления и выбора. Компоненты для работы с массивами.'),
    ('Foydalanuvchi interfeysini loyihalash', 'GUI muhitida muloqot oynalarini bir-biri bilan bog‘lash va xabar oynalarini shakllantirish.',
     'Проектирование пользовательского интерфейса', 'Связывание диалоговых окон в среде GUI и создание окон сообщений.'),
]

_HISOB_1 = [
    ('Sonli ketma-ketlik tushunchasi. Ketma-ketlikning limiti', '',
     'Понятие числовой последовательности. Предел последовательности', 'Действительные числа, числовые множества. Свойства. Монотонная последовательность.'),
    ('Funksiya tushunchasi. Funksiya limiti va uni hisoblash', '',
     'Понятие функции одной переменной. Предел функции', 'Вычисление предела функции. Предел функции в точке. Ограниченность функции, имеющей предел.'),
    ('1- va 2-ajoyib limitlar. Ekvivalent cheksiz kichik funksiyalar', 'Cheksiz kichik funksiyalarni taqqoslash.',
     'Односторонние пределы. Замечательные пределы первого и второго рода', 'Бесконечно большие и бесконечно малые функции. Сравнение бесконечно малых.'),
    ('Funksiya uzluksizligi. Uzilish nuqtalari va ularning turlari', '',
     'Непрерывность функции в точке', 'Односторонняя непрерывность. Непрерывность основных элементарных функций. Точка разрыва и её виды.'),
    ('Tekislikda ikkinchi tartibli chiziqlar. Qutb koordinatalari', 'Parabola, ellips, giperbola. Kepler nizomi.',
     'Параметрические кривые. Полярные координаты', 'Парабола, эллипс, гипербола. Конические сечения в полярных координатах. Закон Кеплера.'),
    ('Hosila tushunchasi. Funksiya hosilasini hisoblash', 'Yuqori tartibli hosila.',
     'Понятие производной функции', 'Геометрическое и механическое истолкование производной. Основные правила вычисления. Таблица производных.'),
    ('Murakkab va teskari funksiyaning hosilasi. Yuqori tartibli hosila', 'Funksiyani hosila yordamida tekshirish va grafigini yasash.',
     'Дифференцирование неявных и параметрических функций', 'Производная обратных функций. Производные высших порядков.'),
    ('Lopital qoidasi. Funksiya differensiali', 'Differensial hisobning asosiy teoremalari (Roll, Lagranj, Koshi teoremalari).',
     'Правило Лопиталя. Дифференциал функции', 'Геометрический смысл дифференциала. Дифференциал высокого порядка. Теоремы Ролля, Лагранжа и Коши.'),
    ('Funksiyaning monotonligi, qavariqligi va botiqlik oraliqlari', '',
     'Монотонность функции. Выпуклость и вогнутость', 'Точки экстремума функции. Необходимые и достаточные условия экстремума. Наибольшее и наименьшее значение функции в интервале.'),
    ('Funksiyani to‘la tekshirish', '',
     'Полное исследование функций при помощи производной', 'Построение графика: критические точки, экстремум, вогнутость и выпуклость, асимптоты.'),
    ('Boshlang‘ich funksiya. Aniqmas integral. Integrallash usullari', '',
     'Первообразная функции. Неопределённый интеграл', 'Методы интегрирования, замена переменных и интегрирование по частям.'),
    ('Kasr-ratsional funksiyalarni integrallash', '',
     'Интегрирование дробно-рациональных и иррациональных функций', 'Интегрирование простейших рациональных функций.'),
    ('Trigonometrik funksiyalarni integrallash', '',
     'Интегрирование тригонометрических функций', 'Метод универсальной подстановки.'),
    ('Ba’zi irratsional funksiyalarni integrallash', '',
     'Интегрирование некоторых иррациональных функций', 'Интегрирование линейных, квадратных многочленов. Тригонометрические и гиперболические замены переменных.'),
    ('Aniq integral ta’rifi (Riman yig‘indilari)', '',
     'Понятие определённого интеграла (суммы Римана)', 'Основные свойства определённого интеграла. Теорема о среднем. Формула Ньютона-Лейбница.'),
    ('Aniq integralning geometrik tatbiqlari', 'Yassi shaklning yuzasi. Egri chiziq yoyi uzunligi. Hajmlarni hisoblash.',
     'Приложения определённого интеграла', 'Вычисление площади плоских фигур, длины дуги плоской кривой, вычисление объёма тела.'),
    ('Xosmas integrallar. Xosmas integrallarning yaqinlashishi', '',
     'Несобственные интегралы I и II рода', 'Сходимость несобственных интегралов.'),
    ('Sonli qatorlar', '',
     'Понятие числового ряда. Сходимость числовых рядов', 'Необходимое условие сходимости. Гармонические ряды. Признаки сравнения.'),
    ('Musbat hadli qatorlarning yaqinlashish alomatlari', '',
     'Знакоположительные ряды. Признак Лейбница', 'Знакопеременные ряды. Абсолютная и условная сходимость. Свойства. Остаточный член.'),
    ('Funksional qatorlar. Darajali qatorlar', 'Yaqinlashish radiusi va yaqinlashish sohasi.',
     'Функциональные и степенные ряды', 'Радиус и область сходимости степенного ряда.'),
    ('Teylor va Makloren qatori', '',
     'Ряды Тейлора и Маклорена', 'Разложения функции в степенные ряды. Использование рядов в приближённых вычислениях.'),
]

_HISOB_2 = [
    ('Kompleks sonlar', 'Kompleks sonlarning algebraik, trigonometrik va ko‘rsatkichli shakli. Kompleks sonlar ustida amallar.',
     'Комплексное число', 'Алгебраическая и тригонометрическая форма комплексных чисел. Алгебраические операции над комплексными числами. Формула Муавра.'),
    ('Furye qatori', '',
     'Ряд Фурье', 'Ортогональные и ортонормальные системы функций. Ряд Фурье для функции с периодом 2π. Теорема Дирихле.'),
    ('Furye qatori tatbiqlari', '',
     'Разложения периодной функции в ряд Фурье', 'Ряд Фурье для чётной и нечётной функции. Ряд Фурье в комплексной форме. Использование рядов Фурье.'),
    ('Ikki argumentli funksiyaning aniqlanish sohasi, grafigi, limiti va uzluksizligi', '',
     'Функции многих переменных. Линия уровня', 'Функция двух переменных, область определения, график, предел и непрерывность.'),
    ('Ikki o‘zgaruvchili funksiya to‘la orttirmasi', 'Ikki o‘zgaruvchili funksiyaning birinchi va ikkinchi tartibli xususiy hosilalari.',
     'Полное приращение функции двух переменных', 'Частные производные первого и второго порядка функции двух переменных.'),
    ('To‘la differensial va taqribiy hisoblash', 'Yuqori tartibli xususiy hosilalar va differensiallar.',
     'Полный дифференциал, приближённое вычисление', 'Вторые производные функции многих переменных и полный дифференциал.'),
    ('Murakkab va oshkormas funksiyalar hosilalari', 'Urinma tekislik va approksimatsiya. Yo‘nalishli hosilalar va gradiyent hosilalar.',
     'Производная от сложной и неявной функции', 'Касательная плоскость и линейная аппроксимация. Производные по направлению и векторные градиенты.'),
    ('Ikki o‘zgaruvchili funksiya ekstremumlari', '',
     'Экстремум функции многих переменных', 'Наибольшее и наименьшее значения. Условный экстремум. Функция Лагранжа.'),
    ('Ikki karrali integral', '',
     'Кратные интегралы. Двойной интеграл', 'Определение, свойства. Теорема о среднем. Теорема об ограниченности интеграла.'),
    ('Ikki karrali integralni Dekart koordinatalar sistemasida hisoblash', '',
     'Вычисление двойного интеграла в декартовой системе координат', 'Замена переменных.'),
    ('Ikki karrali integralni qutb koordinatalar sistemasida hisoblash', '',
     'Двойной интеграл в системе полярных координат', 'Замена порядка интегрирования в двойном интеграле.'),
    ('Ikki karrali integral tatbiqlari', '',
     'Приложения двойного интеграла', 'Вычисление площади плоских фигур, объёма тела, массы, статистических моментов, центра тяжести, момента инерции.'),
    ('Uch karrali integral', 'Uch karrali integralni Dekart koordinatalar sistemasida hisoblash.',
     'Вычисление тройного интеграла', 'Вычисление тройного интеграла в декартовых системах координат.'),
    ('Uch karrali integralni silindrik va sferik koordinatalar sistemasida hisoblash', '',
     'Тройной интеграл в цилиндрических и сферических координатах', 'Приложения тройного интеграла.'),
    ('Vektor hisob (calculus). Vektor maydon. Gradiyent maydon', '',
     'Векторное поле. Градиентное поле', ''),
    ('Birinchi va ikkinchi tur egri chiziqli integrallar', '',
     'Криволинейные интегралы первого и второго рода', ''),
    ('Grin formulasi. Umumlashgan Grin formulasi. Rotor va divergensiya', '',
     'Формула Грина. Обобщённая теорема Грина. Ротор и дивергенция', ''),
    ('Parametrik sirtlar va ularning yuzalari', 'Urinma tekislik. Birinchi va ikkinchi tur sirt integrallari.',
     'Касательная плоскость', 'Поверхностные интегралы первого и второго рода.'),
    ('Vektor maydon divergensiyasi haqidagi teorema. Skalyar maydon', 'Sath sirti va sath chizig‘i. Skalyar maydon gradiyenti.',
     'Скалярное поле', 'Уровень поверхности и линия поверхности. Градиент скалярного поля.'),
    ('Vektor maydon oqimi. Ostrogradskiy teoremasi', 'Divergensiyasi haqidagi teorema.',
     'Поток векторного поля. Теорема Остроградского', 'Теорема о дивергенции.'),
    ('Vektor maydon sirkulyatsiyasi. Stoks teoremasi', 'Vektor maydon o‘ramasi.',
     'Циркуляция векторного поля. Теорема Стокса', 'Потенциальное и соленоидальное векторное поле.'),
]

def _taught(module_key, lectures):
    """Lectures fully covered by one module: {lecture number: [(key, partial)]}."""
    return {number: [(module_key, False)] for number in lectures}


SUBJECTS = [
    {
        'key': 'dasturlash',
        'cluster': 2,  # where students find its topics that have no module yet
        'code': 'DAS1110',
        'year': '2026–2027',
        'credits': '6 + 4',
        'hours': {'total': 300, 'lectures': 48, 'practice': 72, 'independent': 180},
        'title': {'uz': 'Dasturlash 1, 2', 'ru': 'Программирование 1, 2'},
        'department': {'uz': 'Sun’iy intellekt fakulteti, “Dasturiy injiniring” kafedrasi',
                       'ru': 'Факультет искусственного интеллекта, кафедра «Программный инжиниринг»'},
        'approval': {'uz': 'Fakultet Kengashining 2026-yil 27-avgustdagi 1-sonli bayoni',
                     'ru': 'Протокол № 1 Совета факультета от 27 августа 2026 года'},
        'ru_is_translation': True,
        'documents': [('dasturlash-dasturi-uz', 'uz')],
        'semesters': [
            {'number': 1, 'lectures': _DASTURLASH_1, 'modules': {
                **_taught('cpp-foundations-control', range(1, 6)),
                **_taught('cpp-arrays-functions-memory', range(6, 11)),
                **_taught('cpp-strings-files-oop', range(11, 16)),
            }},
            {'number': 2, 'lectures': _DASTURLASH_2, 'modules': {}},
        ],
        # Section 7 of the syllabus (“Ta’lim texnologiyalari va metodlari”).
        'methods': [
            ({'uz': 'Kod tahlili (Code Review)', 'ru': 'Анализ кода (Code Review)'}, 'attention-code-review'),
            ({'uz': 'Juftlikda dasturlash (Pair Programming)', 'ru': 'Парное программирование (Pair Programming)'}, 'teamwork-git'),
            ({'uz': 'Dastur kodini xatoliklardan tozalash', 'ru': 'Устранение ошибок в коде'}, 'code-debugging'),
        ],
    },
    {
        'key': 'hisob',
        'cluster': 1,
        'code': 'HIS1112',
        'year': '2026–2027',
        'credits': '12',
        'hours': {'total': 360, 'lectures': 84, 'practice': 60, 'independent': 216},
        'title': {'uz': 'Hisob (Calculus) 1, 2', 'ru': 'Вычисление (Calculus) 1, 2'},
        'department': {'uz': 'Muhandislik texnologiyalari fakulteti, “Aniq fanlar” kafedrasi',
                       'ru': 'Факультет инженерных технологий, кафедра «Точных наук»'},
        'approval': {'uz': 'Fakultet Kengashining 2026-yil 27-avgustdagi 1-sonli bayoni',
                     'ru': 'Протокол № 1 Совета факультета от 27 августа 2026 года'},
        'ru_is_translation': False,
        'documents': [('hisob-dasturi-uz', 'uz'), ('hisob-dasturi-ru', 'ru')],
        'semesters': [
            {'number': 1, 'lectures': _HISOB_1, 'modules': {
                **_taught('calc-limits-continuity', range(1, 6)),
                **_taught('calc-derivatives', range(6, 11)),
                # Lecture 14 (irrational functions) has no material yet.
                **_taught('calc-integrals', (11, 12, 13, 15)),
                16: [('calc-integrals', True)],
                **_taught('calc-improper-series', range(17, 22)),
            }},
            {'number': 2, 'lectures': _HISOB_2, 'modules': {}},
        ],
        'methods': [],
    },
]


def lecture_key(subject_key, semester, number):
    return f'{subject_key}-{semester}-{number:02d}'


FILE_KEYS = frozenset(
    key for subject in SUBJECTS for key, _ in subject['documents']
) | frozenset(
    lecture_key(subject['key'], semester['number'], number)
    for subject in SUBJECTS for semester in subject['semesters']
    for number in range(1, len(semester['lectures']) + 1)
)

SUBJECTS_BY_KEY = {subject['key']: subject for subject in SUBJECTS}
