import random
from math import gcd, isqrt, log2, sqrt
from time import perf_counter_ns


def fast_power(a, x, p, trace=False):
    if p < 2 or x < 0:
        raise ValueError('Нужны p >= 2 и x >= 0')

    s = a % p
    y = None
    count = 0
    i = 0
    if trace:
        print(f'\n{a}^{x} mod {p}, x = {x:b}₂')
        print(f"{'i':>3} | {'Бит':>3} | {'s':>8} | {'y':>8} | {'s след.':>8} | {'Умножений':>9}")

    while x:
        bit = x & 1
        old_s = s
        if bit:
            if y is None:
                y = s
            else:
                y = y * s % p
                count += 1
        x >>= 1
        if x:
            s = s * s % p
            count += 1
        if trace:
            next_s = s if x else '-'
            print(f'{i:>3} | {bit:>3} | {old_s:>8} | {y if y is not None else 1:>8} | {next_s:>8} | {count:>9}')
        i += 1

    if y is None:
        y = 1
    if trace:
        print(f'Результат: {y}, умножений: {count}')
    return y, count


def brute_force(a, y, p):
    if p < 2:
        raise ValueError('Нужно p >= 2')
    a %= p
    y %= p
    value = 1
    for x in range(p):
        if value == y:
            return x
        value = value * a % p
    return None


def shanks(a, y, p, trace=False, m=None):
    if p < 2 or gcd(a, p) != 1:
        raise ValueError('Нужны p >= 2 и взаимно простые a, p')
    a %= p
    y %= p
    if m is None:
        m = isqrt(p) + 1
    if m < 1:
        raise ValueError('m должно быть положительным')
    k = p // m + 1
    if trace:
        print(f'\n{a}^x mod {p} = {y}; m = {m}, k = {k}, m*k = {m * k} > {p}')
    if y == 1:
        if trace:
            print('x = 0')
        return 0, 0

    baby = {}
    value = y
    if trace:
        print(f"{'j':>4} | {'y*a^j mod p':>12}")
    for j in range(m):
        # Больший j даёт меньший x.
        baby[value] = j
        if trace:
            print(f'{j:>4} | {value:>12}')
        if j + 1 < m:
            value = value * a % p

    step, _ = fast_power(a, m, p)
    value = step
    if trace:
        print(f'a^m mod p = {step}')
        print(f"{'i':>4} | {'a^(i*m) mod p':>13}")
    for i in range(1, k + 1):
        if trace:
            print(f'{i:>4} | {value:>13}')
        if value in baby:
            j = baby[value]
            x = i * m - j
            if x < p:
                if trace:
                    print(f'Совпадение: i = {i}, j = {j}')
                    print(f'x = {i} * {m} - {j} = {x}')
                return x, m + i
        if i < k:
            value = value * step % p

    if trace:
        print('Решений нет')
    return None, m + k


def next_prime(n):
    n = max(2, n)
    while True:
        if all(n % d for d in range(2, isqrt(n) + 1)):
            return n
        n += 1


def measure(function, args, repeats):
    function(*args)
    start = perf_counter_ns()
    for _ in range(repeats):
        function(*args)
    return (perf_counter_ns() - start) / repeats / 1000


def task13_1():
    print('Задание 13.1: трассировка и проверка')
    for a, x, p in ((3, 100, 7), (5, 701, 11), (7, 13, 23), (2, 0, 17)):
        y, _ = fast_power(a, x, p, trace=True)
        if y != pow(a, x, p):
            raise ValueError('Ошибка быстрого возведения в степень')
        print(f'Проверка встроенным pow: {y}')

    for a, y, p, m in ((2, 9, 23, 6), (79, 122, 263, 17),
                        (3, 13, 17, None), (4, 2, 7, None),
                        (4, 3, 7, None), (5, 1, 23, None)):
        x, _ = shanks(a, y, p, trace=True, m=m)
        expected = brute_force(a, y, p)
        if x != expected or (x is not None and pow(a, x, p) != y):
            raise ValueError('Метод Шенкса и перебор дали разные результаты')
        print(f"{'Шенкс':>10} | {'Перебор':>10}")
        print(f'{str(x):>10} | {str(expected):>10}')



def task13_2(p_values):
    print('\nЗадание 13.2: количество умножений')
    print(f"{'a':>5} | {'x':>9} | {'p':>9} | {'log₂(x)':>9} | {'Умножений':>9} | {'2log₂(x)':>10}")
    examples = ((3, 100, 7), (5, 701, 11), (7, 1024, 1009),
                (2, 65535, 65537), (11, 1000000, 1000003), (3, 1, 17))
    for a, x, p in examples:
        y, count = fast_power(a, x, p)
        lower = log2(x)
        if y != pow(a, x, p) or not lower <= count <= 2 * lower:
            raise ValueError('Ошибка результата или количества умножений')
        print(f'{a:>5} | {x:>9} | {p:>9} | {lower:>9.3f} | {count:>9} | {2 * lower:>10.3f}')

    rng = random.Random(2)
    print('\n13.2: время, 10 примеров × 1000 повторов')
    print(f"{'p':>10} | {'t ср., мкс':>10} | {'Умнож. ср.':>10} | {'t/log₂(p)':>11} | {'Умнож./log₂p':>11}")
    for p in p_values:
        samples = [(rng.randrange(1, p), rng.randrange(1, p), p) for _ in range(10)]
        times = []
        counts = []
        for args in samples:
            y, count = fast_power(*args)
            if y != pow(*args):
                raise ValueError('Ошибка быстрого возведения в степень')
            times.append(measure(fast_power, args, 1000))
            counts.append(count)
        time = sum(times) / 10
        count = sum(counts) / 10
        print(f'{p:>10} | {time:>10.3f} | {count:>10.2f} | {time / log2(p):>11.4f} | {count / log2(p):>11.4f}')
    print('Оценка по числу умножений: O(log p), если x < p.')


def task13_3(p_values):
    rng = random.Random(3)
    print('\n13.3: Шенкс, 10 примеров × 10 повторов')
    print(f"{'p':>10} | {'t ср., мкс':>10} | {'Шаги ср.':>10} | {'t/√p':>10} | {'Шаги/√p':>10}")
    for p in p_values:
        # Берём y, для которого есть решение.
        samples = []
        for _ in range(10):
            a = rng.randrange(2, p)
            x = rng.randrange(1, p)
            y, _ = fast_power(a, x, p)
            samples.append((a, y, p))
        times = []
        steps = []
        for a, y, p in samples:
            x, count = shanks(a, y, p)
            if x is None or pow(a, x, p) != y:
                raise ValueError('Ошибка метода Шенкса')
            times.append(measure(shanks, (a, y, p), 10))
            steps.append(count)
        time = sum(times) / 10
        count = sum(steps) / 10
        print(f'{p:>10} | {time:>10.3f} | {count:>10.2f} | {time / sqrt(p):>10.4f} | {count / sqrt(p):>10.4f}')
    print('Оценка по числу шагов: O(√p).')


if __name__ == '__main__':
    task13_1()
    p_values = [next_prime(2 ** bits) for bits in range(8, 29, 2)]
    task13_2(p_values)
    task13_3(p_values)
