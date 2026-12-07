import random
import struct
from hashlib import sha256, sha3_256
from math import gcd
from pathlib import Path
from subprocess import run

from lab_9 import encoded_length, entropy, frequencies, huffman


WIDTH = 256
HEIGHT = 256


def save_bmp(path, pixels, width, height, channels):
    palette = b''
    if channels == 1:
        palette = bytes(value for i in range(256) for value in (i, i, i, 0))

    row_size = width * channels
    padding = bytes(-row_size % 4)
    image_size = (row_size + len(padding)) * height
    offset = 14 + 40 + len(palette)
    colors = 256 if channels == 1 else 0

    with path.open('wb') as f:
        f.write(struct.pack('<2sIHHI', b'BM', offset + image_size, 0, 0, offset))
        f.write(struct.pack('<IiiHHIIiiII', 40, width, -height, 1, channels * 8,
                            0, image_size, 0, 0, colors, 0))
        f.write(palette)
        for start in range(0, len(pixels), row_size):
            row = pixels[start:start + row_size]
            if channels == 3:
                # На входе RGB, в BMP каналы идут в порядке BGR.
                bgr = bytearray(row_size)
                bgr[0::3], bgr[1::3], bgr[2::3] = row[2::3], row[1::3], row[0::3]
                row = bgr
            f.write(row)
            f.write(padding)


def bernoulli_bytes(length, p, rng):
    result = bytearray(length)
    for i in range(length):
        value = 0
        for bit in range(8):
            value |= (rng.random() < p) << bit
        result[i] = value
    return result


def task11_1():
    folder = Path('lab_11_1')
    folder.mkdir(exist_ok=True)
    rng = random.Random(1)

    print('Задание 11.1: схема Бернулли')
    for p in (0, 0.1, 0.25, 0.5, 0.75, 0.9, 1):
        gray = bernoulli_bytes(WIDTH * HEIGHT, p, rng)
        rgb = bernoulli_bytes(3 * WIDTH * HEIGHT, p, rng)
        save_bmp(folder / f'gray_{p}.bmp', gray, WIDTH, HEIGHT, 1)
        save_bmp(folder / f'rgb_{p}.bmp', rgb, WIDTH, HEIGHT, 3)
        print(f'p = {p:>4} | средняя яркость: {sum(gray) / len(gray):>6.2f}')

    p = 0.5
    rgb = bernoulli_bytes(3 * WIDTH * HEIGHT, p, rng)
    for active_channels in ('R', 'G', 'B', 'RG', 'RB', 'GB'):
        pixels = rgb.copy()
        for index, channel in enumerate('RGB'):
            if channel not in active_channels:
                pixels[index::3] = bytes(WIDTH * HEIGHT)
        name = f'rgb_{p}_{active_channels}.bmp'
        save_bmp(folder / name, pixels, WIDTH, HEIGHT, 3)
        print(f'p = {p:>4} | активные каналы: {active_channels:<2} | {name}')


