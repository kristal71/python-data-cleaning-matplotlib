import os
import tkinter as tk
from app import App
from test_data import generate_and_save_raw_data


def main():
    if not os.path.exists("schedule_raw.csv"):
        generate_and_save_raw_data()

    app_root = tk.Tk()
    app = App(app_root)
    app_root.mainloop()

if __name__ == '__main__':
    main()