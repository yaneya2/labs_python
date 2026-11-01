import hashlib
import random
import time

HASH_BASE = 257
HASH_PRIME = 1_000_000_007


def hash_mod(key, m):
    return key % m


def hash_arith(key, m):
    h = 0
    for ch in str(key):
        h = (h * HASH_BASE + ord(ch)) % HASH_PRIME
    return h % m


def hash_crypto(key, m):
    digest = hashlib.sha256(str(key).encode()).digest()
    return int.from_bytes(digest, "big") % m


class Node:
    __slots__ = ("key", "next")

    def __init__(self, key, nxt=None):
        self.key = key
        self.next = nxt


class ChainHashTable:
    def __init__(self, m, hash_func=hash_mod):
        self.m = m
        self.hash_func = hash_func
        self.buckets = [None] * m
        self.size = 0
        self.steps = 0

    def insert(self, key):
        i = self.hash_func(key, self.m)
        cur = self.buckets[i]
        while cur is not None:
            self.steps += 1
            if cur.key == key:
                return False
            cur = cur.next
        self.buckets[i] = Node(key, self.buckets[i])
        self.size += 1
        return True

    def search(self, key):
        i = self.hash_func(key, self.m)
        cur = self.buckets[i]
        while cur is not None:
            self.steps += 1
            if cur.key == key:
                return True
            cur = cur.next
        return False

    def delete(self, key):
        i = self.hash_func(key, self.m)
        prev, cur = None, self.buckets[i]
        while cur is not None:
            self.steps += 1
            if cur.key == key:
                if prev is None:
                    self.buckets[i] = cur.next
                else:
                    prev.next = cur.next
                self.size -= 1
                return True
            prev, cur = cur, cur.next
        return False


KEY_RANGE = 10 ** 9


def random_keys(n):
    return random.sample(range(KEY_RANGE), n)


def build_table(keys, m, hash_func, table_class=ChainHashTable):
    t = table_class(m, hash_func)
    for k in keys:
        t.insert(k)
    return t


def measure_ops(table, keys, k):
    k = min(k, len(keys))
    existing = random.sample(keys, k)
    present = set(keys)
    new_keys = []
    while len(new_keys) < k:
        x = random.randrange(KEY_RANGE * 10)
        if x not in present:
            new_keys.append(x)
            present.add(x)

    result = {}
    for name, op, data in (
        ("поиск", table.search, existing),
        ("вставка", table.insert, new_keys),
        ("удаление", table.delete, existing),
    ):
        table.steps = 0
        start = time.perf_counter()
        for x in data:
            op(x)
        elapsed = time.perf_counter() - start
        result[name] = (elapsed / k * 1e6, table.steps / k)
    return result

EMPTY = object()
DELETED = object()


class OpenHashTable:
    def __init__(self, m, hash_func=hash_mod):
        self.m = m
        self.hash_func = hash_func
        self.keys = [EMPTY] * m
        self.values = [None] * m
        self.size = 0
        self.cnt_del = 0
        self.steps = 0

    def _find(self, key):
        i = self.hash_func(key, self.m)
        for j in range(self.m):
            idx = (i + j) % self.m
            self.steps += 1
            k = self.keys[idx]
            if k is EMPTY:
                return -1
            if k is not DELETED and k == key:
                return idx
        return -1

    def insert(self, key, value=None):
        i = self.hash_func(key, self.m)
        free = -1
        for j in range(self.m):
            idx = (i + j) % self.m
            self.steps += 1
            k = self.keys[idx]
            if k is EMPTY:
                if free < 0:
                    free = idx
                break
            if k is DELETED:
                if free < 0:
                    free = idx
            elif k == key:
                self.values[idx] = value
                return False
        if free < 0:
            raise OverflowError("хеш-таблица переполнена")
        if self.keys[free] is DELETED:
            self.cnt_del -= 1
        self.keys[free] = key
        self.values[free] = value
        self.size += 1
        return True

    def search(self, key):
        return self._find(key) >= 0

    def get(self, key, default=None):
        idx = self._find(key)
        return self.values[idx] if idx >= 0 else default

    def delete(self, key):
        idx = self._find(key)
        if idx < 0:
            return False
        self.keys[idx] = DELETED
        self.values[idx] = None
        self.size -= 1
        self.cnt_del += 1
        return True

    def max_cluster_length(self):
        if self.size + self.cnt_del == self.m:
            return self.m
        start = self.keys.index(EMPTY)
        best = cur = 0
        for j in range(1, self.m + 1):
            if self.keys[(start + j) % self.m] is EMPTY:
                cur = 0
            else:
                cur += 1
                best = max(best, cur)
        return best

    def print(self, mode="table"):
        if mode == "list":
            print(*[k for k in self.keys if k is not EMPTY and k is not DELETED])
        elif mode == "table":
            for i, k in enumerate(self.keys):
                if k is EMPTY:
                    print(f"[{i}]: (пусто)")
                elif k is DELETED:
                    print(f"[{i}]: (удалено)")
                else:
                    print(f"[{i}]: {k}")
        else:
            raise ValueError("mode должен быть 'list' или 'table'")



