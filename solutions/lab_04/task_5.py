from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable, Iterator
from datetime import datetime, timezone
from typing import overload

from task_4 import Course, Student, Submission


class CourseEvent(ABC):
    "Задает общий интерфейс события курса и хранит время его создания"

    def __init__(self) -> None:
        "Запоминает текущее время в UTC"
        self._created_at = datetime.now(timezone.utc)

    @property
    def created_at(self) -> datetime:
        "Возвращает время создания события"
        return self._created_at

    @property
    @abstractmethod
    def student_id(self) -> str:
        "Возвращает идентификатор студента, к которому относится событие"

    @abstractmethod
    def describe(self) -> str:
        "Возвращает короткое текстовое описание события"


class SubmissionEvent(CourseEvent):
    "Содержит готовую попытку сдачи и передает ее данные журналу"

    def __init__(self, submission: Submission) -> None:
        "Создает событие для переданной попытки"
        # super() вызывает конструктор CourseEvent, который сохраняет время создания
        super().__init__()
        self.submission = submission

    @property
    def student_id(self) -> str:
        "Берет идентификатор студента из попытки"
        return self.submission.student_id

    def describe(self) -> str:
        "Показывает работу, номер попытки и балл"
        item = self.submission
        return f"{item.student_id} сдал {item.laboratory_id}, попытка {item.attempt}, балл {item.score:g}"


class AttendanceEvent(CourseEvent):
    "Хранит запись о посещении одного занятия"

    def __init__(self, student_id: str, lesson: str) -> None:
        "Сохраняет идентификатор студента и название занятия"
        super().__init__()
        self._student_id = student_id
        self.lesson = lesson

    @property
    def student_id(self) -> str:
        "Возвращает идентификатор участника занятия"
        return self._student_id

    def describe(self) -> str:
        "Показывает посещенное занятие"
        return f"{self.student_id} посетил занятие «{self.lesson}»"


class CommentEvent(CourseEvent):
    "Хранит текст обратной связи для студента"

    def __init__(self, student_id: str, message: str) -> None:
        "Сохраняет идентификатор получателя обратной связи и текст"
        super().__init__()
        self._student_id = student_id
        self.message = message

    @property
    def student_id(self) -> str:
        "Возвращает идентификатор получателя обратной связи"
        return self._student_id

    def describe(self) -> str:
        "Показывает текст обратной связи"
        return f"Отзыв для {self.student_id} — {self.message}"


class DeadlineEvent(CourseEvent):
    "Хранит срок сдачи конкретной работы для студента"

    def __init__(self, student_id: str, laboratory_id: str, due_at: datetime) -> None:
        "Сохраняет студента, работу и дату ее сдачи"
        super().__init__()
        self._student_id = student_id
        self.laboratory_id = laboratory_id
        self.due_at = due_at

    @property
    def student_id(self) -> str:
        "Возвращает идентификатор студента, которому назначен срок"
        return self._student_id

    def describe(self) -> str:
        "Показывает срок сдачи в формате год-месяц-день и время"
        return f"Срок сдачи {self.laboratory_id} для {self.student_id} — {self.due_at.isoformat(timespec='minutes')}"


class CourseJournal:
    "Хранит события в порядке регистрации и выдает выборки по запросу"

    def __init__(self) -> None:
        "Создает пустой журнал событий"
        self._events: list[CourseEvent] = []

    def add_event(self, event: CourseEvent) -> None:
        "Добавляет событие в конец журнала"
        self._events.append(event)

    def __len__(self) -> int:
        "Возвращает количество зарегистрированных событий"
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        "Возвращает итератор событий в порядке добавления"
        return iter(self._events)

    @overload
    def __getitem__(self, index: int) -> CourseEvent:
        "Возвращает одно событие по индексу"

    @overload
    def __getitem__(self, index: slice) -> list[CourseEvent]:
        "Возвращает новый список выбранных событий"

    def __getitem__(self, index: int | slice) -> CourseEvent | list[CourseEvent]:
        "Передает списку индекс или срез, срез создает новый список"
        # journal[0] вернёт одно событие, а journal[3:6] — отдельный список выбранных событий
        return self._events[index]

    def __str__(self) -> str:
        "Показывает размер журнала понятным пользователю текстом"
        return f"Журнал курса, событий: {len(self)}"

    def __repr__(self) -> str:
        "Показывает размер журнала и типы событий для отладки"
        return f"CourseJournal(total={len(self)}, by_type={self.summary()['by_type']!r})"

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        "Лениво выдает события указанного студента"
        for event in self:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type[CourseEvent]) -> Iterator[CourseEvent]:
        "Лениво выдает события указанного типа и его подклассов"
        for event in self:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict[str, int | dict[str, int]]:
        "Возвращает новый словарь с числами событий по студентам и типам"
        by_student: dict[str, int] = {}
        by_type: dict[str, int] = {}
        for event in self:
            name = type(event).__name__
            by_type[name] = by_type.get(name, 0) + 1
            student_id = event.student_id
            by_student[student_id] = by_student.get(student_id, 0) + 1
        return {"total": len(self), "by_type": by_type, "by_student": by_student}


def render_timeline(events: Iterable[CourseEvent]) -> str:
    "Формирует временную шкалу, вызывая describe() у каждого события"
    # у всех вызываю describe(), а текст зависит от того, какое событие сейчас в event
    return "\n".join(
        f"{event.created_at.isoformat(timespec='seconds')}  {event.describe()}"
        for event in events
    )


