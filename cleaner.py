import csv
import re
import numpy as np


class DataCleaner:
    """Очистка расписания."""

    abbreviations = {
        "лекции": "Лекции", "лек.": "Лекции", "лек": "Лекции", "лекция": "Лекции",
        "практические": "Практические", "практ.": "Практические", "пр.": "Практические", "практика": "Практические",
        "лабораторные": "Лабораторные", "лаб.": "Лабораторные", "лаб. раб.": "Лабораторные", "лабы": "Лабораторные",
        "зачет": "Зачет", "зач.": "Зачет",
        "экзамен": "Экзамен", "экз.": "Экзамен"
    }
    directions = ["ПМИ", "МКН", "ИБ", "КБ"]

    def __init__(self, raw_filepath: str):
        self.raw_filepath = raw_filepath
        self.anomalies = []

    def clean(self):
        """Метод обработки данных.
        Возвращает кортеж из списка с очищенными строками и списка аномалий
        """

        with open(self.raw_filepath, mode="r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        unique_rows = []
        seen = set()

        for i, row in enumerate(rows, start=2):
            marker = tuple(row.values())
            if marker in seen:
                self.anomalies.append(f"В строке {i} удален дубликат.")
                continue
            seen.add(marker)
            unique_rows.append((i, row))

        parsed_data = []
        hours_list = []
        for i, row in unique_rows:
            fio = " ".join(row.get("ФИО", "").strip().split()).title()
            raw_load = row.get("Вид нагрузки", "").strip().lower()
            load_type = self.abbreviations.get(raw_load, "Другое")

            try:
                semester = int(row.get("Семестр", 0))
                course = int(row.get("Курс", 0))
                if semester not in (1, 2) or not (1 <= course <= 4):
                    raise ValueError
            except ValueError:
                self.anomalies.append(f"В строке {i} содержится некорректный семестр или курс: {row.get('Семестр')}, {row.get('Курс')}")
                continue

            groups_str = row.get("Группы", "")
            found_courses = set()
            for c in re.findall(r"[А-ЯA-Z]{2,3}-(\d)\d+", groups_str):
                found_courses.add(int(c))

            if len(found_courses) > 1:
                self.anomalies.append(f"В строке {i} объединены разные курсы: {groups_str}")
                continue

            dir_match = re.search(r"(ПМИ|МКН|ИБ|КБ)", groups_str.upper())
            direction = dir_match.group(1) if dir_match else "ПМИ"

            raw_hours = row.get("Часы", "").strip()
            hours = np.nan
            try:
                val = float(raw_hours)
                if 0 < val <= 150:
                    hours = val
                else:
                    self.anomalies.append(f"В строке {i} недопустимое число часов: {val}")
            except ValueError:
                self.anomalies.append(f"В строке {i} недопустимое число часов:'{raw_hours}'")
            if not np.isnan(hours):
                hours_list.append(hours)

            parsed_data.append({
                "line": i,
                "ФИО": fio,
                "Дисциплина": row.get("Дисциплина", "").strip(),
                "Группы": groups_str,
                "Направление": direction,
                "Семестр": semester,
                "Курс": course,
                "Вид нагрузки": load_type,
                "Часы": hours
            })

        median_hours = float(np.nanmedian(hours_list)) if hours_list else 32.0
        for item in parsed_data:
            if np.isnan(item["Часы"]):
                item["Часы"] = median_hours
                self.anomalies.append(f"В строке {item['line']} пропуск часов заполнен медианой: {median_hours}")

            item["Пары_в_неделю"] = round(item["Часы"] / 32.0, 2)

        return parsed_data, self.anomalies

    @staticmethod
    def save_to_csv(data, filepath: str) -> None:
        """Сохранение чистого набора данных."""

        if not data:
            return
        fieldnames = ["ФИО", "Дисциплина", "Группы", "Направление", "Семестр", "Курс", "Вид нагрузки", "Часы", "Пары_в_неделю"]
        with open(filepath, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(data)