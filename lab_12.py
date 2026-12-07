import json
import random
import struct
from pathlib import Path

from lab_9 import decode, encode, entropy, frequencies, huffman


LZW_LIMIT = 65536
ESCAPE = 255
FOLDER = Path('lab_12')
STATIC_DICTIONARIES = {
    'system.log': (b'2026-12-01T', b' INFO ', b' WARNING ', b' ERROR ',
                   b' service=worker ', b'event=job_started', b'event=job_finished',
                   b'event=job_failed', b' job_id='),
    'telemetry.csv': (b',warehouse_a,', b',warehouse_b,', b',warehouse_c,',
                      b',idle\n', b',moving\n', b',charging\n'),
    'responses.json': (b'"request_id":', b'"status":', b'"success"', b'"error"',
                       b'"service":', b'"catalog"', b'"warehouse"', b'"duration_ms":'),
}


def lzw_encode(data):
    dictionary = {bytes([i]): i for i in range(256)}
    result = bytearray()
    phrase = b''
    for value in data:
        next_byte = bytes([value])
        longer = phrase + next_byte
        if longer in dictionary:
            phrase = longer
        else:
            result.extend(struct.pack('<H', dictionary[phrase]))
            if len(dictionary) < LZW_LIMIT:
                dictionary[longer] = len(dictionary)
            phrase = next_byte

    if phrase:
        result.extend(struct.pack('<H', dictionary[phrase]))
    return bytes(result)


def lzw_decode(data):
    if not data:
        return b''

    codes = struct.iter_unpack('<H', data)
    dictionary = [bytes([i]) for i in range(256)]
    first, = next(codes)
    if first >= len(dictionary):
        raise ValueError('Некорректный первый код LZW')
    previous = dictionary[first]
    result = bytearray(previous)

    for code, in codes:
        if code < len(dictionary):
            phrase = dictionary[code]
        elif code == len(dictionary):
            # Кодер только что добавил фразу, которой ещё нет у декодера.
            phrase = previous + previous[:1]
        else:
            raise ValueError('Некорректный код LZW')

        result.extend(phrase)
        if len(dictionary) < LZW_LIMIT:
            dictionary.append(previous + phrase[:1])
        previous = phrase

    return bytes(result)


def huffman_pack(data):
    counts = dict(sorted(frequencies(data).items()))
    bits = encode(data, huffman(counts))
    padding = -len(bits) % 8
    padded = bits + '0' * padding
    payload = bytes(int(padded[i:i + 8], 2) for i in range(0, len(padded), 8))

    # Порядок символов фиксирован, чтобы восстановить то же дерево при равных частотах.
    header = bytearray(struct.pack('<H', len(counts)))
    for symbol, count in counts.items():
        header.extend(struct.pack('<BI', symbol, count))
    return bytes(header) + payload


def huffman_unpack(data):
    count, = struct.unpack_from('<H', data)
    offset = 2 + count * 5
    counts = dict(struct.iter_unpack('<BI', data[2:offset]))
    codes = huffman(counts)
    length = sum(counts[symbol] * len(code) for symbol, code in codes.items())
    payload = data[offset:]
    if len(payload) != (length + 7) // 8:
        raise ValueError('Некорректный размер потока Хаффмана')
    bits = ''.join(f'{value:08b}' for value in payload)
    result = decode(bits[:length], codes)
    if frequencies(result) != counts:
        raise ValueError('Некорректные частоты в потоке Хаффмана')
    return result


def static_encode(data, dictionary):
    phrases = sorted(enumerate(dictionary), key=lambda item: -len(item[1]))
    result = bytearray()
    i = 0
    while i < len(data):
        for code, phrase in phrases:
            if data.startswith(phrase, i):
                result.append(code)
                i += len(phrase)
                break
        else:
            value = data[i]
            if value < len(dictionary) or value == ESCAPE:
                result.append(ESCAPE)
            result.append(value)
            i += 1
    return bytes(result)


def static_decode(data, dictionary):
    result = bytearray()
    i = 0
    while i < len(data):
        code = data[i]
        i += 1
        if code == ESCAPE:
            if i == len(data):
                raise ValueError('После экранирования нет байта')
            result.append(data[i])
            i += 1
        elif code < len(dictionary):
            result.extend(dictionary[code])
        else:
            result.append(code)
    return bytes(result)


