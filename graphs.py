import numpy as np
from matplotlib.figure import Figure


def create_scatter_chart(data) -> Figure:
    """График с точками (scatter)"""

    fig = Figure(figsize=(6, 4), dpi=100)
    ax = fig.add_subplot(111)
    controls = [d for d in data if d["Вид нагрузки"] in ["Зачет", "Экзамен"]]
    courses = np.array([c["Курс"] for c in controls])
    y_vals = np.array([0 if c["Вид нагрузки"] == "Зачет" else 1 for c in controls])
    jitter_x = np.random.normal(0, 0.05, size=len(courses))
    jitter_y = np.random.normal(0, 0.05, size=len(y_vals))

    avg_sizes = []
    for c in controls:
        course_num = c["Курс"]
        load_type = c["Вид нагрузки"]
        course_items = [d for d in data if d["Курс"] == course_num]
        num_directions = len({d.get("Направление", "ПМИ") for d in course_items}) or 1
        type_count = sum(1 for item in controls if item["Курс"] == course_num and item["Вид нагрузки"] == load_type)
        avg_count = type_count / num_directions
        avg_sizes.append(avg_count * 30)

    sizes = np.array(avg_sizes)
    is_exam = (y_vals == 1)

    ax.scatter(courses[~is_exam] + jitter_x[~is_exam], y_vals[~is_exam] + jitter_y[~is_exam],
               s=sizes[~is_exam], c="lightpink", edgecolors="black", alpha=0.6, label="Зачет")
    ax.scatter(courses[is_exam] + jitter_x[is_exam], y_vals[is_exam] + jitter_y[is_exam],
               s=sizes[is_exam], c="palegreen", edgecolors="black", alpha=0.6, label="Экзамен")

    ax.set_xticks([1, 2, 3, 4])
    ax.set_xticklabels(["1 курс", "2 курс", "3 курс", "4 курс"])
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["Зачет", "Экзамен"])
    ax.set_title("Зачёты и экзамены по курсам (размер = среднее кол-во на курсе)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="upper right")
    fig.tight_layout()
    return fig


def create_fill_between_chart(data) -> Figure:
    """График с заливкой области (fill_between)"""

    fig = Figure(figsize=(6, 4), dpi=100)
    ax = fig.add_subplot(111)
    directions = ["ПМИ", "МКН", "ИБ", "КБ"]
    means, mins, maxs = [], [], []

    for d in directions:
        pairs = np.array([item["Пары_в_неделю"] for item in data if item["Направление"] == d])
        if len(pairs) > 0:
            means.append(float(np.mean(pairs)))
            mins.append(float(np.min(pairs)))
            maxs.append(float(np.max(pairs)))
        else:
            means.append(0);
            mins.append(0);
            maxs.append(0)

    x = np.arange(len(directions))
    ax.fill_between(x, mins, maxs, color="#ffbae1", alpha=0.5, label="Разброс")
    ax.plot(x, means, color="#f7058e", marker="o", linewidth=2, label="Среднее пар в неделю")

    ax.set_xticks(x)
    ax.set_xticklabels(directions)
    ax.set_ylabel("Пар в неделю")
    ax.set_title("Нагрузка по направлениям")
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend()
    fig.tight_layout()
    return fig


def create_nested_pie_chart(data) -> Figure:
    """Круговая диаграмма (pie)"""

    fig = Figure(figsize=(6, 4.5), dpi=100)
    ax = fig.add_subplot(111)
    categories = ["Лекции", "Практические", "Лабораторные", "Зачет", "Экзамен"]
    colors_sem2 = ["#f472b6", "#34d399", "#a78bfa", "#fbbf24", "#60a5fa"]
    colors_sem1 = ["#fbcfe8", "#a7f3d0", "#ddd6fe", "#fde68a", "#bfdbfe"]

    hours_sem1 = [sum(d["Часы"] for d in data if d["Семестр"] == 1 and d["Вид нагрузки"] == c) for c in categories]
    hours_sem2 = [sum(d["Часы"] for d in data if d["Семестр"] == 2 and d["Вид нагрузки"] == c) for c in categories]

    wedges, _ = ax.pie(hours_sem2, radius=1.0, colors=colors_sem2, wedgeprops=dict(width=0.3, edgecolor='w'))
    ax.pie(hours_sem1, radius=0.7, colors=colors_sem1, autopct='%1.0f%%', pctdistance=0.7, wedgeprops=dict(width=0.3, edgecolor='w'))

    ax.set_title("1 семестр внутри и 2 семестр снаружи")
    ax.legend(wedges, categories, loc="center left", bbox_to_anchor=(0.9, 0.5))
    fig.tight_layout()
    return fig