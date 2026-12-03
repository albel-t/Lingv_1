# ========= ЛР №4: Таблица символов методом цепочек =========

N = 10                          # размер хеш-таблицы
hash_table = [0] * N            # хеш-таблица (указатели)
sym_table = []                  # таблица символов: (arg, value, chain)
UK = 0                          # указатель последнего элемента

def h(name):                    # простейшая хеш-функция
    return sum(ord(c) for c in name) % N

def add_symbol(name, value):
    global UK
    idx = h(name)
    # ищем, нет ли уже такого
    p = hash_table[idx]
    while p != 0:
        if sym_table[p-1][0] == name:
            print(f"Символ '{name}' уже есть в таблице.")
            return
        p = sym_table[p-1][2]
    # добавляем новый
    UK += 1
    sym_table.append((name, value, 0))
    # прицепляем к концу цепочки
    if hash_table[idx] == 0:
        hash_table[idx] = UK
    else:
        p = hash_table[idx]
        while sym_table[p-1][2] != 0:
            p = sym_table[p-1][2]
        sym_table[p-1] = (sym_table[p-1][0], sym_table[p-1][1], UK)
    print(f"Добавлен: {name} → хеш={idx}, позиция={UK}")

def find(name):
    p = hash_table[h(name)]
    while p != 0:
        if sym_table[p-1][0] == name:
            return sym_table[p-1]
        p = sym_table[p-1][2]
    return None

# --- Запуск ЛР №4 ---
if __name__ == "__main__":
    for name in ['MAX', 'X', 'A', 'SUM', 'MAX']:
        add_symbol(name, 'integer')
    print("\nИтоговая таблица символов:")
    for i, row in enumerate(sym_table, 1):
        print(f"  {i}: {row}")
    print("\nХеш-таблица:", hash_table)
    print("Поиск 'X':", find('X'))