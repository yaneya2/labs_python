from enum import Enum
import math
import random
import time

from lab_5 import TreeNode

class Color(Enum):
    RED = 'red'
    BLACK = 'black'

class RBTreeNode:
    steps = 0

    def __init__(self, data, color=Color.RED):
        self.data = data
        self.color = color
        self.left = None
        self.right = None
        self.parent = None

    def get_black_height(self):
        left_black_height = self.left.get_black_height() if self.left else 1
        right_black_height = self.right.get_black_height() if self.right else 1
        if left_black_height != right_black_height:
            raise ValueError("Чёрная высота путей различается")
        return left_black_height + (self.color == Color.BLACK)

    def height(self):
        left_height = self.left.height() if self.left else 0
        right_height = self.right.height() if self.right else 0
        return 1 + max(left_height, right_height)

    def is_correctly_colored(self):
        seen = set()

        def check(node, parent, lower, upper):
            if node is None:
                return 1
            if id(node) in seen or node.parent is not parent:
                return None
            seen.add(id(node))
            if node.color not in (Color.RED, Color.BLACK):
                return None
            if lower is not None and node.data <= lower:
                return None
            if upper is not None and node.data >= upper:
                return None
            if node.color == Color.RED and (
                (node.left is not None and node.left.color == Color.RED)
                or (node.right is not None and node.right.color == Color.RED)
            ):
                return None

            left_height = check(node.left, node, lower, node.data)
            right_height = check(node.right, node, node.data, upper)
            if left_height is None or right_height is None or left_height != right_height:
                return None
            return left_height + (node.color == Color.BLACK)

        if self.parent is None and self.color != Color.BLACK:
            return False
        return check(self, self.parent, None, None) is not None

    def rotate_left(self):
        RBTreeNode.steps += 1
        new_root = self.right
        self.right = new_root.left

        if new_root.left:
            new_root.left.parent = self

        new_root.parent = self.parent

        if self.parent is None:
            pass
        elif self == self.parent.left:
            self.parent.left = new_root
        else:
            self.parent.right = new_root

        new_root.left = self
        self.parent = new_root

    def rotate_right(self):
        RBTreeNode.steps += 1
        new_root = self.left
        self.left = new_root.right

        if new_root.right:
            new_root.right.parent = self

        new_root.parent = self.parent

        if self.parent is None:
            pass
        elif self == self.parent.right:
            self.parent.right = new_root
        else:
            self.parent.left = new_root

        new_root.right = self
        self.parent = new_root

    def fix_violation(self):
        RBTreeNode.steps += 1
        if self.parent is None:
            self.color = Color.BLACK
            return

        if self.parent.color == Color.BLACK:
            return

        grandparent = self.parent.parent
        if grandparent is None:
            return

        if self.parent == grandparent.left:
            uncle = grandparent.right
            if uncle and uncle.color == Color.RED:
                self.parent.color = Color.BLACK
                uncle.color = Color.BLACK
                grandparent.color = Color.RED
                grandparent.fix_violation()
            else:
                if self == self.parent.right:
                    self.parent.rotate_left()
                    self = self.left
                self.parent.color = Color.BLACK
                grandparent.color = Color.RED
                grandparent.rotate_right()
        else:
            uncle = grandparent.left
            if uncle and uncle.color == Color.RED:
                self.parent.color = Color.BLACK
                uncle.color = Color.BLACK
                grandparent.color = Color.RED
                grandparent.fix_violation()
            else:
                if self == self.parent.left:
                    self.parent.rotate_right()
                    self = self.right
                self.parent.color = Color.BLACK
                grandparent.color = Color.RED
                grandparent.rotate_left()

    def add(self, data):
        RBTreeNode.steps += 1
        if data == self.data:
            return False
        if data < self.data:
            if self.left:
                return self.left.add(data)
            else:
                new_node = RBTreeNode(data, color=Color.RED)
                new_node.parent = self
                self.left = new_node
                new_node.fix_violation()
        else:
            if self.right:
                return self.right.add(data)
            else:
                new_node = RBTreeNode(data, color=Color.RED)
                new_node.parent = self
                self.right = new_node
                new_node.fix_violation()
        return True

    def find(self, data):
        RBTreeNode.steps += 1
        if self.data == data:
            return self

        if data < self.data:
            if self.left:
                return self.left.find(data)
            return None
        else:
            if self.right:
                return self.right.find(data)
            return None

    def print_tree(self):
        if self.left:
            self.left.print_tree()

        print(f"{self.data} ({self.color.value})")

        if self.right:
            self.right.print_tree()

    def get_minimum(self):
        current = self
        RBTreeNode.steps += 1
        while current.left:
            current = current.left
            RBTreeNode.steps += 1
        return current


