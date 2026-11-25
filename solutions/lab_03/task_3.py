import sys


def add_submission(data, submission):
    student, laboratory, score = submission
    key = (student, laboratory)

    data["students"].add(student)
    data["labs"].add(laboratory)
    data["by_student"].setdefault(student, []).append((laboratory, score))
    data["by_lab"].setdefault(laboratory, set()).add(student)

    best = data["best"]
    if key not in best or score > best[key]:
        best[key] = score

    counts = data["counts"]
    counts[key] = counts.get(key, 0) + 1


def build_submission_index(submissions):
    data = {
        "students": set(),
        "labs": set(),
        "by_student": {},
        "by_lab": {},
        "best": {},
        "counts": {},
    }
    for submission in submissions:
        add_submission(data, submission)
    return data


def both_labs(data, first_lab, second_lab):
    return data["by_lab"].get(first_lab, set()) & data["by_lab"].get(second_lab, set())


def answer_query(data, query):
    match query.split():
        case ["student", student]:
            if student not in data["by_student"]:
                return "Студент не найден."
            return str(data["by_student"][student])
        case ["best", student, laboratory]:
            key = (student, laboratory)
            if key not in data["best"]:
                return "Попыток не найдено."
            return str(data["best"][key])
        case ["attempts", student, laboratory]:
            return str(data["counts"].get((student, laboratory), 0))
        case ["completed", laboratory]:
            if laboratory not in data["by_lab"]:
                return "Работа не найдена."
            return ", ".join(sorted(data["by_lab"][laboratory]))
        case _:
            return "Неизвестная команда или неверное число аргументов."


if __name__ == "__main__":
    submissions = [
        ("anna", "lab_01", 5),
        ("boris", "lab_01", 4),
        ("anna", "lab_02", 5),
        ("daria", "lab_01", 3),
        ("boris", "lab_02", 5),
        ("anna", "lab_01", 4),
    ]
    data = build_submission_index(submissions)
    assert data["students"] == {"anna", "boris", "daria"}
    assert data["labs"] == {"lab_01", "lab_02"}
    assert data["best"][("anna", "lab_01")] == 5
    assert data["counts"][("anna", "lab_01")] == 2
    assert both_labs(data, "lab_01", "lab_02") == {"anna", "boris"}

    print("Студенты:", ", ".join(sorted(data["students"])))
    print("Лабораторные:", ", ".join(sorted(data["labs"])))
    print("Попытки по студентам:", data["by_student"])
    print("Лучшие результаты:", data["best"])
    print("Число попыток:", data["counts"])
    print("Сдали обе:", ", ".join(sorted(both_labs(data, "lab_01", "lab_02"))))

    new_submission = ("daria", "lab_02", 4)
    submissions.append(new_submission)
    add_submission(data, new_submission)
    assert data["by_student"]["daria"] == [("lab_01", 3), ("lab_02", 4)]
    assert data["best"][("daria", "lab_02")] == 4
    assert data["counts"][("daria", "lab_02")] == 1
    assert both_labs(data, "lab_01", "lab_02") == {"anna", "boris", "daria"}
    print("Добавлена попытка:", new_submission)
    print("Теперь сдали обе:", ", ".join(sorted(both_labs(data, "lab_01", "lab_02"))))

    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        print(answer_query(data, query))
    else:
        queries = [
            ("student anna", "[('lab_01', 5), ('lab_02', 5), ('lab_01', 4)]"),
            ("best anna lab_01", "5"),
            ("attempts boris lab_02", "1"),
            ("completed lab_01", "anna, boris, daria"),
            ("student ivan", "Студент не найден."),
            ("best anna lab_03", "Попыток не найдено."),
            ("attempts anna lab_03", "0"),
            ("completed lab_03", "Работа не найдена."),
            ("help", "Неизвестная команда или неверное число аргументов."),
            ("best anna", "Неизвестная команда или неверное число аргументов."),
        ]
        for query, expected in queries:
            actual = answer_query(data, query)
            assert actual == expected, (query, expected, actual)
            print(f"{query} → {actual}")