def hash_bytes(length, hash_function=sha256):
    result = bytearray()
    for counter in range((length + 31) // 32):
        result.extend(hash_function(counter.to_bytes(8, 'big')).digest())
    return result[:length]


def tea_encrypt(left, right, key):
    total = 0
    mask = 0xFFFFFFFF
    k0, k1, k2, k3 = key

    for _ in range(32):
        total = (total + 0x9E3779B9) & mask
        left = (left + (((right << 4) + k0) ^ (right + total) ^ ((right >> 5) + k1))) & mask
        right = (right + (((left << 4) + k2) ^ (left + total) ^ ((left >> 5) + k3))) & mask

    return struct.pack('>II', left, right)


def tea_bytes(length):
    result = bytearray()
    key = struct.unpack('>4I', b'0123456789abcdef')
    for counter in range((length + 7) // 8):
        result.extend(tea_encrypt(counter >> 32, counter & 0xFFFFFFFF, key))
    return result[:length]


def rc4_bytes(length, key):
    state = list(range(256))
    j = 0
    for i in range(256):
        j = (j + state[i] + key[i % len(key)]) % 256
        state[i], state[j] = state[j], state[i]

    result = bytearray(length)
    i = j = 0
    for index in range(length):
        i = (i + 1) % 256
        j = (j + state[i]) % 256
        state[i], state[j] = state[j], state[i]
        result[index] = state[(state[i] + state[j]) % 256]
    return result


def openssl_encrypt(cipher, data, key, *options):
    return run(
        ['openssl', 'enc', cipher, '-K', key.hex(), '-nosalt', *options],
        input=data, capture_output=True, check=True,
    ).stdout


def task11_2():
    folder = Path('lab_11_2')
    folder.mkdir(exist_ok=True)
    length = WIDTH * HEIGHT
    key = b'0123456789abcdef'
    # AES шифрует блоки счётчика, ChaCha20 выдаёт гамму при шифровании нулей.
    counters = b''.join(counter.to_bytes(16, 'big')
                        for counter in range((length + 15) // 16))
    sequences = (
        ('sha256', hash_bytes(length)),
        ('tea', tea_bytes(length)),
        ('rc4', rc4_bytes(length, key)),
        ('sha3_256', hash_bytes(length, sha3_256)),
        ('aes_128', openssl_encrypt('-aes-128-ecb', counters, key, '-nopad')[:length]),
        ('chacha20', openssl_encrypt('-chacha20', bytes(length), key * 2,
                                     '-iv', bytes(16).hex())),
    )

    print('\nЗадание 11.2: энтропия и сжатие пикселей Хаффманом')
    print(f"{'Генератор':>9} | {'H, бит/байт':>11} | {'K':>7}")
    for name, pixels in sequences:
        save_bmp(folder / f'{name}.bmp', pixels, WIDTH, HEIGHT, 1)
        counts = frequencies(pixels)
        bits = encoded_length(counts, huffman(counts))
        print(f'{name:>9} | {entropy(counts):>11.4f} | {length * 8 / bits:>7.4f}')


def lcg_period(a, c, m, x0):
    positions = {}
    x = x0
    while x not in positions:
        positions[x] = len(positions)
        x = (a * x + c) % m
    return len(positions) - positions[x]


def prime_divisors(n):
    divisor = 2
    while divisor * divisor <= n:
        if n % divisor == 0:
            yield divisor
            while n % divisor == 0:
                n //= divisor
        divisor += 1
    if n > 1:
        yield n


def task11_3():
    cases = (
        ('Маленький период', ((2, 0, 16, 1), (15, 0, 16, 1), (1, 8, 16, 3))),
        ('Период меньше модуля', ((1, 2, 256, 1), (1, 3, 300, 2), (1, 4, 256, 3))),
        ('Полный период', ((5, 1, 256, 0), (21, 7, 100, 4), (7, 5, 81, 8))),
    )

    print('\nЗадание 11.3: периоды линейного конгруэнтного генератора')
    print('Условия теоремы Халла — Добелла')
    print('1. НОД(C, M) = 1')
    print('2. A − 1 делится на каждый простой делитель M')
    print('3. Если M делится на 4, то A − 1 тоже делится на 4')
    for title, parameters in cases:
        print(f'\n{title}')
        print(f"{'A':>4} | {'C':>4} | {'M':>4} | {'X0':>4} | {'Период':>6} | "
              f"{'Пункт 1':>7} | {'Пункт 2':>7} | {'Пункт 3':>7}")
        for a, c, m, x0 in parameters:
            period = lcg_period(a, c, m, x0)
            first = 'Да' if gcd(c, m) == 1 else 'Нет'
            second = 'Да' if all((a - 1) % p == 0 for p in prime_divisors(m)) else 'Нет'
            third = 'Да' if m % 4 != 0 or (a - 1) % 4 == 0 else 'Нет'
            print(f'{a:>4} | {c:>4} | {m:>4} | {x0:>4} | {period:>6} | '
                  f'{first:>7} | {second:>7} | {third:>7}')


if __name__ == '__main__':
    task11_1()
    task11_2()
    task11_3()
