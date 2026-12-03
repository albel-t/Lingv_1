# ========= ЛР №4 + ЛР №5: Таблица символов + 4 типа диалога =========
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox, scrolledtext

# ==================== 1. ЛОГИКА ТАБЛИЦЫ СИМВОЛОВ ====================
N = 10
hash_table = []
sym_table = []
UK = 0
log = []

def reset_tables(size=10):
    global N, hash_table, sym_table, UK
    N = size
    hash_table = [0] * N
    sym_table = []
    UK = 0

def h(name):
    return sum(ord(c) for c in name) % N

def add_symbol(name, value='integer'):
    global UK
    idx = h(name)
    p = hash_table[idx]
    while p != 0:
        if sym_table[p-1][0] == name:
            log.append(f"[ОШИБКА] Символ '{name}' уже есть в таблице.")
            return False
        p = sym_table[p-1][2]
    UK += 1
    sym_table.append((name, value, 0))
    if hash_table[idx] == 0:
        hash_table[idx] = UK
    else:
        p = hash_table[idx]
        while sym_table[p-1][2] != 0:
            p = sym_table[p-1][2]
        sym_table[p-1] = (sym_table[p-1][0], sym_table[p-1][1], UK)
    log.append(f"Добавлен: {name} → хеш={idx}, позиция={UK}")
    return True

def find(name):
    p = hash_table[h(name)]
    while p != 0:
        if sym_table[p-1][0] == name:
            return sym_table[p-1]
        p = sym_table[p-1][2]
    return None

# ==================== 2. GUI-ФУНКЦИИ (определяем ДО создания меню) ====================
def update_all():
    """Обновить все три вкладки"""
    text1.delete(1.0, tk.END)
    for line in log:
        text1.insert(tk.END, line + "\n")
    text1.see(tk.END)

    text2.delete(1.0, tk.END)
    text2.insert(tk.END, "Итоговая таблица символов:\n")
    for i, row in enumerate(sym_table, 1):
        text2.insert(tk.END, f"  {i}: {row}\n")
    text2.see(tk.END)

    text3.delete(1.0, tk.END)
    text3.insert(tk.END, f"Хеш-таблица (размер N={N}):\n")
    text3.insert(tk.END, f"  {hash_table}\n\n")
    text3.insert(tk.END, "Индексы:  " + "  ".join(f"{i:2d}" for i in range(N)) + "\n")
    text3.insert(tk.END, "Значения: " + "  ".join(f"{v:2d}" for v in hash_table) + "\n")
    text3.see(tk.END)

def cmd_set():
    """Диалог типа «ВОПРОС–ОТВЕТ» (п. 5.3)"""
    size = simpledialog.askinteger(
        "Set размер",
        "Какого размера создать хеш-таблицу? (1..100)",
        parent=root, minvalue=1, maxvalue=100
    )
    if size is not None:
        reset_tables(size)
        log.append(f"[SET] Таблица сброшена, новый размер N={size}")
        update_all()

