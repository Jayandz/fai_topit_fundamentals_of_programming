from collections.abc import Iterator


class StepRange:
    "Итерируемый диапазон целых чисел с невключенной границей stop"

    def __init__(self, start: int, stop: int, step: int) -> None:
        "Сохраняет границы и проверяет шаг"
        if step == 0:
            raise ValueError("Шаг должен быть ненулевым")
        self._start = start
        self._stop = stop
        self._step = step

    def __iter__(self) -> Iterator[int]:
        "Создает независимый итератор с начальной позиции"
        # каждый обход начинает с start и двигает свою позицию
        return StepRangeIterator(self._start, self._stop, self._step)

    def __len__(self) -> int:
        "Вычисляет количество элементов по границам и шагу"
        distance = self._stop - self._start
        if self._step < 0:
            distance = -distance
        step_size = abs(self._step)
        # если есть остаток, округляю вверх, чтобы посчитать последний элемент до stop
        return max(0, (distance + step_size - 1) // step_size)

    def __contains__(self, value: object) -> bool:
        "Проверяет границы и попадание на один из целых шагов"
        if not isinstance(value, int):
            return False
        if self._step > 0:
            in_bounds = self._start <= value < self._stop
        else:
            in_bounds = self._stop < value <= self._start
        # если разность делится на шаг без остатка, до числа можно добраться от start
        return in_bounds and (value - self._start) % self._step == 0

    def __repr__(self) -> str:
        "Показывает параметры, из которых создан диапазон"
        return f"StepRange({self._start}, {self._stop}, {self._step})"


class StepRangeIterator:
    "Хранит позицию одного прохода по StepRange"

    def __init__(self, start: int, stop: int, step: int) -> None:
        "Устанавливает начальную позицию, границу и шаг"
        if step == 0:
            raise ValueError("Шаг должен быть ненулевым")
        self._current = start
        self._stop = stop
        self._step = step

    def __iter__(self) -> "StepRangeIterator":
        "Возвращает этот же итератор с текущей позицией"
        return self

    def __next__(self) -> int:
        "Возвращает текущее число и сдвигает позицию на шаг"
        # stop в диапазон не входит, а знак шага определяет направление проверки
        if self._step > 0:
            finished = self._current >= self._stop
        else:
            finished = self._current <= self._stop
        if finished:
            raise StopIteration
        # запоминаю число для ответа и двигаю позицию для следующего вызова
        value = self._current
        self._current += self._step
        return value


if __name__ == "__main__":
    for numbers, expected in (
        (StepRange(2, 11, 3), [2, 5, 8]),
        (StepRange(0, 5, 1), [0, 1, 2, 3, 4]),
        (StepRange(5, 0, -1), [5, 4, 3, 2, 1]),
        (StepRange(0, 0, 1), []),
        (StepRange(0, 5, -1), []),
        (StepRange(3, -5, -3), [3, 0, -3]),
    ):
        actual = list(numbers)
        assert actual == expected and len(numbers) == len(expected)
        print(f"{numbers!r}: {actual}, длина {len(numbers)}")

    try:
        StepRange(0, 5, 0)
    except ValueError as error:
        print("Нулевой шаг:", error)
    else:
        raise AssertionError("Нулевой шаг принят")

    numbers = StepRange(2, 11, 3)
    first, second = iter(numbers), iter(numbers)
    assert first is not second and iter(first) is first
    print(f"Начальные позиции: ({first._current}, {second._current})")
    for label, iterator, expected in (
        ("A", first, 2), ("B", second, 2),
        ("A", first, 5), ("B", second, 5),
        ("A", first, 8), ("B", second, 8),
    ):
        actual = next(iterator)
        assert actual == expected
        print(f"next({label}) → {actual}, позиции: ({first._current}, {second._current})")
    assert next(first, None) is None and next(second, None) is None
    assert list(numbers) == [2, 5, 8] == list(numbers)
    assert 5 in numbers and 6 not in numbers and 11 not in numbers
    assert -3 in StepRange(3, -5, -3) and -5 not in StepRange(3, -5, -3)

    large = StepRange(0, 1_000_000, 2)
    target = 999_998
    comparisons = 0
    found = False
    for value in large:
        comparisons += 1
        if value == target:
            found = True
            break
    assert (target in large) == found and comparisons == 500_000
    print(f"{target} in {large!r}: {found}")
    print(f"Явный обход: {comparisons} сравнений с искомым числом")
    print("__contains__: до двух сравнений границ, вычитание, остаток и сравнение с нулем")
