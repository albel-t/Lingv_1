# ========= ЛР №2: Рекурсивный спуск + постфиксная запись (ООП-доступ к полям) =========
# Вариант 2 (модифицированный): MAX=0 if(X.GT.MAX) MAX=X TYPE*, MAX

t = None            # тип текущей лексемы
pos = -1            # указатель на текущую лексему
tokens = []         # (код, значение, текст)
BP = False
postfix = []            # список строк постфиксной записи (по операторам)
source_lines = []       # список строк исходного кода (по операторам)
current_operator = []   # постфиксная запись текущего оператора

# Убрали '.GT.', добавили '.' с кодом 3
CODES = {
    'if': 1, 'TYPE': 2, '.': 3, '=': 4,
    '(': 5, ')': 6, '*': 7, ',': 8,
    'ид': 9, 'конст': 10, '+': 11, '-': 12, 'div': 13
}

# ---------- Лексический анализатор ----------
def lexer(src):
    lexemes = []
    # Добавили GT в таблицу символов как обычный идентификатор (поле класса)
    sym_table = {'MAX': "<ident{0}>", 'X': "<ident{1}>", 'GT': "<ident{2}>"}
    i = 0
    while i < len(src):
        if src[i].isspace():
            i += 1
            continue
        # Проверку на '.GT.' полностью удалили — теперь точка обрабатывается как обычный символ из CODES
        if src[i].isalpha():
            start = i
            while i < len(src) and src[i].isalnum():
                i += 1
            w = src[start:i]
            if w in CODES:
                lexemes.append((CODES[w], w, w))
            else:
                if w not in sym_table:
                    sym_table[w] = f"<ident{{{len(sym_table)}}}>"
                lexemes.append((9, sym_table[w], w))
            continue
        if src[i].isdigit():
            start = i
            while i < len(src) and src[i].isdigit():
                i += 1
            lexemes.append((10, "<const{0}>", src[start:i]))
            continue
        if src[i] in CODES:
            lexemes.append((CODES[src[i]], src[i], src[i]))
        i += 1
    return lexemes

def next_token():
    global t, pos
    pos += 1
    t = tokens[pos][0] if pos < len(tokens) else None

def add(item):
    current_operator.append(str(item))

def finish_operator(start_pos):
    """Вызывается ТОЛЬКО из program() — на верхнем уровне."""
    if current_operator:
        postfix.append(" ".join(current_operator))
        current_operator.clear()
    source_lines.append(" ".join(tk[2] for tk in tokens[start_pos:pos]))

# ---------- Процедуры рекурсивного спуска ----------
def program():
    global BP
    start = pos
    if not operator():
        print("✗ Синтаксическая ошибка в начале программы.")
        return False
    finish_operator(start)
    while t is not None:
        start = pos
        if not operator():
            print(f"✗ Синтаксическая ошибка в позиции {pos}.")
            return False
        finish_operator(start)
    print("✓ Разбор успешно завершён.")
    return True

def operator():
    global BP
    BP = False
    if t == 9:   assignment()
    elif t == 1: conditional()
    elif t == 2: output()
    return BP

def assignment():
    global BP
    BP = False
    # Теперь слева от '=' может быть не просто переменная, а цепочка полей (например, X.GT.MAX = 5)
    if member_access():
        if t == 4:                   # =
            next_token()
            if arithmetic_expr():
                add('=')
                BP = True
    return BP

def conditional():
    global BP
    BP = False
    if t == 1:                       # if
        next_token()
        if t == 5:                   # (
            next_token()
            # В условии if теперь ожидается выражение (результат X.GT.MAX), а не бинарный оператор сравнения
            if arithmetic_expr() and t == 6:   # )
                next_token()
                if operator():       # тело if
                    add('if')
                    BP = True
    return BP

def arithmetic_expr():
    global BP
    BP = False
    if term():
        BP = True
        while t in (11, 12) and BP:   # + -
            op = tokens[pos][1]
            next_token()
            if term(): add(op)
            else: BP = False
    return BP

def term():
    global BP
    BP = False
    if member_access():               # Приоритет точки выше, чем у * и div
        BP = True
        while t in (7, 13) and BP:    # * div
            op = tokens[pos][1]
            next_token()
            if member_access(): add(op)
            else: BP = False
    return BP

def member_access():
    """Новый уровень грамматики: <доступ_к_полю> -> <значение> { . <ид> }
       Реализует левоассоциативную цепочку вызовов: X.GT.MAX -> X GT . MAX ."""
    global BP
    BP = False
    if value():
        BP = True
        while t == 3 and BP:          # . (точка)
            next_token()
            if t == 9:                # после точки обязательно должен идти идентификатор (имя поля)
                add(tokens[pos][1])
                add('.')              # добавляем операцию разыменования поля сразу (левая ассоциативность)
                next_token()
            else:
                BP = False
    return BP

def value():
    global BP
    BP = False
    if t in (9, 10):
        add(tokens[pos][1])
        next_token()
        BP = True
    elif t == 5:                      # (
        next_token()
        if arithmetic_expr() and t == 6:
            next_token()
            BP = True
    return BP

def output():
    """<вывод> -> TYPE * , <список переменных>"""
    global BP
    BP = False
    if t == 2:                        # TYPE
        next_token()
        if t == 7:                    # *
            add('*')
            next_token()
            if t == 8:                # ,
                next_token()
                if member_access():   # теперь можно выводить и поля объектов, например TYPE*, X.GT.MAX
                    add(',')
                    next_token()
                    BP = True
                    while t == 8 and BP:
                        next_token()
                        if member_access():
                            add(',')
                            next_token()
                        else:
                            BP = False
        add('TYPE')

    return BP

# ---------- Запуск ----------
if __name__ == "__main__":
    src = "MAX=0 if(X.GT.MAX) MAX=X TYPE*, MAX"
    print(f"Исходная программа: {src}\n")

    tokens = lexer(src)
    print("Поток лексем (код:значение):")
    for c, v, txt in tokens:
        print(f"[{c}:{v}]", end=" ")
    print("\n")

    pos = -1
    next_token()
    ok = program()

    print("\nИсходный код по операторам:")
    for line in source_lines:
        print(" ", line)

    print("\nПостфиксная запись:")
    for line in postfix:
        print(" ", line)
