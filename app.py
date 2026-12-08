import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from cleaner import DataCleaner
from graphs import create_scatter_chart, create_fill_between_chart, create_nested_pie_chart


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Анализ расписания")
        self.root.geometry("850x650")
        top_frame = ttk.Frame(root, padding=8)
        top_frame.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(top_frame, text="Файл данных:").pack(side=tk.LEFT)
        self.entry_in = ttk.Entry(top_frame, width=20)
        self.entry_in.insert(0, "schedule_raw.csv")
        self.entry_in.pack(side=tk.LEFT, padx=5)

        ttk.Label(top_frame, text="Сохранить в:").pack(side=tk.LEFT)
        self.entry_out = ttk.Entry(top_frame, width=20)
        self.entry_out.insert(0, "schedule_clean.csv")
        self.entry_out.pack(side=tk.LEFT, padx=5)
        btn_process = ttk.Button(top_frame, text="Загрузить и рассчитать", command=self.process_and_plot)
        btn_process.pack(side=tk.LEFT, padx=10)

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.tab_anomalies = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_anomalies, text="Обнаруженные аномалии")
        self.txt_anomalies = tk.Text(self.tab_anomalies, wrap=tk.WORD)
        self.txt_anomalies.pack(fill=tk.BOTH, expand=True)

        self.tab_scatter = ttk.Frame(self.notebook)
        self.tab_fill = ttk.Frame(self.notebook)
        self.tab_pie = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_scatter, text="Зачёты и экзамены (scatter)")
        self.notebook.add(self.tab_fill, text="Пары в неделю (fill between)")
        self.notebook.add(self.tab_pie, text="Доли нагрузки (pie)")

    def process_and_plot(self):
        """Очистка, вывод аномалий и отрисовка графиков."""

        raw_file = self.entry_in.get().strip()
        clean_file = self.entry_out.get().strip()
        try:
            cleaner = DataCleaner(raw_file)
            clean_data, anomalies = cleaner.clean()
            cleaner.save_to_csv(clean_data, clean_file)

            self.txt_anomalies.delete("1.0", tk.END)
            self.txt_anomalies.insert(tk.END, f"Всего выявлено аномалий: {len(anomalies)}\n\n")
            for a in anomalies:
                self.txt_anomalies.insert(tk.END, f"{a}\n")
            self._embed_chart(self.tab_scatter, create_scatter_chart(clean_data))
            self._embed_chart(self.tab_fill, create_fill_between_chart(clean_data))
            self._embed_chart(self.tab_pie, create_nested_pie_chart(clean_data))

            messagebox.showinfo("Успех", f"{len(clean_data)} строк сохранено в '{clean_file}' ")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обработать файл:\n{e}")

    def _embed_chart(self, parent_tab: ttk.Frame, figure):
        """Очищает предыдущий график во вкладке и вставляет новый."""

        for widget in parent_tab.winfo_children():
            widget.destroy()
        canvas = FigureCanvasTkAgg(figure, master=parent_tab)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
