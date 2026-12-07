import heapq
import math
import random
from io import BytesIO
from pathlib import Path


def frequencies(data):
    counts = {}
    for x in data:
        counts[x] = counts.get(x, 0) + 1
    return counts


def file_frequencies(path):
    return frequencies(Path(path).read_bytes())


def entropy(counts):
    n = sum(counts.values())
    return -sum((count / n) * math.log2(count / n)
                for count in counts.values() if count > 0) if n else 0.0


def huffman(counts):
    heap = []
    index = 0
    for symbol, count in counts.items():
        heapq.heappush(heap, (count, index, symbol))
        index += 1

    if not heap:
        return {}

    while len(heap) > 1:
        count1, _, left = heapq.heappop(heap)
        count2, _, right = heapq.heappop(heap)
        heapq.heappush(heap, (count1 + count2, index, (left, right)))
        index += 1

    codes = {}

    def walk(node, code):
        if isinstance(node, int):
            codes[node] = code or '0'
            return
        walk(node[0], code + '0')
        walk(node[1], code + '1')

    walk(heap[0][2], '')
    return codes


def shannon_fano(counts):
    symbols = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    codes = {}

    def split(items, code):
        if len(items) == 1:
            codes[items[0][0]] = code or '0'
            return

        total = sum(count for _, count in items)
        left_sum = 0
        best = 1
        difference = float('inf')
        for i in range(1, len(items)):
            left_sum += items[i - 1][1]
            current = abs(total - 2 * left_sum)
            if current < difference:
                difference = current
                best = i

        split(items[:best], code + '0')
        split(items[best:], code + '1')

    if symbols:
        split(symbols, '')
    return codes


def encode(data, codes):
    return ''.join(codes[x] for x in data)


def decode(bits, codes):
    symbols = {code: symbol for symbol, code in codes.items()}
    result = bytearray()
    current = ''
    for bit in bits:
        if bit not in '01':
            raise ValueError('Сообщение должно состоять из битов')
        current += bit
        if current in symbols:
            result.append(symbols[current])
            current = ''
    if current:
        raise ValueError('Неполное кодовое слово')
    return bytes(result)


def encoded_length(counts, codes):
    return sum(count * len(codes[symbol]) for symbol, count in counts.items())


def rle_encode(data):
    result = bytearray()
    if not data:
        return bytes(result)

    symbol = data[0]
    count = 1
    for x in data[1:]:
        if x == symbol and count < 255:
            count += 1
        else:
            result.extend((count, symbol))
            symbol = x
            count = 1
    result.extend((count, symbol))
    return bytes(result)


def rle_decode(data):
    if len(data) % 2:
        raise ValueError('Неполная пара RLE')
    result = bytearray()
    for i in range(0, len(data), 2):
        if data[i] == 0:
            raise ValueError('Длина серии должна быть положительной')
        result.extend(bytes([data[i + 1]]) * data[i])
    return bytes(result)


def make_samples(n=60000, seed=1):
    rng = random.Random(seed)
    text = ('Алгоритмы сжатия используют повторения и разные частоты символов. '
            'Более частым символам назначаются короткие кодовые слова.\n').encode('utf-8')
    samples = {
        'Текст UTF-8': (text * (n // len(text) + 1))[:n],
        'Случайные байты': bytes(rng.randrange(256) for _ in range(n)),
        'Один символ': b'A' * n,
        'Длинные серии': (b'A' * (n // 2) + b'B' * (n - n // 2)),
        'Чередование AB': (b'AB' * ((n + 1) // 2))[:n],
    }


    try:
        from PIL import Image
    except ImportError:
        print('PIL не установлен, изображения не будут созданы')
    else:
        image = Image.new('RGB', (256, 256))
        image.putdata([(x, y, (x + y) // 2) for y in range(256) for x in range(256)])
        for name, fmt in (('BMP', 'BMP'),('Gradient BMP', 'BMP'), ('JPEG', 'JPEG')):
            buffer = BytesIO()
            image.save(buffer, format=fmt)
            samples[name] = buffer.getvalue()
            if name == 'BMP':
                with open('lab_9_gradient.bmp', 'wb') as f:
                    f.write(buffer.getvalue())
            if name == 'Gradient BMP':
                with open('lab_9_gradient2.bmp', 'wb') as f:
                    f.write(buffer.getvalue())

    return samples
#подобрать bmp для сжатия

def task9_1(samples=None):
    if samples is None:
        samples = make_samples()

    print('\nЗадание 9.1: энтропия данных (символ = байт)')
    print(f"{'Данные':<20} | {'N, байт':>9} | {'Алфавит':>8} | {'H, бит/байт':>12} | {'log2(M)':>8}")
    samples['cameraman.bmp'] = open('lab_10_1/cameraman.bmp', 'rb').read()
    samples['cameraman_5.bmp'] = open('lab_10_1/cameraman_5.bmp', 'rb').read()
    samples['boats.bmp'] = open('boats.bmp', 'rb').read()
    samples['sailboat.bmp'] = open('sailboat.bmp', 'rb').read()
    for name, data in samples.items():
        counts = frequencies(data)
        maximum = math.log2(len(counts)) if counts else 0.0
        print(f'{name:<20} | {len(data):>9} | {len(counts):>8} | {entropy(counts):>12.4f} | {maximum:>8.4f}')


def task9_2(samples=None):
    if samples is None:
        samples = make_samples()
    samples = dict(samples)
    samples['Пример из лекции'] = b'ABBZZZYYYDKKKKKKK'
    samples['Разные длины кодов'] = b'A' * 35 + b'B' * 17 + b'C' * 17 + b'D' * 16 + b'E' * 15
    samples['cameraman.bmp'] = open('lab_10_1/cameraman.bmp', 'rb').read()
    samples['cameraman_5.bmp'] = open('lab_10_1/cameraman_5.bmp', 'rb').read()

    print('\nЗадание 9.2: длина сообщения без таблицы кодов, бит')
    print(f"{'Данные':<20} | {'Хаффман':>10} | {'Шеннон-Фано':>12} | {'Разница':>8}")
    for name, data in samples.items():
        counts = frequencies(data)
        h = encoded_length(counts, huffman(counts))
        sf = encoded_length(counts, shannon_fano(counts))
        print(f'{name:<20} | {h:>10} | {sf:>12} | {sf - h:>8}')


def task9_3(samples=None):
    if samples is None:
        samples = make_samples()

    print('\nЗадание 9.3: сравнение методов сжатия')
    print('H — энтропия байтов. L/N — бит на исходный байт, K = исходные биты / L.')
    print('Таблицы префиксных кодов не учитываются. RLE: 1 байт счётчика + 1 байт значения.')
    print(f"{'Данные':<20} | {'H':>6} | {'Метод':<12} | {'L, бит':>10} | {'L/N':>7} | {'K':>7}")
    for name, data in samples.items():
        counts = frequencies(data)
        lengths = [
            ('Хаффман', encoded_length(counts, huffman(counts))),
            ('Шеннон-Фано', encoded_length(counts, shannon_fano(counts))),
            ('RLE', len(rle_encode(data)) * 8),
        ]
        for method, length in lengths:
            average = length / len(data) if data else 0.0
            k = len(data) * 8 / length if length else 0.0
            print(f'{name:<20} | {entropy(counts):>6.3f} | {method:<12} | {length:>10} | {average:>7.3f} | {k:>7.3f}')


if __name__ == '__main__':
    samples = make_samples()
    task9_1(samples)