class RBTree:
    def __init__(self):
        self.root = None

    def add(self, data):
        if self.root is None:
            self.root = RBTreeNode(data, color=Color.BLACK)
            return True
        else:
            inserted = self.root.add(data)
            while self.root.parent:
                self.root = self.root.parent
            return inserted


    def find(self, data):
        if self.root:
            return self.root.find(data)
        return None

    def is_correctly_colored(self):
        return self.root is None or self.root.is_correctly_colored()


    def remove(self, data):
        node = self.find(data)
        if node is None:
            return False

        if node.left and node.right:
            successor = node.right.get_minimum()
            node.data = successor.data
            node = successor

        child = node.left if node.left else node.right
        parent = node.parent
        was_left = parent is not None and parent.left is node
        removed_color = node.color

        if parent is None:
            self.root = child
        elif was_left:
            parent.left = child
        else:
            parent.right = child

        if child is not None:
            child.parent = parent

        if removed_color == Color.BLACK:
            if child is not None and child.color == Color.RED:
                child.color = Color.BLACK
            elif parent is not None:
                self._fix_delete(parent, was_left)

        return True

    def _fix_delete(self, parent, was_left):
        while parent is not None:
            RBTreeNode.steps += 1
            sibling = parent.right if was_left else parent.left

            if sibling is not None and sibling.color == Color.RED:
                sibling.color = Color.BLACK
                parent.color = Color.RED
                if was_left:
                    parent.rotate_left()
                    sibling = parent.right
                else:
                    parent.rotate_right()
                    sibling = parent.left

            near = (sibling.left if was_left else sibling.right) if sibling else None
            far = (sibling.right if was_left else sibling.left) if sibling else None

            near_black = near is None or near.color == Color.BLACK
            far_black = far is None or far.color == Color.BLACK

            if near_black and far_black:
                if sibling is not None:
                    sibling.color = Color.RED
                if parent.color == Color.RED:
                    parent.color = Color.BLACK
                    break
                node = parent
                parent = node.parent
                if parent is not None:
                    was_left = parent.left is node
                continue

            if far_black:
                near.color = Color.BLACK
                sibling.color = Color.RED
                if was_left:
                    sibling.rotate_right()
                    sibling = parent.right
                    far = sibling.right
                else:
                    sibling.rotate_left()
                    sibling = parent.left
                    far = sibling.left

            sibling.color = parent.color
            parent.color = Color.BLACK
            if far is not None:
                far.color = Color.BLACK

            if was_left:
                parent.rotate_left()
            else:
                parent.rotate_right()
            break

        while self.root is not None and self.root.parent is not None:
            self.root = self.root.parent
        if self.root is not None:
            self.root.color = Color.BLACK



    def print_tree(self):
        if self.root:
            self.root.print_tree()


def measure_tree_ops(tree, search_keys, insert_keys, delete_keys):
    results = {}
    for name, operation, keys in (
        ("поиск", tree.find, search_keys),
        ("вставка", tree.add, insert_keys),
        ("удаление", tree.remove, delete_keys),
    ):
        RBTreeNode.steps = 0
        start = time.perf_counter()
        for key in keys:
            operation(key)
        elapsed = time.perf_counter() - start
        results[name] = (elapsed / len(keys) * 1e6, RBTreeNode.steps / len(keys))
    return results


def task8_1(sizes=None, ops=500, seed=1):
    if sizes is None:
        sizes = (100000, 200000, 400000, 800000, 160000)
    rng = random.Random(seed)
    names = ("поиск", "вставка", "удаление")

    print(f"Задание 8.1: красно-чёрное дерево, мкс/шаги/C (C = шаги/log₂N)")
    print(f"{'N':>7} | {'данные':>14} | " + " | ".join(f"{name:>24}" for name in names))

    for n in sizes:
        if n <= 0 or ops <= 0:
            raise ValueError("N и ops должны быть положительными")
        count = min(n, ops)
        for order in ("случайные", "упорядоченные"):
            if order == "случайные":
                values = rng.sample(range(20 * n), n + count)
                base_keys = values[:n]
                insert_keys = values[n:]
            else:
                base_keys = list(range(n))
                insert_keys = list(range(n, n + count))

            tree = RBTree()
            for key in base_keys:
                tree.add(key)

            search_keys = rng.sample(base_keys, count)
            delete_keys = rng.sample(base_keys, count)
            results = measure_tree_ops(tree, search_keys, insert_keys, delete_keys)
            if not tree.is_correctly_colored():
                raise AssertionError(f"Нарушены инварианты КЧД: N={n}, данные={order}")
            log_n = math.log2(max(n, 2))
            cells = [
                f"{results[name][0]:7.2f}/{results[name][1]:5.2f}/{results[name][1] / log_n:4.2f}"
                for name in names
            ]
            print(f"{n:>7} | {order:>14} | " + " | ".join(f"{cell:>24}" for cell in cells))


def measure_bst_ops(tree, search_keys, insert_keys, delete_keys):
    results = {}

    start = time.perf_counter()
    for key in search_keys:
        tree.find(key)
    results["поиск"] = (time.perf_counter() - start) / len(search_keys) * 1e6

    start = time.perf_counter()
    for key in insert_keys:
        tree.add(key)
    results["вставка"] = (time.perf_counter() - start) / len(insert_keys) * 1e6

    start = time.perf_counter()
    for key in delete_keys:
        tree = tree.remove(key)
    results["удаление"] = (time.perf_counter() - start) / len(delete_keys) * 1e6

    return results


