from collections.abc import Callable, Sequence


course = "Основы программирования"


def arithmetic_mean(values: list[float]) -> float:
    """Возвращает среднее арифметическое непустого списка."""
    if not values:
        raise ValueError("Для среднего нужен хотя бы один результат.")

    total = 0.0
    for value in values:
        total += value
    return total / len(values)


def normalize_name(name: str) -> str:
    """Убирает лишние пробелы и оформляет каждую часть имени."""
    words = name.split()
    return " ".join(word.capitalize() for word in words)


def build_report(
    student: str,
    results: list[int],
    *,
    precision: int = 2,
    prefix: str = "Результат",
) -> str:
    """Возвращает отчёт или сообщение при отсутствии результатов."""
    student = normalize_name(student)
    if not results:
        return f"{prefix}: {student} — нет результатов"
    if precision < 0:
        return f"{prefix}: точность должна быть неотрицательной"

    average = arithmetic_mean(results)
    return f"{prefix}: {student} — средний балл {average:.{precision}f}"


def collect_tags(*tags: str, lowercase: bool = True) -> tuple[str, ...]:
    """Возвращает очищенные уникальные теги в порядке первого появления."""
    clean_tags = []
    seen = set()
    for tag in tags:
        tag = tag.strip()
        if lowercase:
            tag = tag.lower()
        if tag and tag not in seen:
            seen.add(tag)
            clean_tags.append(tag)
    return tuple(clean_tags)


def scope_demo() -> tuple[str, str, str, int]:
    topic = "Функции"
    before = topic

    def change_topic() -> tuple[str, int]:
        nonlocal topic
        suffix = " и области видимости"
        topic += suffix
        return course, len(topic)

    course_name, title_length = change_topic()
    return course_name, before, topic, title_length


def add_result(value: int, results: list[int] | None = None) -> list[int]:
    """Возвращает новый список с добавленным значением."""
    if results is None:
        results = []
    else:
        results = results.copy()
    results.append(value)
    return results


def apply_to_results(
    operation: Callable[[int], int],
    values: Sequence[int],
) -> list[int]:
    """Возвращает новый список из результатов вызова operation."""
    return [operation(value) for value in values]


def make_threshold_checker(threshold: int) -> Callable[[int], bool]:
    """Возвращает функцию, проверяющую, достигнут ли порог."""
    def check(score: int) -> bool:
        return score >= threshold

    return check


def add_bonus(score: int) -> int:
    return score + 5


if __name__ == "__main__":
    assert arithmetic_mean([2.0, 4.0, 6.0]) == 4.0
    assert arithmetic_mean(values=[5.0]) == 5.0
    assert arithmetic_mean([-3.0, 3.0]) == 0.0

    assert normalize_name("  аННа   иВАНОВА ") == "Анна Иванова"
    assert normalize_name(name="БОРИС") == "Борис"
    assert normalize_name("   ") == ""

    assert build_report("анна", [80, 85]) == "Результат: Анна — средний балл 82.50"
    assert build_report("борис", [70, 80], precision=1, prefix="Итог") == "Итог: Борис — средний балл 75.0"
    assert build_report(student="дарья", results=[]) == "Результат: Дарья — нет результатов"
    assert build_report("илья", [90], precision=-1) == "Результат: точность должна быть неотрицательной"

    assert collect_tags(" Python ", "python", "", "ИТМО") == ("python", "итмо")
    assert collect_tags(" A ", "a", "A", lowercase=False) == ("A", "a")
    assert collect_tags("", "  ") == ()

    print("Среднее:", arithmetic_mean(values=[80.0, 85.0]))
    print("Имя:", normalize_name("  аННа   иВАНОВА "))
    report_args = ["анна", [80, 85]]
    report_options = {"precision": 1, "prefix": "Итог"}
    print(build_report(*report_args, **report_options))
    tag_list = [" Python ", "python", "", "ИТМО"]
    print("Теги:", collect_tags(*tag_list))

    course_before = course
    course_name, topic_before, topic_after, title_length = scope_demo()
    assert topic_before == "Функции"
    assert topic_after == "Функции и области видимости"
    assert title_length == 27
    assert course == course_before == course_name
    print(f"{course_name}: {topic_before} → {topic_after} ({title_length} символов)")

    # В исходной функции add_result(value, results=[]) два вызова без
    # results используют один объект: после 70 и 90 в нём будет [70, 90].
    original = [70]
    assert add_result(90, original) == [70, 90]
    assert original == [70]
    first_result = add_result(70)
    second_result = add_result(90)
    assert first_result == [70] and second_result == [90]
    print("Независимые вызовы:", first_result, second_result)

    scores = [55, 75, 95]
    with_bonus = apply_to_results(add_bonus, scores)
    doubled = apply_to_results(lambda score: score * 2, scores)
    assert with_bonus == [60, 80, 100]
    assert doubled == [110, 150, 190]
    assert scores == [55, 75, 95]
    print("Именованная функция:", with_bonus)
    print("Lambda:", doubled)

    passed = make_threshold_checker(60)
    excellent = make_threshold_checker(90)
    assert passed(75) and not excellent(75)
    assert passed(60) and excellent(90)
    print("75 баллов при порогах 60 и 90:", passed(75), excellent(75))