class ScoreView:
    "Предоставляет повторяемый ленивый обход баллов из журнала"

    def __init__(self, journal: CourseJournal) -> None:
        "Запоминает журнал, из которого будут читаться попытки"
        self._journal = journal

    def __iter__(self) -> Iterator[float]:
        "Создает генератор баллов событий сдачи"
        # при каждом новом обходе снова иду по журналу и отдаю только баллы за сдачи
        for event in self._journal:
            if isinstance(event, SubmissionEvent):
                yield event.submission.score


class FilteredJournalView:
    "Предоставляет повторяемый ленивый обход по заданному условию"

    def __init__(self, journal: CourseJournal, predicate: Callable[[CourseEvent], bool]) -> None:
        "Сохраняет журнал и функцию отбора событий"
        self._journal = journal
        self._predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        "Создает генератор событий, для которых предикат возвращает True"
        # переданная функция решает, нужно ли показать конкретное событие
        for event in self._journal:
            if self._predicate(event):
                yield event


def _is_attendance(event: CourseEvent) -> bool:
    return isinstance(event, AttendanceEvent)


if __name__ == "__main__":
    course = Course()
    for student in (Student("s1", "Анна Орлова"), Student("s2", "Борис Котов"), Student("s3", "Вера Соколова")):
        course.add_student(student)
    journal = CourseJournal()
    assert len(course) == 3
    assert journal.summary() == {"total": 0, "by_type": {}, "by_student": {}}
    assert render_timeline(journal) == "" and list(ScoreView(journal)) == []

    events = (
        AttendanceEvent("s1", "Итераторы"),
        AttendanceEvent("s2", "Итераторы"),
        AttendanceEvent("s3", "Итераторы"),
        SubmissionEvent(Submission("s1", "lab4", 1, 70.0)),
        CommentEvent("s1", "Проверить пустой диапазон"),
        SubmissionEvent(Submission("s1", "lab4", 2, 95.0)),
        SubmissionEvent(Submission("s2", "lab4", 1, 80.0)),
        AttendanceEvent("s3", "Объектная модель"),
        SubmissionEvent(Submission("s3", "lab4", 1, 85.0)),
        CommentEvent("s3", "Объяснить композицию"),
    )
    for event in events:
        if isinstance(event, SubmissionEvent):
            course.submit(event.submission)
        journal.add_event(event)
    assert len(journal) == 10 and tuple(journal) == events
    assert journal[-1] is events[-1] and journal[3:6] == list(events[3:6])
    first_slice = journal[3:6]
    first_slice.clear()
    assert len(journal) == 10
    assert all(event.created_at.utcoffset() == timezone.utc.utcoffset(None) for event in journal)
    assert len(course.get_student("s1")) == 2
    assert list(journal.events_for_student("s1")) == [events[i] for i in (0, 3, 4, 5)]
    assert list(journal.events_by_type(AttendanceEvent)) == [events[i] for i in (0, 1, 2, 7)]
    assert list(journal.events_for_student("missing")) == []
    assert list(journal.events_by_type(DeadlineEvent)) == []
    print(str(journal), repr(journal))
    print("События s1:", [event.describe() for event in journal.events_for_student("s1")])
    print("Посещения:", [event.describe() for event in journal.events_by_type(AttendanceEvent)])
    print("Срез [3:6]:", [event.describe() for event in journal[3:6]])

    scores = ScoreView(journal)
    first_score_iterator = iter(scores)
    assert next(first_score_iterator) == 70.0 and next(iter(scores)) == 70.0
    assert list(first_score_iterator) == [95.0, 80.0, 85.0]
    assert list(scores) == [70.0, 95.0, 80.0, 85.0] == list(scores)
    average_score = sum(scores) / sum(1 for _ in scores)
    assert average_score == 82.5 and min(scores) == 70.0 and max(scores) == 95.0
    print("Баллы:", list(scores))
    print("Минимум, максимум, среднее:", min(scores), max(scores), average_score)

    goal_date = datetime(2026, 12, 10, 15, 0, tzinfo=timezone.utc)
    deadline = DeadlineEvent("s2", "lab4", goal_date)
    visit_view = FilteredJournalView(journal, _is_attendance)
    s2_view = FilteredJournalView(journal, lambda event: event.student_id == "s2")
    journal.add_event(deadline)
    assert list(visit_view) == list(journal.events_by_type(AttendanceEvent)) == list(visit_view)
    assert list(s2_view) == [events[1], events[6], deadline] == list(s2_view)
    print("Именованный предикат, посещений:", len(list(visit_view)))
    print("Предикат lambda, событий s2:", len(list(s2_view)))
    print("Повторные обходы представлений совпали:", list(visit_view) == list(visit_view), list(s2_view) == list(s2_view))

    expected_summary = {
        "total": 11,
        "by_type": {"AttendanceEvent": 4, "SubmissionEvent": 4, "CommentEvent": 2, "DeadlineEvent": 1},
        "by_student": {"s1": 4, "s2": 3, "s3": 4},
    }
    summary = journal.summary()
    assert summary == expected_summary
    print("Сводка:", summary)
    summary["total"] = 0
    assert journal.summary() == expected_summary

    timeline = render_timeline(journal)
    assert len(timeline.splitlines()) == 11 and timeline.endswith(deadline.describe())
    print("Временная шкала:")
    print(timeline)
    try:
        CourseEvent()
    except TypeError:
        print("Абстрактный CourseEvent нельзя создать напрямую")
    else:
        raise AssertionError("Разрешено создание абстрактного класса")
