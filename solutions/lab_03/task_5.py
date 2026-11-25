CATEGORIES = ("отличный", "хороший", "удовлетворительный", "недостаточный")


def mean(values):
    """Возвращает среднее или None для пустого списка."""
    if not values:
        return None

    total = 0
    for value in values:
        total += value
    return total / len(values)


def minimum(values):
    """Возвращает наименьший балл или None для пустого списка."""
    if not values:
        return None

    smallest = values[0]
    for value in values:
        if value < smallest:
            smallest = value
    return smallest


def maximum(values):
    """Возвращает наибольший балл или None для пустого списка."""
    if not values:
        return None

    largest = values[0]
    for value in values:
        if value > largest:
            largest = value
    return largest


def classify(score):
    """Возвращает категорию для среднего балла от 0 до 100."""
    if score >= 90:
        return "отличный"
    if score >= 75:
        return "хороший"
    if score >= 60:
        return "удовлетворительный"
    return "недостаточный"


def student_summary(name, results):
    """Возвращает имя, средний балл, крайние баллы и категорию."""
    average = mean(results)
    return {
        "name": name,
        "average": average,
        "minimum": minimum(results),
        "maximum": maximum(results),
        "category": "без результатов" if average is None else classify(average),
    }


def find_top_students(students):
    """Возвращает имена всех лидеров в порядке исходного словаря."""
    best_average = None
    leaders = []
    for name, results in students.items():
        average = mean(results)
        if average is None:
            continue
        if best_average is None or average > best_average:
            best_average = average
            leaders = [name]
        elif average == best_average:
            leaders.append(name)
    return leaders


def group_summary(students):
    """Возвращает сводку, рейтинг и индивидуальные результаты группы."""
    student_data = []
    category_counts = {category: 0 for category in CATEGORIES}
    no_results = 0
    total = 0
    result_count = 0
    ranking = []

    for name, results in students.items():
        summary = student_summary(name, results)
        student_data.append(summary)
        if not results:
            no_results += 1
            continue

        category_counts[summary["category"]] += 1
        ranking.append((name, summary["average"]))
        result_count += len(results)
        for score in results:
            total += score

    ranking.sort(key=lambda entry: entry[1], reverse=True)
    return {
        "students": student_data,
        "average": total / result_count if result_count else None,
        "categories": category_counts,
        "no_results": no_results,
        "leaders": find_top_students(students),
        "ranking": ranking,
    }


def format_report(student_data, group_data):
    """Формирует текстовый отчёт из индивидуальных данных и сводки."""
    lines = ["Учебные результаты"]
    if not student_data:
        lines.append("В группе нет студентов.")
    for student in student_data:
        name = student["name"]
        if student["average"] is None:
            lines.append(f"{name}: без результатов")
            continue
        lines.append(
            f"{name}: средний {student['average']:.2f}, "
            f"минимум {student['minimum']}, максимум {student['maximum']}, "
            f"категория «{student['category']}»"
        )

    average = group_data["average"]
    if average is None:
        lines.append("Средний балл группы: нет данных")
    else:
        lines.append(f"Средний балл группы: {average:.2f}")
    lines.append("Число студентов по категориям:")
    for category, count in group_data["categories"].items():
        lines.append(f"  {category}: {count}")
    lines.append(f"  без результатов: {group_data['no_results']}")

    leaders = ", ".join(group_data["leaders"])
    lines.append(f"Лидеры: {leaders or 'нет'}")
    lines.append("Рейтинг:")
    if not group_data["ranking"]:
        lines.append("  нет результатов")
    for position, (name, average) in enumerate(group_data["ranking"], start=1):
        lines.append(f"  {position}. {name} — {average:.2f}")
    return "\n".join(lines)


def run_checks(students):
    original = {name: results.copy() for name, results in students.items()}
    typical = group_summary(students)
    assert typical["average"] == 1032 / 13
    assert typical["leaders"] == ["Дарья"]
    assert typical["ranking"] == [
        ("Дарья", 93.75), ("Анна", 85.25), ("Борис", 200 / 3), ("Илья", 58.0),
    ]
    assert typical["categories"] == dict.fromkeys(CATEGORIES, 1)
    assert typical["students"][0] == {
        "name": "Анна", "average": 85.25, "minimum": 78,
        "maximum": 91, "category": "хороший",
    }
    assert students == original
    print("Обычная группа: средний 79.38, лидер Дарья")

    single = group_summary({"Анна": [90]})
    assert single["average"] == 90
    assert single["leaders"] == ["Анна"] and single["ranking"] == [("Анна", 90)]
    print("Один студент: средний 90.00, лидер Анна")

    tied = group_summary({"Анна": [80, 100], "Борис": [90], "Дарья": [89]})
    assert tied["leaders"] == ["Анна", "Борис"]
    assert tied["ranking"] == [("Анна", 90), ("Борис", 90), ("Дарья", 89)]
    print("Одинаковые средние: лидеры Анна и Борис, по 90.00")

    empty = group_summary({})
    assert empty["average"] is None and empty["leaders"] == []
    assert empty["students"] == [] and empty["ranking"] == []
    assert "В группе нет студентов." in format_report(empty["students"], empty)
    print("Пустая группа: средний отсутствует, лидеров нет")

    missing = group_summary({"Анна": [], "Борис": [60, 80]})
    assert missing["students"][0] == {
        "name": "Анна", "average": None, "minimum": None,
        "maximum": None, "category": "без результатов",
    }
    assert missing["no_results"] == 1 and missing["average"] == 70
    assert missing["leaders"] == ["Борис"] and missing["ranking"] == [("Борис", 70)]
    assert "Анна: без результатов" in format_report(missing["students"], missing)
    print("Студент без баллов: Анна без результатов, средний группы 70.00")

    boundaries = {
        0: "недостаточный", 59: "недостаточный", 60: "удовлетворительный",
        74: "удовлетворительный", 75: "хороший", 89: "хороший",
        90: "отличный", 100: "отличный",
    }
    boundary_group = group_summary({str(score): [score] for score in boundaries})
    for student in boundary_group["students"]:
        assert student["category"] == boundaries[int(student["name"])]
    assert boundary_group["categories"] == dict.fromkeys(CATEGORIES, 2)
    print("Границы 0, 59, 60, 74, 75, 89, 90, 100: по 2 студента в каждой категории")

    no_scores = group_summary({"Анна": [], "Борис": []})
    assert no_scores["no_results"] == 2 and no_scores["average"] is None
    assert no_scores["leaders"] == [] and no_scores["ranking"] == []
    print("Ни у кого нет баллов: 2 без результатов, средний отсутствует")


if __name__ == "__main__":
    students = {
        "Анна": [78, 91, 84, 88],
        "Борис": [60, 72, 68],
        "Дарья": [95, 93, 97, 90],
        "Илья": [55, 61],
    }
    group = group_summary(students)
    print(format_report(group["students"], group))
    print("\nПроверка сценариев")
    run_checks(students)