def task8_2(sizes=None, ops=500, trials=1, seed=2):
    if sizes is None:
        sizes = (10000, 20000, 40000, 80000, 160000, 320000)
    if ops <= 0 or trials <= 0:
        raise ValueError("ops и trials должны быть положительными")

    rng = random.Random(seed)
    names = ("поиск", "вставка", "удаление")
    print(f"Задание 8.2: случайные данные, {trials} серии по {ops} операций")
    print("В каждой ячейке: BST мкс / КЧД мкс / КЧД/BST")
    print(f"{'N':>7} | " + " | ".join(f"{name:>25}" for name in names))

    for n in sizes:
        if n <= ops:
            raise ValueError("Каждое N должно быть больше числа измеряемых операций")
        totals = {name: [0.0, 0.0] for name in names}

        for trial in range(trials):
            values = rng.sample(range(20 * n), n + ops)
            base_keys = values[:n]
            insert_keys = values[n:]
            search_keys = rng.sample(base_keys, ops)
            delete_keys = rng.sample(base_keys, ops)

            bst = TreeNode(base_keys[0])
            rb = RBTree()
            rb.add(base_keys[0])
            for key in base_keys[1:]:
                bst.add(key)
                rb.add(key)

            if trial % 2 == 0:
                bst_results = measure_bst_ops(bst, search_keys, insert_keys, delete_keys)
                rb_results = measure_tree_ops(rb, search_keys, insert_keys, delete_keys)
            else:
                rb_results = measure_tree_ops(rb, search_keys, insert_keys, delete_keys)
                bst_results = measure_bst_ops(bst, search_keys, insert_keys, delete_keys)

            if not rb.is_correctly_colored():
                raise AssertionError(f"Нарушены инварианты КЧД: N={n}, повтор={trial}")
            for name in names:
                totals[name][0] += bst_results[name]
                totals[name][1] += rb_results[name][0]

        cells = []
        for name in names:
            bst_us = totals[name][0] / trials
            rb_us = totals[name][1] / trials
            cells.append(f"{bst_us:7.2f} / {rb_us:7.2f} / {rb_us / bst_us:4.2f}")
        print(f"{n:>7} | " + " | ".join(f"{cell:>25}" for cell in cells))


def balance_metrics(root):
    def walk(node):
        if node is None:
            return 0, 0, 0, 0

        left_height, left_count, left_sum, left_max = walk(node.left)
        right_height, right_count, right_sum, right_max = walk(node.right)
        difference = abs(left_height - right_height)
        height = 1 + max(left_height, right_height)
        count = 1 + left_count + right_count
        difference_sum = difference + left_sum + right_sum
        maximum = max(difference, left_max, right_max)
        return height, count, difference_sum, maximum

    _, count, difference_sum, maximum = walk(root)
    return maximum, difference_sum / count if count else 0.0, count


def task8_3(sizes=None, trials=1, seed=3):
    if sizes is None:
        sizes = (1000, 2000, 4000, 8000, 16000, 32000, 64000, 100000)
    if trials <= 0:
        raise ValueError("trials должно быть положительным")

    rng = random.Random(seed)
    print(f"Задание 8.3: разница высот поддеревьев, {trials} случайные серии")
    print("Максимум и среднее по вершинам; в таблице среднее по сериям")
    print(f"{'N':>7} | {'макс. BST':>10} | {'макс. КЧД':>10} | {'сред. BST':>10} | {'сред. КЧД':>10}")

    for n in sizes:
        if n <= 0:
            raise ValueError("Каждое N должно быть положительным")
        totals = [0.0, 0.0, 0.0, 0.0]

        for _ in range(trials):
            values = rng.sample(range(20 * n), n)
            bst = TreeNode(values[0])
            rb = RBTree()
            rb.add(values[0])
            for key in values[1:]:
                bst.add(key)
                rb.add(key)

            bst_max, bst_mean, bst_count = balance_metrics(bst)
            rb_max, rb_mean, rb_count = balance_metrics(rb.root)
            if bst_count != n or rb_count != n or not rb.is_correctly_colored():
                raise AssertionError(f"Некорректное дерево при N={n}")
            for i, value in enumerate((bst_max, rb_max, bst_mean, rb_mean)):
                totals[i] += value

        print(f"{n:>7} | " + " | ".join(f"{value / trials:>10.2f}" for value in totals))

def counts_heights(node, l):
    if node is None:
        l[0] = l.get(0, 0) + 1
        return 0

    l_height = node.left.height() if node.left else 0
    r_height = node.right.height() if node.right else 0



    l[abs(l_height - r_height)] = l.get(abs(l_height - r_height), 0) + 1
    counts_heights(node.left, l)
    counts_heights(node.right, l)

def task8_4():
    rng = random.Random(42)
    values = rng.sample(range(32000), 16000)

    rb_tree = RBTree()

    for i in values:
        rb_tree.add(i)
    l = {}

    counts_heights(rb_tree.root, l)

    print(f"Задание 8.4: распределение чёрной высоты поддеревьев КЧД")
    print(l)

if __name__ == "__main__":
    task8_4()
