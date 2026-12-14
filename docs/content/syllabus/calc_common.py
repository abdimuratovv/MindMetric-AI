"""Small numeric tools used to recompute the calculus answers independently."""
from math import pi, sin, cos, tan, exp, log, sqrt, factorial  # noqa: F401


def limit(f, a, side=1, h=1e-4):
    """Value of f next to a, with one Richardson step to cancel the linear error."""
    return 2 * f(a + side * h / 2) - f(a + side * h)


def at_infinity(f, x=1e5):
    return 2 * f(2 * x) - f(x)


def derivative(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)


def second(f, x, h=1e-4):
    return (f(x + h) - 2 * f(x) + f(x - h)) / (h * h)


def integral(f, a, b, n=2000):
    """Composite Simpson rule."""
    h = (b - a) / n
    total = f(a) + f(b)
    for i in range(1, n):
        total += (4 if i % 2 else 2) * f(a + i * h)
    return total * h / 3


def improper(f, a, upper=1e8):
    """Integral over [a, infinity) through x = a + t / (1 - t)."""
    return integral(lambda t: f(a + t / (1 - t)) / (1 - t) ** 2, 0.0, 1 - 1 / upper, 20000)


def series(term, start=1, count=200000):
    total = 0.0
    for k in range(start, start + count):
        value = term(k)
        total += value
        if abs(value) < 1e-15:
            break
    return total
