import sys


def measurement_stats(values):
    """Вычисляет статистику непустого списка целых чисел."""
    total = 0
    smallest = values[0]
    largest = values[0]
    even_count = 0

    for value in values:
        total += value
        if value < smallest:
            smallest = value
        if value > largest:
            largest = value
        if value % 2 == 0:
            even_count += 1

    average = total / len(values)
    above_average = 0
    for value in values:
        if value > average:
            above_average += 1

    return total, smallest, largest, even_count, average, above_average


def linear_search(values, target):
    """Возвращает индекс первого вхождения и число сравнений с ключом."""
    comparisons = 0
    for index, value in enumerate(values):
        comparisons += 1
        if value == target:
            return index, comparisons
    return -1, comparisons


def is_prime(number):
    if number < 2:
        return False
    divisor = 2
    while divisor * divisor <= number:
        if number % divisor == 0:
            return False
        divisor += 1
    return True


def selection_sort(values):
    """Сортирует переданный список по возрастанию."""
    for left in range(len(values) - 1):
        smallest_index = left
        for index in range(left + 1, len(values)):
            if values[index] < values[smallest_index]:
                smallest_index = index
        values[left], values[smallest_index] = values[smallest_index], values[left]


def binary_search(values, target):
    #Возвращает индекс найденного элемента и число сравнений с ключом"""
    left = 0
    right = len(values) - 1
    comparisons = 0

    while left <= right:
        middle = (left + right) // 2
        value = values[middle]
        comparisons += 1
        if value == target:
            return middle, comparisons

        comparisons += 1
        if value < target:
            left = middle + 1
        else:
            right = middle - 1

    return -1, comparisons


def show_search_comparison():
    print("\nЧисло сравнений с ключом на одинаковых отсортированных списках")
    print(f"{'Размер':>6}  {'Ключ':>5}  {'Индекс':>6}  {'Линейный':>8}  {'Бинарный':>8}")
    for size in (10, 100, 1000):
        values = list(range(size, 0, -1))
        selection_sort(values)
        assert values == list(range(1, size + 1))

        for target in (size, size + 1):
            linear_index, linear_count = linear_search(values, target)
            binary_index, binary_count = binary_search(values, target)
            expected_index = size - 1 if target == size else -1
            assert linear_index == binary_index == expected_index
            print(f"{size:>6}  {target:>5}  {linear_index:>6}  {linear_count:>8}  {binary_count:>8}")


if __name__ == "__main__":
    measurements = [12, 15, 11, 18, 18, 9, 21, 15, 7, 18]
    stats = measurement_stats(measurements)
    assert stats == (144, 7, 21, 4, 14.4, 6)
    assert measurement_stats([-2]) == (-2, -2, -2, 1, -2.0, 0)
    total, smallest, largest, even_count, average, above_average = stats
    print(f"Сумма: {total}, минимум: {smallest}, максимум: {largest}")
    print(f"Чётных: {even_count}, среднее: {average}, выше среднего: {above_average}")

    if "--demo" in sys.argv:
        assert linear_search(measurements, 18) == (3, 4)
        assert linear_search(measurements, 100) == (-1, 10)
        assert binary_search([], 1) == (-1, 0)
        assert binary_search([1], 1) == (0, 1)
        targets = (18, 100)
    else:
        targets = (int(input("Введите число для линейного поиска: ")),)
    for target in targets:
        index, comparisons = linear_search(measurements, target)
        print(f"Число {target}: индекс {index}, сравнений {comparisons}")

    for number, expected in ((1, False), (2, True), (29, True), (49, False)):
        actual = is_prime(number)
        assert actual == expected
        print(f"{number}: простое — {actual}")

    show_search_comparison()
