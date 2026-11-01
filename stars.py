
N_MAX = 12
LY_PER_PARSEC = 3.26156
stars = [
    {"name": "Сириус", "constellation": "Большой Пёс", "distance": 8.6, "mass": 2.02},
    {"name": "Проксима Центавра", "constellation": "Центавр", "distance": 4.24, "mass": 0.12},
    {"name": "Бетельгейзе", "constellation": "Орион", "distance": 548.0, "mass": 11.6},
    {"name": "Вега", "constellation": "Лира", "distance": 25.0, "mass": 2.14},
    {"name": "Альтаир", "constellation": "Орёл", "distance": 16.7, "mass": 1.79},
]
def input_float(prompt, positive=True):
    while True:
        raw = input(prompt).strip().replace(",", ".")
        try:
            value = float(raw)
        except ValueError:
            print("Ошибка: введите число.")
            continue
        if positive and value <= 0:
            print("Ошибка: значение должно быть больше нуля.")
            continue
        return value


def input_str(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Ошибка: строка не должна быть пустой.")


def print_table(items, distance_unit="св. лет", distance_key="distance"):
    if not items:
        print("Список пуст.")
        return

    headers = ["№", "Название", "Созвездие", f"Расстояние ({distance_unit})", "Масса (M)"]
    rows = []
    for i, s in enumerate(items, 1):
        rows.append([
            str(i),
            s["name"],
            s["constellation"],
            f"{s[distance_key]:.2f}",
            f"{s['mass']:.2f}",
        ])

    widths = [max(len(headers[c]), *(len(r[c]) for r in rows)) for c in range(len(headers))]
    sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

    def fmt(row):
        return "| " + " | ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)) + " |"

    print(sep)
    print(fmt(headers))
    print(sep)
    for r in rows:
        print(fmt(r))
    print(sep)

def show_all():
    print_table(stars)


def add_star():
    if len(stars) >= N_MAX:
        print(f"Невозможно добавить звезду: достигнут максимум ({N_MAX} элементов).")
        return
    name = input_str("Название звезды: ")
    constellation = input_str("Созвездие: ")
    distance = input_float("Расстояние от Солнца (в световых годах): ")
    mass = input_float("Масса (в массах Солнца): ")
    stars.append({
        "name": name,
        "constellation": constellation,
        "distance": distance,
        "mass": mass,
    })
    print("Звезда добавлена.")


def delete_star():
    if not stars:
        print("Невозможно удалить звезду: список пуст.")
        return
    print_table(stars)
    while True:
        raw = input(f"Введите номер звезды для удаления (1-{len(stars)}, 0 — отмена): ").strip()
        if not raw.isdigit():
            print("Ошибка: введите целое число.")
            continue
        num = int(raw)
        if num == 0:
            print("Удаление отменено.")
            return
        if 1 <= num <= len(stars):
            removed = stars.pop(num - 1)
            print(f"Звезда «{removed['name']}» удалена.")
            return
        print("Ошибка: нет звезды с таким номером.")


def sort_stars():
    if not stars:
        print("Список пуст, сортировать нечего.")
        return
    fields = {
        "1": ("name", "названию"),
        "2": ("constellation", "созвездию"),
        "3": ("distance", "расстоянию"),
        "4": ("mass", "массе"),
    }
    print("Сортировать по:")
    print("  1. Названию")
    print("  2. Созвездию")
    print("  3. Расстоянию")
    print("  4. Массе")
    choice = input("Ваш выбор: ").strip()
    if choice not in fields:
        print("Ошибка: неверный пункт.")
        return
    key, title = fields[choice]
    reverse = input("По убыванию? (д/н): ").strip().lower() in ("д", "y", "да", "yes")
    if key in ("name", "constellation"):
        stars.sort(key=lambda s: s[key].lower(), reverse=reverse)
    else:
        stars.sort(key=lambda s: s[key], reverse=reverse)
    print(f"Отсортировано по {title}.")
    print_table(stars)


def filter_by_mass():
    limit = input_float("Введите максимальную массу (в массах Солнца): ")
    result = [s for s in stars if s["mass"] <= limit]
    if not result:
        print(f"Звёзд с массой не более {limit} не найдено.")
        return
    print(f"Звёзды с массой не более {limit} M:")
    print_table(result)


def show_in_parsecs():
    converted = [dict(s, distance_pc=s["distance"] / LY_PER_PARSEC) for s in stars]
    print_table(converted, distance_unit="пк", distance_key="distance_pc")

MENU = """
===== Каталог звёзд нашей галактики =====
1. Вывод всех звёзд в виде таблицы
2. Выход из программы
3. Добавление новой звезды
4. Удаление звезды
5. Сортировка звёзд
6. Фильтрация (масса не превосходит заданной)
7. Вывод расстояний в парсеках
"""


def main():
    actions = {
        "1": show_all,
        "3": add_star,
        "4": delete_star,
        "5": sort_stars,
        "6": filter_by_mass,
        "7": show_in_parsecs,
    }
    while True:
        print(MENU)
        choice = input("Выберите пункт меню: ").strip()
        if choice == "2":
            print("До свидания!")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Ошибка: неверный пункт меню.")


if __name__ == "__main__":
    main()