def make_samples():
    root = Path(__file__).resolve().parent
    rng = random.Random(1)
    logs = []
    telemetry = ['timestamp,robot,zone,battery,state\n']
    responses = []
    levels = ('INFO', 'WARNING', 'ERROR')
    events = ('job_started', 'job_finished', 'job_failed')

    for i in range(1200):
        status = rng.choices(range(3), weights=(7, 2, 1))[0]
        hour, minute = divmod(i, 60)
        logs.append(f'2026-12-01T{hour:02}:{minute:02}:00 {levels[status]} '
                    f'service=worker event={events[status]} job_id={i:04}\n')

        zone = rng.choice(('warehouse_a', 'warehouse_b', 'warehouse_c'))
        state = rng.choice(('idle', 'moving', 'charging'))
        telemetry.append(f'{i},{i % 12},{zone},{rng.randint(20, 100)},{state}\n')

        responses.append({
            'request_id': i,
            'status': 'error' if status == 2 else 'success',
            'service': rng.choice(('catalog', 'warehouse')),
            'duration_ms': rng.randint(2, 300),
        })

    samples = {
        'system.log': ''.join(logs).encode(),
        'telemetry.csv': ''.join(telemetry).encode(),
        'responses.json': json.dumps(responses, separators=(',', ':')).encode(),
        'lab_9.py': (root / 'lab_9.py').read_bytes(),
        'cameraman.bmp': (root / 'lab_10_1/cameraman.bmp').read_bytes(),
    }

    folder = FOLDER / 'input'
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in samples.items():
        (folder / name).write_bytes(data)
    return samples


def print_result(name, source, packed, previous=None):
    if previous is None:
        previous = source
    print(f'{name:<22} | {len(packed):>8} | {entropy(frequencies(packed)):>10.4f} | '
          f'{len(previous) / len(packed):>8.3f} | {len(source) / len(packed):>8.3f}')


def print_header():
    print(f"{'Файл и этап':<22} | {'Байты':>8} | {'H, бит/байт':>10} | "
          f"{'K этапа':>8} | {'K общий':>8}")


def task12_1(samples):
    folder = FOLDER / 'lzw'
    folder.mkdir(parents=True, exist_ok=True)
    compressed = {}

    print('Задание 12.1: LZW и Хаффман по исходным байтам')
    print('LZW: двухбайтовые индексы. В размер Хаффмана входит таблица частот.')
    print_header()
    for name, data in samples.items():
        packed = lzw_encode(data)
        direct = huffman_pack(data)
        if lzw_decode(packed) != data or huffman_unpack(direct) != data:
            raise ValueError(f'Ошибка распаковки {name}')
        (folder / f'{name}.lzw').write_bytes(packed)
        compressed[name] = packed

        print_result(name, data, data)
        print_result('  LZW', data, packed)
        print_result('  Хаффман', data, direct)
    return compressed


def task12_2(samples, compressed):
    folder = FOLDER / 'lzw_huffman'
    folder.mkdir(parents=True, exist_ok=True)

    print('\nЗадание 12.2: LZW, затем Хаффман')
    print('K этапа сравнивает с предыдущим этапом, K общий — с исходным файлом.')
    print_header()
    for name, data in samples.items():
        lzw_data = compressed[name]
        packed = huffman_pack(lzw_data)
        if lzw_decode(huffman_unpack(packed)) != data:
            raise ValueError(f'Ошибка распаковки {name}')
        (folder / f'{name}.lzw.huff').write_bytes(packed)

        print_result(name, data, data)
        print_result('  LZW', data, lzw_data)
        print_result('  LZW + Хаффман', data, packed, lzw_data)


def task12_3(samples):
    folder = FOLDER / 'static'
    folder.mkdir(parents=True, exist_ok=True)

    print('\nЗадание 12.3: статический словарь')
    print('Фразы заменяются однобайтовыми кодами. Словарь заранее известен обеим сторонам.')
    print_header()
    for name, dictionary in STATIC_DICTIONARIES.items():
        data = samples[name]
        packed = static_encode(data, dictionary)
        if static_decode(packed, dictionary) != data:
            raise ValueError(f'Ошибка распаковки {name}')
        (folder / f'{name}.static').write_bytes(packed)

        print_result(name, data, data)
        print_result('  Статический словарь', data, packed)


if __name__ == '__main__':
    samples = make_samples()
    compressed = task12_1(samples)
    task12_2(samples, compressed)
    task12_3(samples)
