"""Presentation metadata; content and progress stay owned by module versions."""

CLUSTERS = {
    1: {
        'uz': ('Intellektual akademik blok', 'Hisob (Calculus): limit, hosila, integral va qatorlar.'),
        'ru': ('Интеллектуальный академический блок', 'Вычисление (Calculus): пределы, производные, интегралы и ряды.'),
    },
    2: {
        'uz': ('Algoritmik-amaliy blok', 'Dasturlash (C++): algoritmlar, massivlar, funksiyalar, fayllar va OYD.'),
        'ru': ('Алгоритмико-практический блок', 'Программирование (C++): алгоритмы, массивы, функции, файлы и ООП.'),
    },
    3: {
        'uz': ('Shaxsiy-psixologik blok', 'Debugging, jamoaviy ish, code review va hujjatdan o‘rganish.'),
        'ru': ('Личностно-психологический блок', 'Отладка, командная работа, ревью кода и обучение по документации.'),
    },
}


def cluster_cards(modules, language='uz'):
    language = language if language in ('uz', 'ru') else 'uz'
    return [
        {'id': number, 'title': CLUSTERS[number][language][0],
         'description': CLUSTERS[number][language][1],
         'module_count': sum(module.cluster == number for module in modules)}
        for number in sorted({module.cluster for module in modules})
    ]
