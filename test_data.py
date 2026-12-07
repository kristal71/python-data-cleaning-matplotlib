import random
from typing import List, Dict, Any
import csv

teachers: List[str] = [
    "Иванов Иван Иванович",
    "Петров Петр Петрович",
    "Сидоров Алексей Николаевич",
    "Смирнова Елена Васильевна",
    "Кузнецов Дмитрий Сергеевич",
    "Васильева Ольга Игоревна"
]

subjects: List[str] = [
    "Математический анализ",
    "Линейная алгебра",
    "Программирование на Python",
    "Базы данных",
    "Операционные системы",
    "Информационная безопасность",
    "Теория вероятностей",
    "Компьютерные сети"
]

directions: List[str] = ["ПМИ", "МКН", "ИБ", "КБ"]
load_types: List[str] = ["Лекции", "Практические", "Лабораторные", "Зачет", "Экзамен"]

def generate_group_name(direction: str, course: int, group_number: int) -> str:
    """Возвращает имя группы в правильном формате"""
    return f"{direction}-{course}{group_number}"


def generate_valid_schedule() -> Dict[str, Any]:
    """Генерирует одну правильную строку расписания"""

    course = random.randint(1, 4)
    semester = random.choice([1, 2])
    direction = random.choice(directions)
    teacher = random.choice(teachers)
    subject = random.choice(subjects)
    load_type = random.choice(load_types)

    if load_type == "Лекции" and random.random() < 0.30:
        dir2 = random.choice(directions)
        g1 = generate_group_name(direction, course, 1)
        g2 = generate_group_name(dir2, course, 2)
        separator = random.choice([", ", "; ", " / "])
        groups_str = f"{g1}{separator}{g2}"
        student_count = random.randint(30, 70)

    else:
        groups_str = generate_group_name(direction, course, 1)
        student_count = random.randint(15, 35)

    if load_type == "Зачет":
        hours = round(student_count * 0.3, 1)
    elif load_type == "Экзамен":
        hours = round(student_count * 0.5, 1)
    elif load_type in ["Лекции", "Практические"]:
        hours = float(random.choice([16, 32]))
    else:
        hours = float(random.choice([16, 32]))

    return {
        "ФИО": teacher,
        "Дисциплина": subject,
        "Группы": groups_str,
        "Семестр": str(semester),
        "Курс": str(course),
        "Вид нагрузки": load_type,
        "Часы": str(hours)
    }

def generate_incorrect_string(text: str) -> str:
    """Вносит изменения в строку так, чтобы она оказалась неправильной"""

    chance = random.random()
    if chance < 0.30:
        return text.lower()
    elif chance < 0.60:
        return f"   {text}  "
    elif chance < 0.85:
        return text.replace("О", "O").replace("С", "C").replace("а", "a")
    return text


def generate_name_options(load_type: str) -> str:
    """Генерирует сокращения и варианты обозначений одних и тех же названий."""

    abbreviations = {
        "Лекции": ["лек.", "лек", "Лекция", "лекции"],
        "Практические": ["практ.", "пр.", "практика", "Практ"],
        "Лабораторные": ["лаб.", "лаб. раб.", "лабы", "Лаб"],
        "Зачет": ["зач.", "зачет", "Зач"],
        "Экзамен": ["экз.", "экзамен", "Экз"]
    }

    if random.random() < 0.25:
        return random.choice(abbreviations[load_type])
    return load_type

def generate_numerical_logical_errors(dataset:List[Dict[str, str]]) -> None:
    """Добавляет некорректные числа, логические ошибки и пустые ячейки в словарь данных. """

    total = len(dataset)
    num_missing = int(total * 0.06)

    for _ in range(num_missing):
        row = random.choice(dataset)
        field_to_clear = random.choice(["Часы", "Семестр", "Курс"])
        row[field_to_clear] = random.choice(["", "NaN", "None"])
    num_invalid_numbers = int(total * 0.04)

    for _ in range(num_invalid_numbers):
        row = random.choice(dataset)
        row["Часы"] = random.choice(["-32.0", "-16", "999.5", "0", "ERROR"])

    num_logical_errors = int(total * 0.03)
    for _ in range(num_logical_errors):
        row = random.choice(dataset)
        row["Группы"] = "ПМИ-11 / КБ-41"
        row["Курс"] = "1"


def generate_and_save_raw_data(filename: str = "schedule_raw.csv", rows_count: int = 750):
    """Генерация csv файла с корректными и не корректными данными"""

    raw_data: List[Dict[str, str]] = [generate_valid_schedule() for _ in range(rows_count)]

    for row in raw_data:
        row["ФИО"] = generate_incorrect_string(row["ФИО"])
        row["Вид нагрузки"] = generate_name_options(row["Вид нагрузки"])

    generate_numerical_logical_errors(raw_data)
    num_duplicates = int(len(raw_data) * 0.04)

    for _ in range(num_duplicates):
        copy_row = random.choice(raw_data).copy()
        raw_data.append(copy_row)

    random.shuffle(raw_data)
    fieldnames = ["ФИО", "Дисциплина", "Группы", "Семестр", "Курс", "Вид нагрузки", "Часы"]

    with open(filename, mode="w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(raw_data)

    print(f"Файл '{filename}' сгенерирован.\n")
