import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

DATA_FILE = "expenses.json"


class ExpenseTracker:
    """Приложение для отслеживания личных расходов"""

    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker - Трекер расходов")
        self.root.geometry("950x680")
        self.root.resizable(True, True)

        # Загрузка данных
        self.expenses = self.load_expenses()
        self.filtered_expenses = []

        self.create_widgets()
        self.refresh_table()

    # ---------- Работа с JSON (пункт 5) ----------
    def load_expenses(self):
        """Загружает расходы из JSON-файла"""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []

    def save_expenses(self):
        """Сохраняет расходы в JSON-файл"""
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.expenses, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"Ошибка сохранения: {e}")

    # ---------- Создание интерфейса (пункт 1) ----------
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill="both", expand=True)

        # Заголовок
        title = ttk.Label(main_frame, text="💰 Трекер расходов", font=("Arial", 16, "bold"))
        title.pack(pady=10)

        # --- Форма добавления расхода ---
        input_frame = ttk.LabelFrame(main_frame, text="➕ Добавить расход", padding="10")
        input_frame.pack(fill="x", pady=5)

        # Поле "Сумма"
        ttk.Label(input_frame, text="Сумма (₽):").grid(row=0, column=0, padx=5, pady=5)
        self.amount_entry = ttk.Entry(input_frame, width=15)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)

        # Поле "Категория" (выпадающий список)
        ttk.Label(input_frame, text="Категория:").grid(row=0, column=2, padx=5, pady=5)
        self.category_var = tk.StringVar()
        categories = ['Еда', 'Транспорт', 'Развлечения', 'Коммунальные услуги', 'Здоровье', 'Одежда', 'Другое']
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var, values=categories, width=18)
        self.category_combo.grid(row=0, column=3, padx=5, pady=5)
        self.category_combo.current(0)

        # Поле "Дата"
        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=4, padx=5, pady=5)
        self.date_entry = ttk.Entry(input_frame, width=12)
        self.date_entry.grid(row=0, column=5, padx=5, pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        # Кнопка "Добавить расход" (пункт 2)
        self.add_btn = ttk.Button(input_frame, text="➕ Добавить расход", command=self.add_expense)
        self.add_btn.grid(row=0, column=6, padx=10, pady=5)

        # --- Блок фильтрации (пункт 4) ---
        filter_frame = ttk.LabelFrame(main_frame, text="🔍 Фильтрация", padding="10")
        filter_frame.pack(fill="x", pady=5)

        # Фильтр по категории
        ttk.Label(filter_frame, text="Категория:").grid(row=0, column=0, padx=5, pady=5)
        self.filter_category_var = tk.StringVar(value="Все")
        self.filter_combo = ttk.Combobox(filter_frame, textvariable=self.filter_category_var,
                                         values=['Все'] + categories, width=18)
        self.filter_combo.grid(row=0, column=1, padx=5, pady=5)

        # Фильтр по дате (период)
        ttk.Label(filter_frame, text="Дата от (ГГГГ-ММ-ДД):").grid(row=0, column=2, padx=5, pady=5)
        self.date_from_entry = ttk.Entry(filter_frame, width=12)
        self.date_from_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(filter_frame, text="до:").grid(row=0, column=4, padx=5, pady=5)
        self.date_to_entry = ttk.Entry(filter_frame, width=12)
        self.date_to_entry.grid(row=0, column=5, padx=5, pady=5)

        # Кнопки фильтрации
        self.filter_btn = ttk.Button(filter_frame, text="🔍 Применить фильтр", command=self.apply_filter)
        self.filter_btn.grid(row=0, column=6, padx=5, pady=5)

        self.reset_btn = ttk.Button(filter_frame, text="🔄 Сбросить", command=self.reset_filter)
        self.reset_btn.grid(row=0, column=7, padx=5, pady=5)

        # --- Таблица расходов ---
        table_frame = ttk.LabelFrame(main_frame, text="📋 Список расходов", padding="10")
        table_frame.pack(fill="both", expand=True, pady=5)

        columns = ('id', 'date', 'category', 'amount')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=12)

        self.tree.heading('id', text='№')
        self.tree.heading('date', text='Дата')
        self.tree.heading('category', text='Категория')
        self.tree.heading('amount', text='Сумма (₽)')

        self.tree.column('id', width=50, anchor='center')
        self.tree.column('date', width=100, anchor='center')
        self.tree.column('category', width=150, anchor='w')
        self.tree.column('amount', width=100, anchor='e')

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- Блок статистики (пункт 3) ---
        stats_frame = ttk.LabelFrame(main_frame, text="📊 Статистика", padding="10")
        stats_frame.pack(fill="x", pady=5)

        self.total_label = ttk.Label(stats_frame, text="💰 Общая сумма всех расходов: 0.00 ₽", font=("Arial", 11))
        self.total_label.pack(anchor="w")

        self.period_label = ttk.Label(stats_frame, text="", font=("Arial", 10, "bold"), foreground="blue")
        self.period_label.pack(anchor="w", pady=5)

        # Кнопка удаления
        self.delete_btn = ttk.Button(main_frame, text="🗑 Удалить выбранную запись", command=self.delete_expense)
        self.delete_btn.pack(pady=5)

    # ---------- Валидация ввода (пункт 6) ----------
    def validate_amount(self, amount_str):
        """Проверяет, что сумма — положительное число"""
        try:
            amount = float(amount_str)
            if amount <= 0:
                return False, "Сумма должна быть больше 0!"
            if amount > 1_000_000:
                return False, "Сумма не может превышать 1 000 000 ₽!"
            return True, amount
        except ValueError:
            return False, "Введите корректное число!"

    def validate_date(self, date_str):
        """Проверяет формат даты ГГГГ-ММ-ДД"""
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True, date_str
        except ValueError:
            return False, "Неверный формат даты! Используйте ГГГГ-ММ-ДД"

    # ---------- Добавление расхода (пункт 2) ----------
    def add_expense(self):
        amount_str = self.amount_entry.get().strip()
        category = self.category_var.get().strip()
        date_str = self.date_entry.get().strip()

        # Валидация
        is_valid, amount_result = self.validate_amount(amount_str)
        if not is_valid:
            messagebox.showerror("Ошибка", amount_result)
            return

        is_valid, date_result = self.validate_date(date_str)
        if not is_valid:
            messagebox.showerror("Ошибка", date_result)
            return

        if not category:
            messagebox.showerror("Ошибка", "Выберите категорию!")
            return

        # Сохраняем расход
        expense = {"date": date_result, "category": category, "amount": amount_result}
        self.expenses.append(expense)
        self.save_expenses()
        self.clear_input_fields()
        self.reset_filter()
        self.refresh_table()
        messagebox.showinfo("Успех", "Расход добавлен!")

    def clear_input_fields(self):
        self.amount_entry.delete(0, tk.END)
        self.category_combo.current(0)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

    # ---------- Отображение таблицы и подсчёт суммы ----------
    def refresh_table(self, expenses_list=None):
        """Обновляет таблицу и пересчитывает статистику"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        data = expenses_list if expenses_list is not None else self.expenses

        if not data:
            self.total_label.config(text="💰 Общая сумма всех расходов: 0.00 ₽")
            self.period_label.config(text="")
            return

        total = 0
        for i, exp in enumerate(data, 1):
            self.tree.insert('', 'end', values=(i, exp['date'], exp['category'], f"{exp['amount']:.2f}"))
            total += exp['amount']

        self.total_label.config(text=f"💰 Общая сумма всех расходов: {total:.2f} ₽")

        # Обновляем сумму за период, если активен фильтр
        self.update_period_summary()

    def update_period_summary(self):
        """Подсчёт суммы расходов за выбранный период (пункт 3)"""
        date_from = self.date_from_entry.get().strip()
        date_to = self.date_to_entry.get().strip()

        if not date_from and not date_to:
            self.period_label.config(text="")
            return

        filtered = self.expenses.copy()

        if date_from and self.validate_date(date_from)[0]:
            filtered = [e for e in filtered if e['date'] >= date_from]
        if date_to and self.validate_date(date_to)[0]:
            filtered = [e for e in filtered if e['date'] <= date_to]

        period_total = sum(e['amount'] for e in filtered)

        if date_from and date_to:
            period_text = f"📅 Сумма за период {date_from} — {date_to}: {period_total:.2f} ₽"
        elif date_from:
            period_text = f"📅 Сумма с {date_from}: {period_total:.2f} ₽"
        elif date_to:
            period_text = f"📅 Сумма до {date_to}: {period_total:.2f} ₽"
        else:
            period_text = ""

        self.period_label.config(text=period_text)

    # ---------- Фильтрация (пункт 4) ----------
    def apply_filter(self):
        """Применяет фильтр по категории и диапазону дат"""
        category = self.filter_category_var.get()
        date_from = self.date_from_entry.get().strip()
        date_to = self.date_to_entry.get().strip()

        filtered = self.expenses.copy()

        if category != "Все":
            filtered = [e for e in filtered if e['category'] == category]

        if date_from:
            is_valid, _ = self.validate_date(date_from)
            if not is_valid:
                messagebox.showerror("Ошибка", "Неверный формат даты 'от'")
                return
            filtered = [e for e in filtered if e['date'] >= date_from]

        if date_to:
            is_valid, _ = self.validate_date(date_to)
            if not is_valid:
                messagebox.showerror("Ошибка", "Неверный формат даты 'до'")
                return
            filtered = [e for e in filtered if e['date'] <= date_to]

        self.filtered_expenses = filtered
        self.refresh_table(filtered)

    def reset_filter(self):
        """Сбрасывает фильтр"""
        self.filter_category_var.set("Все")
        self.date_from_entry.delete(0, tk.END)
        self.date_to_entry.delete(0, tk.END)
        self.filtered_expenses = []
        self.refresh_table()

    def delete_expense(self):
        """Удаляет выбранную запись"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите запись для удаления!")
            return

        if not messagebox.askyesno("Подтверждение", "Удалить эту запись?"):
            return

        item = selected[0]
        values = self.tree.item(item, 'values')
        if not values:
            return

        if self.filtered_expenses:
            index = int(values[0]) - 1
            expense_to_remove = self.filtered_expenses[index]
            self.expenses = [e for e in self.expenses if not (e['date'] == expense_to_remove['date'] and
                                                               e['category'] == expense_to_remove['category'] and
                                                               e['amount'] == expense_to_remove['amount'])]
            self.filtered_expenses.pop(index)
            self.refresh_table(self.filtered_expenses)
        else:
            index = int(values[0]) - 1
            self.expenses.pop(index)
            self.refresh_table()

        self.save_expenses()


# ---------- Точка входа ----------
if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()