import sys


LEVELS = ("недостаточный", "удовлетворительный", "хороший", "отличный")


def classify_record(score, work_type, absences):
    """Возвращает (уровень, пояснение) или (None, сообщение об ошибке)."""
    if score < 0 or score > 100:
        return None, "Балл должен быть от 0 до 100."
    elif absences < 0 or absences > 5:
        return None, "Число пропусков должно быть от 0 до 5."
    else:
        if score >= 90:
            level_index = 3
        elif score >= 75:
            level_index = 2
        elif score >= 60:
            level_index = 1
        else:
            level_index = 0

    if absences > 3 and level_index > 0:
        level_index -= 1

    match work_type:
        case "exam":
            description = "экзаменационная работа"
        case "project":
            description = "проектная работа"
        case "practice":
            description = "практическая работа"
        case _:
            description = "неизвестный тип работы"

    return LEVELS[level_index], description


def format_result(score, work_type, absences, level, description):
    record = f"{score} баллов, {work_type}, пропусков: {absences}"
    if level is None:
        return f"{record} — {description}"
    return f"{record} — {level}, {description}"


def show_group(records):
    counts = {level: 0 for level in LEVELS}
    for score, work_type, absences in records:
        level, description = classify_record(score, work_type, absences)
        print(format_result(score, work_type, absences, level, description))
        if level is not None:
            counts[level] += 1

    print("Сводка по уровням:")
    for level, count in counts.items():
        print(f"  {level}: {count}")
    return counts


def run_checks():
    cases = [
        ((0, "exam", 5), ("недостаточный", "экзаменационная работа")),
        ((59, "project", 0), ("недостаточный", "проектная работа")),
        ((60, "practice", 3), ("удовлетворительный", "практическая работа")),
        ((74, "exam", 4), ("недостаточный", "экзаменационная работа")),
        ((75, "project", 0), ("хороший", "проектная работа")),
        ((89, "practice", 5), ("удовлетворительный", "практическая работа")),
        ((90, "exam", 3), ("отличный", "экзаменационная работа")),
        ((100, "project", 0), ("отличный", "проектная работа")),
        ((-1, "exam", 0), (None, "Балл должен быть от 0 до 100.")),
        ((101, "exam", 0), (None, "Балл должен быть от 0 до 100.")),
        ((80, "practice", -1), (None, "Число пропусков должно быть от 0 до 5.")),
        ((80, "practice", 6), (None, "Число пропусков должно быть от 0 до 5.")),
        ((92, "other", 4), ("хороший", "неизвестный тип работы")),
    ]
    for record, expected in cases:
        actual = classify_record(*record)
        assert actual == expected, (record, expected, actual)
        print(format_result(*record, *actual))
    print(f"Проверок пройдено: {len(cases)}")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        print("Проверка сценариев")
        run_checks()
    else:
        score = int(input("Балл от 0 до 100: "))
        work_type = input("Тип работы (exam, project, practice): ").strip()
        absences = int(input("Число пропусков от 0 до 5: "))
        level, description = classify_record(score, work_type, absences)
        print(format_result(score, work_type, absences, level, description))

    print("\nРезультаты группы")
    records = [
        (0, "exam", 5), (59, "project", 0), (60, "practice", 3),
        (74, "exam", 4), (75, "project", 0), (89, "practice", 5),
        (90, "exam", 3), (100, "project", 0), (92, "practice", 4),
        (65, "project", 2),
    ]
    original_records = records.copy()
    counts = show_group(records)
    assert list(counts.values()) == [3, 3, 2, 2]
    assert records == original_records
