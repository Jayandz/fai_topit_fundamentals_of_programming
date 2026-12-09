def consume(iterable) -> list:
    # собираю элементы по одному через next(), пока итератор не закончится
    iterator = iter(iterable)
    items = []
    while True:
        try:
            item = next(iterator)
        except StopIteration:
            return items
        items.append(item)


def my_enumerate(iterable, start=0):
    # start — номер первого элемента
    number = start
    for item in iterable:
        yield number, item
        number += 1


def my_zip(first, second):
    first_iterator = iter(first)
    second_iterator = iter(second)
    while True:
        try:
            # беру по одному элементу из каждого источника
            left = next(first_iterator)
            right = next(second_iterator)
        except StopIteration:
            # если один источник закончился, следующей пары уже нет
            return
        # запятая собирает кортеж (left, right)
        # yield отдаёт пару и ставит цикл на паузу до следующего next()
        yield left, right


if __name__ == "__main__":
    from task_2 import StepRange

    values = [10, 20, 30]
    iterator = iter(values)
    print(iterator is values)
    print(iter(iterator) is iterator)
    print(next(iterator))
    print(next(iterator))
    print(next(iterator))
    # print(next(iterator))  # StopIteration в исходном эксперименте
    try:
        next(iterator)
    except StopIteration as error:
        print("Четвертый вызов next():", type(error).__name__)

    partial = iter(values)
    # забираю первое число, в consume останутся 20 и 30
    assert next(partial) == 10
    for label, source, expected in (
        ("Список", values, [10, 20, 30]),
        ("Кортеж", (1, 2), [1, 2]),
        ("Строка", "abc", ["a", "b", "c"]),
        ("range", range(3), [0, 1, 2]),
        ("Остаток итератора", partial, [20, 30]),
    ):
        result = consume(source)
        assert result == expected
        print(f"{label}: {result}")

    twice_list = consume(values), consume(values)
    fresh_iterator = iter(values)
    twice_iterator = consume(fresh_iterator), consume(fresh_iterator)
    assert twice_list == ([10, 20, 30], [10, 20, 30])
    assert twice_iterator == ([10, 20, 30], [])
    print("Два обхода списка:", twice_list)
    print("Два обхода одного итератора:", twice_iterator)

    for label, make_source, expected in (
        ("список", lambda: [10, 20], [10, 20]),
        ("строка", lambda: "ab", ["a", "b"]),
        ("генератор", lambda: (n * n for n in (2, 3)), [4, 9]),
        ("StepRange", lambda: StepRange(2, 11, 3), [2, 5, 8]),
    ):
        numbered = list(my_enumerate(make_source(), start=5))
        paired = list(my_zip(make_source(), "XY"))
        assert [item for _, item in numbered] == expected
        assert [number for number, _ in numbered] == list(range(5, 5 + len(expected)))
        assert paired == [(expected[0], "X"), (expected[1], "Y")]
        print(f"my_enumerate, {label}: {numbered}")
        print(f"my_zip, {label}: {paired}")

    assert list(my_zip([], "X")) == []
    assert list(my_zip("X", [])) == []
    assert list(my_zip("A", "XYZ")) == [("A", "X")]
