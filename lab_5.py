import random
import math
import sys
import inspect

sys.setrecursionlimit(1000000)


class TreeNode:
    comparisons = 0

    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None

    def add(self, data):
        TreeNode.comparisons += 1

        if data < self.data:
            if self.left:
                self.left.add(data)
            else:
                self.left = TreeNode(data)
        else:
            if self.right:
                self.right.add(data)
            else:
                self.right = TreeNode(data)

    def find(self, data):
        TreeNode.comparisons += 1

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

        print(self.data)

        if self.right:
            self.right.print_tree()

    def remove(self, data):
        TreeNode.comparisons += 1

        if data < self.data:
            if self.left:
                self.left = self.left.remove(data)
        elif data > self.data:
            if self.right:
                self.right = self.right.remove(data)
        else:
            if self.left is None and self.right is None:
                return None

            if self.left is None:
                return self.right

            if self.right is None:
                return self.left

            min_node = self.right

            while min_node.left:
                TreeNode.comparisons += 1
                min_node = min_node.left

            self.data = min_node.data
            self.right = self.right.remove(min_node.data)

        return self

    def height(self):
        if self.left is None and self.right is None:
            return 0
        if self.left is None:
            return 1 + self.right.height()
        if self.right is None:
            return 1 + self.left.height()
        else:
            return 1 + max(self.left.height(), self.right.height())

    def accumulate(self, operator, acc=None):
        if self.left is not None:
            acc = self.left.accumulate(operator, acc)

        if acc is None:
            acc = self.data
        else:
            acc = operator(acc, self.data)

        if self.right is not None:
            acc = self.right.accumulate(operator, acc)

        return acc


sizes = range(100000, 1000001, 100000)


def task5_1_add():
    print("ADD")
    print("n\tcomparisons\tlog2(n)\tC")

    for n in sizes:
        values = random.sample(range(10**9), n)

        tree = TreeNode(values[0])

        TreeNode.comparisons = 0

        for x in values[1:]:
            tree.add(x)

        average = TreeNode.comparisons / n
        log = math.log2(n)
        c = average / log

        print(f"{n}\t{average:.2f}\t\t{log:.2f}\t{c:.2f}")


def task5_1_find():
    print("\nFIND")
    print("n\tcomparisons\tlog2(n)\tC")

    for n in sizes:
        values = random.sample(range(10**9), n)

        tree = TreeNode(values[0])

        for x in values[1:]:
            tree.add(x)

        search_values = random.sample(values, 1000)

        TreeNode.comparisons = 0

        for x in search_values:
            tree.find(x)

        average = TreeNode.comparisons / 1000
        log = math.log2(n)
        c = average / log

        print(f"{n}\t{average:.2f}\t\t{log:.2f}\t{c:.2f}")


def task5_1_remove():
    print("\nREMOVE")
    print("n\tcomparisons\tlog2(n)\tC")

    for n in sizes:
        values = random.sample(range(10**9), n)

        tree = TreeNode(values[0])

        for x in values[1:]:
            tree.add(x)

        delete_values = random.sample(values, 1000)

        TreeNode.comparisons = 0

        for x in delete_values:
            tree = tree.remove(x)

        average = TreeNode.comparisons / 1000
        log = math.log2(n)
        c = average / log

        print(f"{n}\t{average:.2f}\t\t{log:.2f}\t{c:.2f}")


def task5_2():
    #добавить высоту левого и правого поддерева в таблицу
    ns = [2, 10] + [1000 * i for i in range(1, 10)]

    print("┌───────┬──────────┬─────────────┬──────────┬─────────────┬─────────────┬─────────────┬─────────────┬─────────────┬")
    print("│   n   │  log₂(n) │ H_ord / n   │ H_l_ord  │ H_r_ord     │H_rand       │ H_rand/log₂ │H_l_rand     │H_r_rand     │")
    print("├───────┼──────────┼─────────────┼──────────┼─────────────┼─────────────┼─────────────┼─────────────┼─────────────┤")

    ratios_ord = []
    ratios_rand = []

    for n in ns:
        l_sort = [i for i in range(n)]
        l_random = [random.randint(0, n) for _ in range(n)]

        tree_sort = TreeNode(l_sort[0])
        tree_random = TreeNode(l_random[0])

        for i in range(1, n):
            tree_sort.add(l_sort[i])
            tree_random.add(l_random[i])

        h_ord = tree_sort.height()
        h_rand = tree_random.height()
        lg = math.log2(n)
        h_l_rand = tree_random.left.height() if tree_random.left else 0
        h_r_rand = tree_random.right.height() if tree_random.right else 0
        h_l_sort = tree_sort.left.height() if tree_sort.left else 0
        h_r_sort = tree_sort.right.height() if tree_sort.right else 0

        r_ord = h_ord / n
        r_rand = h_rand / lg
        ratios_ord.append(r_ord)
        ratios_rand.append(r_rand)

        print(
            f"│ {n:>5} │ {lg:>8.2f} │ {r_ord:>11.4f} │ {h_l_sort:>8.2f} │ {h_r_sort:>11.4f} │ {h_rand:>11} "
            f"│ {r_rand:>11.2f} │ {h_l_rand:11.2f} │ {h_r_rand:>11.4f} │"
        )

    print("└───────┴──────────┴─────────────┴──────────┴─────────────┴─────────────┴─────────────┴─────────────┴─────────────┘")


def task5_3():
    n = 20
    values = random.sample(range(1, 500), n)
    tree = TreeNode(values[0])

    for x in values[1:]:
        tree.add(x)

    print("┌───────────────────────────┬────────────────────────────┐")
    print("│        ВЫРАЖЕНИЕ          │         РЕЗУЛЬТАТ          │")
    print("├───────────────────────────┼────────────────────────────┤")

    operators = [
        ("lambda x, y: x + y", lambda x, y: x + y),
        ("lambda x, y: x - y", lambda x, y: x - y),
        ("lambda x, y: x * y", lambda x, y: x * y),
        ("lambda x, y: min(x, y)", lambda x, y: min(x, y)),
        ("lambda x, y: max(x, y)", lambda x, y: max(x, y)),
    ]

    for name, op in operators:
        result = tree.accumulate(op)

        if isinstance(result, int) and len(str(result)) > 22:
            display_res = f"{str(result)[:21]}..."
        else:
            display_res = str(result)

        print(f"│ {name:<25} │ {display_res:<26} │")

    print("└───────────────────────────┴────────────────────────────┘")


if __name__ == "__main__":
    task5_2()
