"""Графический интерфейс подбора смартфона."""
import tkinter as tk
from tkinter import ttk
from engine import recommend
from summary import summary, money
from knowledge import GOALS, DNS, DATE


# Обновляем пояснение при выборе строки или переключении флажка.
# При щелчке по строке tkinter передаёт событие, а при вызове из кнопки его нет.
def explain(event=None):
    selected = table.selection()
    if selected:
        index = int(selected[0])
        # По умолчанию показываем короткий ответ. Полный расчёт уже есть в строке.
        if not technical.get():
            show(summary(rows, index, details))
            return
        # В строке под индексом 2 хранится название, а в конце — список сработавших правил.
        row = rows[index]
        year, code, color, _ = DNS[row[2]]
        show(f"{row[2]} · {row[3]} · {year} г. · {color}\n"
             f"DNS № {code}\n" + row[-1])


def show(message):
    # Разрешаем запись только на время замены текста, чтобы его нельзя было случайно изменить.
    info.config(state="normal")
    info.delete("1.0", "end")
    for line in message.splitlines():
        style = "heading" if "  ·  " in line else "body"
        if line.startswith("− "):
            style = "limit"
        info.insert("end", line + "\n", style)
    info.yview_moveto(0)
    info.config(state="disabled")


# Эту функцию вызывает кнопка «Подобрать».
def calculate():
    # Старые результаты убираем сразу, даже если в новом запросе окажется ошибка.
    table.delete(*table.get_children())
    rows.clear()
    details.clear()
    technical.set(False)
    # Собираем только те задачи, которые пользователь отметил галочкой.
    answers = {key for key, var in checks.items() if var.get()}
    try:
        found, excluded = recommend(budget.get().strip(), system.get(),
                                    int(memory.get()), answers, details)
    except ValueError as error:
        status.config(text="Проверьте ввод")
        show(str(error))
        return
    rows.extend(found)
    status.config(text=f"Найдено моделей — {len(rows)}")
    # Если никто не прошёл отбор, показываем причину отказа для каждой модели.
    if not rows:
        show("Совпадений нет. Измените ограничения.\n\n" +
             "\n".join(excluded))
        return
    # Номер строки в таблице совпадает с индексом модели в rows.
    # По этому номеру функция explain находит нужное пояснение.
    for i, (score, price, name, os, gb, log) in enumerate(rows):
        table.insert("", "end", iid=str(i), values=(name, DNS[name][0], gb, money(price)[:-2], score))
    # Сразу раскрываем рекомендацию для первой модели.
    table.selection_set("0")
    explain()


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Выбор смартфона • Экспертная система")
    root.minsize(820, 560)
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(".", font=("Segoe UI", 10), background="#f2f5f8")
    style.configure("Treeview", rowheight=24, background="white")
    style.configure("TButton", foreground="white", background="#155b69")
    style.map("TButton", background=[("active", "#124651")])
    style.map("Treeview", background=[("selected", "#155b69")])
    # Здесь храним результаты последнего подбора и баллы по каждому признаку.
    rows = []
    details = {}
    technical = tk.BooleanVar()
    left = ttk.Frame(root, padding=18)
    left.pack(side="left", fill="y")
    right = ttk.Frame(root, padding=(0, 18, 18, 18))
    right.pack(expand=True, fill="both")
    title = ("Segoe UI", 14, "bold")
    ttk.Label(left, text="Параметры", font=title).pack(anchor="w")
    ttk.Label(left, text="Бюджет, руб.").pack(anchor="w", pady=(8, 2))
    budget = ttk.Entry(left, width=28)
    budget.insert(0, "40000")
    budget.pack(fill="x")
    ttk.Label(left, text="Операционная система").pack(anchor="w", pady=(8, 2))
    system = ttk.Combobox(left, values=["Любая", "Android", "iOS"],
                          state="readonly")
    system.current(0)
    system.pack(fill="x")
    ttk.Label(left, text="Память от, ГБ").pack(anchor="w", pady=(8, 2))
    memory = ttk.Combobox(left, values=[128, 256, 512], state="readonly")
    memory.current(0)
    memory.pack(fill="x")
    ttk.Label(left, text="Задачи", font=title).pack(anchor="w", pady=(12, 4))
    # У каждой задачи своя переменная, которая запоминает состояние флажка.
    checks = {}
    for key in GOALS:
        checks[key] = tk.BooleanVar()
        ttk.Checkbutton(left, text=key, variable=checks[key]).pack(
            anchor="w", pady=2)
    ttk.Button(left, text="Подобрать", command=calculate).pack(
        fill="x", pady=14, ipady=5)
    ttk.Label(left, text="Цены DNS • " + DATE + "\nИркутск").pack(anchor="w")
    status = ttk.Label(right, text="Рекомендации", font=title)
    status.pack(anchor="w", pady=(0, 10))
    columns = ["Смартфон", "Год", "ГБ", "Руб.", "Баллы"]
    grid = ttk.Frame(right)
    grid.pack(fill="x")
    table = ttk.Treeview(grid, columns=columns, show="headings",
                         height=7, selectmode="browse")
    for col, width in zip(columns, [215, 65, 55, 85, 65]):
        table.heading(col, text=col)
        table.column(col, width=width, anchor="center")
    bar = ttk.Scrollbar(grid, command=table.yview)
    table.config(yscrollcommand=bar.set)
    bar.pack(in_=grid, side="right", fill="y")
    table.pack(in_=grid, fill="x", expand=True)
    # При выборе другой модели пересчитывать баллы не нужно.
    table.bind("<<TreeviewSelect>>", explain)
    heading = ttk.Frame(right)
    heading.pack(fill="x", pady=(12, 6))
    ttk.Label(heading, text="Почему эта модель?", font=title).pack(side="left")
    ttk.Checkbutton(heading, text="Показать правила", variable=technical,
                    command=explain).pack(side="right")
    scroll = ttk.Scrollbar(right)
    scroll.pack(side="right", fill="y")
    info = tk.Text(right, wrap="word", font=("Segoe UI", 11), width=54,
                   height=12, padx=10, pady=8, relief="flat",
                   yscrollcommand=scroll.set)
    info.pack(expand=True, fill="both")
    info.tag_configure("heading", foreground="#155b69",
                       font=("Segoe UI", 11, "bold"), spacing3=3)
    info.tag_configure("limit", foreground="#8b460e", spacing3=2)
    info.tag_configure("body", spacing3=2)
    scroll.config(command=info.yview)
    show("Отметьте задачи и нажмите «Подобрать».\n"
         "Выберите строку, чтобы узнать, чем вам подходит смартфон.")
    # Теперь окно ждёт действий пользователя и вызывает нужные функции.
    root.mainloop()
