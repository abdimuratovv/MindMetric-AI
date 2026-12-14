"""Shared notation and small helpers for the C++ modules."""

NOTATION = [
    'Kod C++ tilida berilgan. Alohida yozilmagan bo‘lsa, kerakli kutubxonalar ulangan va using namespace std; yozilgan deb hisoblanadi. @@ Код приведён на языке C++. Если не сказано иное, нужные библиотеки подключены и написано using namespace std;.',
    'cout faqat ko‘rsatilgan qiymatlarni chiqaradi; bo‘sh joy va yangi qator faqat kodda yozilganida chiqadi. @@ cout выводит только указанные значения; пробел и перевод строки появляются, только если записаны в коде.',
    'Savollarda butun sonli o‘zgaruvchilar o‘z turi chegarasidan chiqmaydi. @@ В задачах целочисленные переменные не выходят за пределы своего типа.',
]


def code(text):
    return '```cpp\n' + text.strip('\n') + '\n```'


def ask(uz, ru, text):
    """A bilingual question followed by the same code block in both languages."""
    return f'{uz}\n{code(text)} @@ {ru}\n{code(text)}'
