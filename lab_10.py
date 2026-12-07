import random
from pathlib import Path

from lab_9 import encoded_length, entropy, frequencies, huffman


def task10_1():
    for coin_bit in range(1, 9):
        with open('lab_10_1/cameraman.bmp', 'rb') as f:
            data = bytearray(f.read())

        offset = int.from_bytes(data[10:14], 'little')
        mask = (0xFF << coin_bit) & 0xFF

        for i in range(offset, len(data)):
            data[i] = (data[i] & mask) | random.getrandbits(coin_bit)

        with open(f'lab_10_1/cameraman_{coin_bit}.bmp', 'wb') as f:
            f.write(data)


def task10_2():
    folder = Path('lab_10_2')
    folder.mkdir(exist_ok=True)
    source = folder / 'cameraman.bmp'
    if not source.exists():
        source = Path('lab_10_1/cameraman.bmp')

    original = source.read_bytes()
    offset = int.from_bytes(original[10:14], 'little')
    length = len(original) - offset
    if length <= 0:
        raise ValueError('В BMP нет данных пикселей')

    rng = random.Random(1)
    positions = rng.sample(range(offset, len(original)), length)
    random_bits = [rng.getrandbits(1) for _ in positions]

    print('\nЗадание 10.2: один младший бит, сжатие пикселей Хаффманом')
    print(f"{'Заполненность':>13} | {'Исходные байты':>14} | {'Сжатые байты':>12} | {'K':>7}")
    for percent in range(0, 101, 10):
        data = bytearray(original)
        count = length * percent // 100

        for j in range(count):
            i = positions[j]
            data[i] = (data[i] & 0xFE) | random_bits[j]

        (folder / f'cameraman_{percent}.bmp').write_bytes(data)
        counts = frequencies(data[offset:])
        bits = encoded_length(counts, huffman(counts))
        compressed_bytes = (bits + 7) // 8
        k = length * 8 / bits
        print(f'{percent:>12}% | {length:>14} | {compressed_bytes:>12} | {k:>7.4f}')


def task10_3():
    with open('lab_10_1/cameraman.bmp', 'rb') as f:
        original = f.read()

    offset = int.from_bytes(original[10:14], 'little')
    pixels = original[offset:]
    length = len(pixels)

    rng = random.Random(1)
    positions = rng.sample(range(length), length)
    random_bytes = [rng.getrandbits(8) for _ in positions]

    print('\nЗадание 10.3: энтропия пикселей при замене младших битов')
    print(f"{'Бит на байт':>11} | {'Выбрано байтов':>14} | {'Заполненность':>13} | {'H, бит/байт':>11}")

    for coin_bit in range(1, 9):
        data = bytearray(pixels)
        mask = (1 << coin_bit) - 1
        previous_count = 0

        for percent in range(0, 101, 10):
            count = length * percent // 100
            for j in range(previous_count, count):
                i = positions[j]
                data[i] = (data[i] & (0xFF ^ mask)) | (random_bytes[j] & mask)
            previous_count = count

            filling = 100 * count * coin_bit / (8 * length)
            h = entropy(frequencies(data))
            print(f'{coin_bit:>11} | {percent:>13}% | {filling:>12.2f}% | {h:>11.4f}')


if __name__ == '__main__':
    task10_2()
    task10_3()
