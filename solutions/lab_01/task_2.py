a = 1000
b = a
c = int("1000")

# Исходный прогноз из отчёта: a == b, a is b, a == c и a is c дадут True.
print("Типы:", type(a), type(b), type(c))
print("Идентификаторы:", id(a), id(b), id(c))
print("a == b:", a == b)
print("a is b:", a is b)
print("a == c:", a == c)
print("a is c:", a is c)

c = None
print("c is None:", c is None)

first = "python"
second = "py" + "thon"

# Исходный прогноз из отчёта: first == second даст True, first is second — False.
print(first == second)
print(first is second)
