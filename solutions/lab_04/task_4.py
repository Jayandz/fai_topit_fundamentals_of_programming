from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Submission:
    "Одна неизменяемая попытка сдачи лабораторной работы"

    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self) -> None:
        "Проверяет идентификаторы, номер попытки и балл"
        # dataclass заполняет поля, а потом вызывает эту проверку
        if not self.student_id.strip() or not self.laboratory_id.strip():
            raise ValueError("Идентификаторы должны быть непустыми")
        if type(self.attempt) is not int or self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным целым числом")
        if not 0 <= self.score <= 100:
            raise ValueError("Балл должен быть в диапазоне от 0 до 100")


class Student:
    "Хранит данные студента и его попытки сдачи"

    def __init__(self, student_id: str, name: str) -> None:
        "Проверяет данные студента и создает пустой список работ"
        if not self.is_valid_id(student_id):
            raise ValueError("Идентификатор студента должен быть непустым")
        if not name.strip():
            raise ValueError("Имя студента должно быть непустым")
        self._student_id = student_id
        self.name = name.strip()
        self._submissions: list[Submission] = []

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":
        "Создает студента из полного имени, убирая лишние пробелы"
        return cls(student_id, " ".join(full_name.split()))

    @staticmethod
    def is_valid_id(student_id: str) -> bool:
        "Проверяет, что в идентификаторе есть непробельный символ"
        return bool(student_id.strip())

    @property
    def student_id(self) -> str:
        "Возвращает идентификатор, по которому студент хранится в курсе"
        return self._student_id

    def add_submission(self, submission: Submission) -> None:
        "Добавляет попытку, принадлежащую этому студенту"
        if submission.student_id != self.student_id:
            raise ValueError("Попытка принадлежит другому студенту")
        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple[Submission, ...]:
        "Возвращает неизменяемый снимок попыток в порядке добавления"
        # отдаю кортеж, чтобы снаружи нельзя было добавить запись прямо во внутренний список
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        "Возвращает средний балл всех попыток или 0.0 при их отсутствии"
        # average_score читается без скобок, среднее считается в момент обращения
        if not self._submissions:
            return 0.0
        return sum(item.score for item in self._submissions) / len(self._submissions)

    def best_score(self, laboratory_id: str) -> float | None:
        "Возвращает лучший балл за работу или None при отсутствии попыток"
        return max(
            (item.score for item in self._submissions if item.laboratory_id == laboratory_id),
            default=None,
        )

    def sorted_submissions(self) -> list[Submission]:
        "Возвращает новый список по возрастанию номера попытки и балла"
        # при одинаковом номере попытки сравниваю баллы, исходный список остаётся в своём порядке
        return sorted(self._submissions, key=lambda item: (item.attempt, item.score))

    def __len__(self) -> int:
        "Возвращает число попыток"
        return len(self._submissions)

    def __iter__(self) -> Iterator[Submission]:
        "Возвращает итератор попыток в порядке добавления"
        return iter(self._submissions)

    def __str__(self) -> str:
        "Показывает имя и идентификатор студента"
        return f"{self.name} ({self.student_id})"

    def __repr__(self) -> str:
        "Показывает имя, идентификатор и число попыток для отладки"
        return f"Student(student_id={self.student_id!r}, name={self.name!r}, submissions={len(self)})"


class Course:
    "Хранит зарегистрированных студентов по идентификаторам"

    def __init__(self) -> None:
        "Создает пустой реестр студентов"
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        "Регистрирует студента с уникальным идентификатором"
        if student.student_id in self:
            raise ValueError(f"Студент {student.student_id} уже зарегистрирован")
        self._students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        "Возвращает зарегистрированного студента или возбуждает KeyError"
        return self._students[student_id]

    def submit(self, submission: Submission) -> None:
        "Передает попытку зарегистрированному студенту"
        # по ID из попытки нахожу студента, а он добавляет её к своим работам
        self.get_student(submission.student_id).add_submission(submission)

    def top_students(self, limit: int = 3) -> list[Student]:
        "Возвращает до limit студентов по убыванию среднего балла"
        if limit < 0:
            raise ValueError("Лимит должен быть неотрицательным")
        return sorted(self._students.values(), key=lambda item: -item.average_score)[:limit]

    def __contains__(self, student_id: object) -> bool:
        "Проверяет наличие студента по строковому идентификатору"
        return isinstance(student_id, str) and student_id in self._students

    def __len__(self) -> int:
        "Возвращает число зарегистрированных студентов"
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:
        "Возвращает итератор студентов в порядке регистрации"
        return iter(self._students.values())