class AddDialog(tk.Toplevel):
    """Диалог типа «ЗАПОЛНЕНИЕ БЛАНКА» (п. 5.4)"""
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Добавить символ (бланк)")
        self.geometry("520x420")
        self.transient(parent)
        self.grab_set()

        ttk.Label(self, text="Текущая таблица символов:").pack(anchor=tk.W, padx=10, pady=(10, 0))
        table_text = scrolledtext.ScrolledText(self, height=10, font=("Consolas", 9), state=tk.DISABLED)
        table_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        table_text.config(state=tk.NORMAL)
        for i, row in enumerate(sym_table, 1):
            table_text.insert(tk.END, f"  {i}: {row}\n")
        table_text.insert(tk.END, f"\nХеш-таблица: {hash_table}\n")
        table_text.config(state=tk.DISABLED)

        ttk.Label(self, text="Новый символ (имя):").pack(anchor=tk.W, padx=10, pady=(10, 0))
        self.name_entry = ttk.Entry(self, font=("Consolas", 10))
        self.name_entry.pack(fill=tk.X, padx=10, pady=5)
        self.name_entry.focus()

        ttk.Button(self, text="Добавить", command=self.do_add).pack(pady=10)
        self.bind('<Return>', lambda e: self.do_add())

    def do_add(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Внимание", "Введите имя символа!", parent=self)
            return
        add_symbol(name, 'integer')
        update_all()
        self.destroy()

def execute_command():
    """Обработчик прямого режима (п. 5.5)"""
    cmd = cmd_entry.get().strip()
    if not cmd or cmd.startswith("Введите"):
        return

    log_msg = f"> {cmd}\n"

    if cmd.startswith("\\set "):
        try:
            size = int(cmd.split()[1])
            reset_tables(size)
            log_msg += f"  [OK] Таблица сброшена, новый размер N={size}\n"
        except (IndexError, ValueError):
            log_msg += "  [ОШИБКА] Неверный формат. Используйте: \\set <число>\n"

    elif cmd.startswith("\\add "):
        try:
            name = cmd.split()[1]
            if add_symbol(name, 'integer'):
                log_msg += f"  [OK] Символ '{name}' успешно добавлен.\n"
            else:
                log_msg += f"  [ОШИБКА] Символ '{name}' уже существует.\n"
        except IndexError:
            log_msg += "  [ОШИБКА] Неверный формат. Используйте: \\add <имя>\n"

    else:
        log_msg += "  [ОШИБКА] Неизвестная команда. Доступны: \\set <N>, \\add <имя>\n"

    log.append(log_msg)
    update_all()
    cmd_entry.delete(0, tk.END)

def do_search():
    name = search_entry.get().strip()
    if not name:
        return
    result = find(name)
    text3.insert(tk.END, f"\nПоиск '{name}': {result}\n")
    text3.see(tk.END)

# ==================== 3. СОЗДАНИЕ GUI ====================
root = tk.Tk()
root.title("ЛР №4 и №5: Таблица символов и Диалоги")
root.geometry("750x700")

# --- Меню (п. 5.2) ---
menu_bar = tk.Menu(root)
root.config(menu=menu_bar)

file_menu = tk.Menu(menu_bar, tearoff=0)
menu_bar.add_cascade(label="Файл", menu=file_menu)
file_menu.add_command(label="Set размер таблицы...", command=cmd_set)
file_menu.add_command(label="Add символ...", command=lambda: AddDialog(root))
file_menu.add_separator()
file_menu.add_command(label="Выход", command=root.quit)

# --- Кнопки ---
btn_frame = ttk.Frame(root)
btn_frame.pack(fill=tk.X, padx=5, pady=5)

ttk.Button(btn_frame, text="Set ", command=cmd_set).pack(side=tk.LEFT, padx=5)
ttk.Button(btn_frame, text="Add ", command=lambda: AddDialog(root)).pack(side=tk.LEFT, padx=5)

# --- Прямой режим (п. 5.5) ---
direct_frame = ttk.LabelFrame(root, text="Прямой ввод команд строкой", padding=10)
direct_frame.pack(fill=tk.X, padx=5, pady=(0, 5))

cmd_entry = ttk.Entry(direct_frame, font=("Consolas", 11))
cmd_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
cmd_entry.insert(0, "\\set <size> \\add <string>")
cmd_entry.bind('<FocusIn>', lambda e: cmd_entry.delete(0, tk.END) if cmd_entry.get().startswith("Введите") else None)

ttk.Button(direct_frame, text="Выполнить", command=execute_command).pack(side=tk.LEFT)
cmd_entry.bind('<Return>', lambda e: execute_command())

# --- Вкладки с результатами ---
notebook = ttk.Notebook(root)
notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

tab1 = ttk.Frame(notebook)
notebook.add(tab1, text="Лог операций")
text1 = scrolledtext.ScrolledText(tab1, wrap=tk.WORD, font=("Consolas", 10))
text1.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

tab2 = ttk.Frame(notebook)
notebook.add(tab2, text="Таблица символов")
text2 = scrolledtext.ScrolledText(tab2, wrap=tk.WORD, font=("Consolas", 10))
text2.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

tab3 = ttk.Frame(notebook)
notebook.add(tab3, text="Хеш-таблица и поиск")
text3 = scrolledtext.ScrolledText(tab3, wrap=tk.WORD, font=("Consolas", 10))
text3.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

search_frame = ttk.Frame(tab3)
search_frame.pack(fill=tk.X, padx=5, pady=5)
ttk.Label(search_frame, text="Поиск символа:").pack(side=tk.LEFT)
search_entry = ttk.Entry(search_frame)
search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
ttk.Button(search_frame, text="Найти", command=do_search).pack(side=tk.LEFT)

# ==================== 4. ИНИЦИАЛИЗАЦИЯ И ЗАПУСК ====================
reset_tables(10)
for name in ['MAX', 'X', 'A', 'SUM', 'MAX']:
    add_symbol(name, 'integer')
update_all()

root.mainloop()