def measure_fill(table, keys, k):
    free = table.m - table.size
    k = max(1, min(k, free, len(keys)))
    existing = random.sample(keys, k)
    present = set(keys)
    fresh = []
    while len(fresh) < 2 * k:
        x = random.randrange(KEY_RANGE * 10)
        if x not in present:
            fresh.append(x)
            present.add(x)
    absent, new_keys = fresh[:k], fresh[k:]

    result = {}
    for name, op, data in (
        ("поиск", table.search, existing),
        ("промах", table.search, absent),
        ("вставка", table.insert, new_keys),
        ("удаление", table.delete, new_keys),
    ):
        table.steps = 0
        start = time.perf_counter()
        for x in data:
            op(x)
        elapsed = time.perf_counter() - start
        result[name] = (elapsed / k * 1e6, table.steps / k)
    return result


def task7_1(m=20000, fills=None, ops=200):
    fills = fills or [i for i in range(1, 101)]
    names = ["поиск", "вставка", "удаление"]

    print(f"Задание 7.1: открытая адресация, M = {m}, случайные данные")
    print(f"{'заполн.':>7} | " + " | ".join(f"{n:>13} мкс/шаги" for n in names)
          + f" | {'кластер':>7}")
    for p in fills:
        n = m * p // 100
        keys = random_keys(n)
        table = build_table(keys, m, hash_mod, OpenHashTable)
        longest = table.max_cluster_length()
        res = measure_fill(table, keys, ops)
        row = [f"{res[name][0]:8.2f}/{res[name][1]:7.2f}" for name in names]
        print(f"{p:>6}% | " + " | ".join(f"{r:>19}" for r in row)
              + f" | {longest:>7}")

def task7_2(sizes=None, ops_per_size=5000):
    sizes = sizes or list(range(50000, 100001, 10000))
    names = ["поиск", "вставка", "удаление"]

    print("Задание 7.2: цепочки и открытая адресация")
    print(f"{'N':>7} | " + " | ".join(f"{n:>9}: цепочки/откр. (мкс)" for n in names))
    for n in sizes:
        m =  n * 2
        keys = random_keys(n)
        chain = build_table(keys, m, hash_crypto, ChainHashTable)
        opened = build_table(keys, m, hash_crypto, OpenHashTable)
        res_c = measure_ops(chain, keys, ops_per_size)
        res_o = measure_ops(opened, keys, ops_per_size)
        cells = [f"{res_c[name][0]:6.2f} / {res_o[name][0]:6.2f}" for name in names]
        print(f"{n:>7} | " + " | ".join(f"{c:>26}" for c in cells))


class AssocArray:
    MAX_LOAD = 0.7

    def __init__(self, m=8, hash_func=hash_arith):
        self.hash_func = hash_func
        self.table = OpenHashTable(m, hash_func)

    def __len__(self):
        return self.table.size

    def _rehash(self, new_m):
        old = self.table
        self.table = OpenHashTable(new_m, self.hash_func)
        for k, v in zip(old.keys, old.values):
            if k is not EMPTY and k is not DELETED:
                self.table.insert(k, v)

    def __setitem__(self, key, value):
        t = self.table
        if (t.size + t.cnt_del + 1) / t.m > self.MAX_LOAD:
            self._rehash(t.m * 2 if t.size + 1 > t.m * self.MAX_LOAD / 2 else t.m)
        self.table.insert(key, value)

    def __getitem__(self, key):
        idx = self.table._find(key)
        if idx < 0:
            raise KeyError(key)
        return self.table.values[idx]

    def __delitem__(self, key):
        if not self.table.delete(key):
            raise KeyError(key)

    def __contains__(self, key):
        return self.table.search(key)

    def get(self, key, default=None):
        return self.table.get(key, default)

    def items(self):
        for k, v in zip(self.table.keys, self.table.values):
            if k is not EMPTY and k is not DELETED:
                yield k, v

    def print(self):
        for k, v in self.items():
            print(f"{k}: {v}")



if __name__ == "__main__":
    random.seed(1)
    print()
    task7_2()
    