if __name__ == "__main__":
    course = Course()
    anna = Student.from_full_name("s1", "  Анна   Орлова ")
    boris = Student("s2", "Борис Котов")
    empty_student = Student("s3", "Вера Соколова")
    for student in (anna, boris, empty_student):
        course.add_student(student)

    second = Submission("s1", "lab4", 2, 95.0)
    first = Submission("s1", "lab4", 1, 70.0)
    another_lab = Submission("s1", "lab5", 1, 60.0)
    for submission in (second, first, another_lab, Submission("s2", "lab4", 1, 80.0)):
        course.submit(submission)

    assert str(anna) == "Анна Орлова (s1)"
    assert Student.is_valid_id("s1") and not Student.is_valid_id(" ")
    assert first == Submission("s1", "lab4", 1, 70.0) and first != second
    assert anna.submissions == (second, first, another_lab)
    assert anna.sorted_submissions() == [another_lab, first, second]
    assert tuple(anna) == anna.submissions and next(iter(anna)) is second
    assert anna.submissions[0] is second
    assert anna.best_score("lab4") == 95.0 and anna.best_score("missing") is None
    assert len(anna) == 3 and anna.average_score == 75.0
    assert empty_student.average_score == 0.0
    assert len(course) == 3 and "s1" in course and "missing" not in course
    assert course.get_student("s1") is next(iter(course)) is anna
    assert [item.student_id for item in course.top_students()] == ["s2", "s1", "s3"]
    assert course.top_students(0) == []
    assert Submission("s1", "lab4", 1, 0).score == 0
    assert Submission("s1", "lab4", 1, 100).score == 100

    print(anna, repr(anna))
    print("Равенство попыток по полям:", first == Submission("s1", "lab4", 1, 70.0))
    print("Попытки в исходном порядке:", [(item.attempt, item.score) for item in anna])
    print("Отсортированные попытки:", [(item.attempt, item.score) for item in anna.sorted_submissions()])
    print("Число попыток, средний балл, лучший за lab4:", len(anna), anna.average_score, anna.best_score("lab4"))
    print("Курс, число студентов и наличие s1:", len(course), "s1" in course)
    print("Итератор курса:", [item.student_id for item in iter(course)])
    print("Рейтинг:", [(item.student_id, item.average_score) for item in course.top_students()])

    for invalid_fields in (
        ("", "lab4", 1, 80), ("s1", " ", 1, 80),
        ("s1", "lab4", 0, 80), ("s1", "lab4", 1.5, 80),
        ("s1", "lab4", 1, -1), ("s1", "lab4", 1, 101),
        ("s1", "lab4", 1, float("nan")),
    ):
        try:
            Submission(*invalid_fields)
        except ValueError as error:
            print(f"Отклонены {invalid_fields}: {error}")
        else:
            raise AssertionError("Некорректная попытка принята")

    for action, error_type in (
        (lambda: Student(" ", "Имя"), ValueError),
        (lambda: Student("s4", " "), ValueError),
        (lambda: anna.add_submission(Submission("s2", "lab4", 1, 90)), ValueError),
        (lambda: course.add_student(Student("s1", "Другое имя")), ValueError),
        (lambda: course.submit(Submission("missing", "lab4", 1, 90)), KeyError),
    ):
        try:
            action()
        except error_type as error:
            print(f"{type(error).__name__}: {error}")
        else:
            raise AssertionError("Нарушение инварианта осталось необработанным")
