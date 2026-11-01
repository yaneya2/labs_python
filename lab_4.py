import time
import sys
import random
import math

sys.setrecursionlimit(100000)

def fib1(n):
    if n == 1 or n == 2:
        return 1
    return fib1(n - 2) + fib1(n-1)

l = [-1] * 100000000
l[0] = 0
l[1] = 1

def fib2(n):
    if l[n] == -1:
        l[n] = fib2(n - 1) + fib2(n - 2)
    return l[n]

def fib3(n):
    if n == 1 or n == 2:
        return 1
    f1, f2 = 1, 1
    for _ in range(3, n + 1):
        f1, f2 = f2, f1 + f2
    return f2

def printn_1(n):
    if n == 1:
        print(1)
    else:
        print(n)
        printn_1(n - 1)

def print1_n(n):
    if n == 1:
        print(1)
    else:
        print1_n(n - 1)
        print(n)

def _printn_n(curr_n, n):
    if curr_n == n:
        print(n)
    else :
        print(curr_n)
        _printn_n(curr_n+1, n)
        
def printminn_n(n):
    _printn_n(-n, n)

def printn_np(n, m):
    if n == m:
        print(m)
    else:
        print(n)
        printn_np(n+1, m)


def print1_n_filtered(n, m):
    if n < 1:
        return
    print1_n_filtered(n - 1, m)
    if (m == 'even' and n % 2 == 0) or (m == 'odd' and n % 2 != 0):
        print(n)

def printn_1_filtered(n, m):
    if n < 1:
        return
    if (m == 'even' and n % 2 == 0) or (m == 'odd' and n % 2 != 0):
        print(n)
    printn_1_filtered(n - 1, m)

def print_neg_n_to_n_filtered(n, mode='even'):
    if n < 0:
        return
    if n == 0:
        if mode == 'even':
            print(0)
    else:
        if (mode == 'even' and n % 2 == 0) or (mode == 'odd' and n % 2 != 0):
            print(-n)
        print_neg_n_to_n_filtered(n - 1, mode)
        if (mode == 'even' and n % 2 == 0) or (mode == 'odd' and n % 2 != 0):
            print(n)


def printn_np_filtered(n, m, mode='even'):
    if n == m:
        if (mode == 'even' and n % 2 == 0) or (mode == 'odd' and n % 2 != 0):
            print(n)
    
    else:
        if (mode == 'even' and n % 2 == 0) or (mode == 'odd' and n % 2 != 0):
            print(n)
        printn_np_filtered(n+1, m, mode)


def test():
    print("fib1")
    for n in range(30, 40):
        start = time.perf_counter()
        fib1(n)
        elapsed = time.perf_counter() - start
        
        f_n = 2 ** n
        ratio = elapsed / f_n
        print(f"N = {n} | Время: {elapsed:.6f} сек | T(n)/2^n: {ratio:.2e}")

    print("\nfib2 & fib3")
    l = [-1] * 1000000
    l[0] = 0
    l[1] = 1

    for i in range(100, 500000, 10000):
        start_2 = time.perf_counter()
        fib2(i)
        elapsed_2 = time.perf_counter() - start_2
        ratio_2 = elapsed_2 / i

        start_3 = time.perf_counter()
        fib3(i)
        elapsed_3 = time.perf_counter() - start_3
        ratio_3 = elapsed_3 / i

        print(f"N = {i:4d} | Кэш: {elapsed_2:.8f} сек (T/N: {ratio_2:.2e}) | Цикл: {elapsed_3:.8f} сек (T/N: {ratio_3:.2e})")

print1_n_filtered(6, m = 'odd')
print('=================')
printn_1_filtered(7, 'even')
print('=================')
print_neg_n_to_n_filtered(5, 'odd')
print('=================')
printn_np_filtered(10, 15, mode='even')

comparisons = 0
swaps = 0

def partition(arr, l, r, mode='mid'):
    global comparisons, swaps
    pivot = 0
    if mode == 'mid':
        pivot = arr[(l + r) // 2]
    if mode == 'first':
        pivot = arr[l]
    if mode == 'last':
        pivot = arr[r]
    if mode == 'random':
        pivot = arr[random.randint(l, r)]
    i = l
    j = r
    while 1:
        while arr[i] < pivot:
            comparisons += 1
            i += 1
        comparisons += 1
        
        while arr[j] > pivot:
            comparisons += 1
            j -= 1
        comparisons += 1

        if i >= j:
            return j
        arr[i], arr[j] = arr[j], arr[i]
        swaps += 1
        i += 1
        j -= 1

def quick_sort(arr, l, r, mode='mid'):
    if l < r:
        p = partition(arr, l, r, mode)
        if p == r:
            quick_sort(arr, l, r - 1, mode)
        else:
            quick_sort(arr, l, p, mode)
            quick_sort(arr, p + 1, r, mode)

N = 100

arrays = {
    "Прямой порядок (отсортирован)": list(range(N)),
    "Обратный порядок": list(range(N, 0, -1)),
    "Случайный порядок": [random.randint(0, N) for _ in range(N)]
}

modes = ['first', 'last', 'mid', 'random']

print(f"{'Тип массива':<32} | {'Опорный':<8} | {'Всего операций'}| длина")
print("-" * 75)

for array_name, base_arr in arrays.items():
    for mode in modes:
        arr_to_sort = base_arr.copy()
        
        comparisons = 0
        swaps = 0
        
        quick_sort(arr_to_sort, 0, len(arr_to_sort) - 1, mode)
        
        total_ops = comparisons + swaps
        print(f"{array_name:<32} | {mode:<8} | {total_ops} | {len(arr_to_sort)}")