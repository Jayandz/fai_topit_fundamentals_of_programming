import tracemalloc
from collections import deque
from collections.abc import Iterable, Iterator
from typing import TypeVar


T = TypeVar("T")


def read_measurements(lines: Iterable[str]) -> Iterator[float]:
    "Преобразует непустые строки в вещественные числа"
    for line in lines:
        # убираю пробелы по краям, чтобы строка из одних пробелов тоже пропускалась
        line = line.strip()
        if line:
            yield float(line)


def filter_range(values: Iterable[float], minimum: float, maximum: float) -> Iterator[float]:
    "Пропускает значения из закрытого диапазона [minimum, maximum]"
    for value in values:
        if minimum <= value <= maximum:
            yield value


def moving_average(values: Iterable[float], window_size: int) -> Iterator[float]:
    "Выдает скользящее среднее по каждому полному окну"
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным")
    # когда окно заполнено, при добавлении нового числа deque сам убирает самое старое
    window: deque[float] = deque(maxlen=window_size)
    for value in values:
        window.append(value)
        if len(window) == window_size:
            yield sum(window) / window_size


def take(n: int, iterable: Iterable[T]) -> Iterator[T]:
    "Выдает не более n первых элементов и не читает следующий"
    if n < 0:
        raise ValueError("Количество элементов должно быть неотрицательным")
    iterator = iter(iterable)
    for _ in range(n):
        try:
            item = next(iterator)
        except StopIteration:
            return
        yield item


def drop(n: int, iterable: Iterable[T]) -> Iterator[T]:
    "Пропускает до n первых элементов и выдает оставшиеся"
    if n < 0:
        raise ValueError("Количество элементов должно быть неотрицательным")
    iterator = iter(iterable)
    for _ in range(n):
        try:
            next(iterator)
        except StopIteration:
            return
    # первые n элементов пропустил, теперь выдаю всё, что осталось в том же итераторе
    yield from iterator


def batch(iterable: Iterable[T], size: int) -> Iterator[list[T]]:
    "Выдает пакеты по size элементов и сохраняет последний неполный пакет"
    if size <= 0:
        raise ValueError("Размер пакета должен быть положительным")
    packet = []
    for item in iterable:
        packet.append(item)
        if len(packet) == size:
            yield packet
            # для следующего пакета беру новый список, чтобы предыдущий остался как есть
            packet = []
    if packet:
        yield packet


def _measurements(lines: Iterable[str]) -> Iterator[float]:
    # сначала превращаю строки в числа, потом фильтрую их и считаю среднее по двум последним
    return moving_average(filter_range(read_measurements(lines), 10.0, 13.0), 2)


def _memory_experiment(eager: bool) -> tuple[float, int]:
    lines = (str(n) for n in range(100_000))
    tracemalloc.start()
    try:
        if eager:
            values = list(read_measurements(lines))
            filtered = list(filter_range(values, 0, 99_999))
            averages = list(moving_average(filtered, 1))
            result = sum(averages)
        else:
            values = read_measurements(lines)
            filtered = filter_range(values, 0, 99_999)
            averages = moving_average(filtered, 1)
            result = sum(averages)
        peak = tracemalloc.get_traced_memory()[1]
        return result, peak
    finally:
        tracemalloc.stop()


if __name__ == "__main__":
    raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]
    original = raw_lines.copy()
    numbers = list(read_measurements(raw_lines))
    filtered = list(filter_range(read_measurements(raw_lines), 10.0, 13.0))
    assert numbers == [10.0, 12.5, 100.0, 11.5, 13.0, 9.5]
    assert filtered == [10.0, 12.5, 11.5, 13.0]
    print("Отдельные проверки чтения и фильтрации:", numbers, filtered)

    pipeline = _measurements(raw_lines)
    first_two = next(pipeline), next(pipeline)
    # два средних уже выданы, list соберёт только остаток
    rest = list(pipeline)
    exhausted = list(pipeline)
    restarted = list(_measurements(raw_lines))
    assert (first_two, rest, exhausted) == ((11.25, 12.0), [12.25], [])
    assert restarted == [11.25, 12.0, 12.25] and raw_lines == original
    assert list(moving_average([], 2)) == []
    assert list(moving_average([1.0], 2)) == []
    assert list(moving_average([2.0], 1)) == [2.0]
    assert list(read_measurements([" ", " 2.5 "])) == [2.5]
    assert list(filter_range([0.0, 1.0, 2.0, 3.0], 1.0, 2.0)) == [1.0, 2.0]
    print("Первые два средних:", first_two)
    print("Остаток:", rest)
    print("Исчерпанный генератор:", exhausted)
    print("Новый конвейер:", restarted)

    even_squares = [n ** 2 for n in range(1, 21) if n % 2 == 0]
    lengths = {len(line) for line in raw_lines if line}
    squares = {n: n ** 2 for n in range(1, 11)}
    total_squares = sum(n ** 2 for n in range(100_000))
    assert total_squares == 333_328_333_350_000
    print("Квадраты четных:", even_squares)
    print("Длины непустых строк:", lengths)
    print("Словарь квадратов:", squares)
    print("Сумма квадратов:", total_squares)

    packets = list(batch(take(3, drop(0, _measurements(raw_lines))), 2))
    after_skip = list(batch(take(2, drop(1, _measurements(raw_lines))), 1))
    assert packets == [[11.25, 12.0], [12.25]]
    assert after_skip == [[12.0], [12.25]]
    iterator = iter("abc")
    assert list(take(0, iterator)) == []
    assert list(take(2, iterator)) == ["a", "b"] and next(iterator) == "c"
    assert list(take(5, "a")) == ["a"] and list(drop(5, "a")) == []
    assert list(batch([], 2)) == []
    print("Пакеты с последним неполным пакетом:", packets)
    print("Пакеты после пропуска первого среднего:", after_skip)

    for name, generator, message in (
        ("moving_average", moving_average([], 0), "Размер окна должен быть положительным"),
        ("take", take(-1, []), "Количество элементов должно быть неотрицательным"),
        ("drop", drop(-1, []), "Количество элементов должно быть неотрицательным"),
        ("batch", batch([], 0), "Размер пакета должен быть положительным"),
    ):
        try:
            next(generator)
        except ValueError as error:
            assert str(error) == message
            print(f"{name}: {type(error).__name__}: {error}")
        else:
            raise AssertionError("Некорректный аргумент принят")

    lazy_sum, lazy_peak = _memory_experiment(eager=False)
    eager_sum, eager_peak = _memory_experiment(eager=True)
    assert lazy_sum == eager_sum == 4_999_950_000.0
    print(f"100 000 чисел, сумма в обоих вариантах: {lazy_sum:.1f}")
    print(f"Пик tracemalloc: ленивый {lazy_peak} байт, списки {eager_peak} байт")
