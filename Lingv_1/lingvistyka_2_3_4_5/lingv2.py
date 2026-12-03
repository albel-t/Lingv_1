# ========= ЛР №2: Рекурсивный спуск + постфиксная запись =========
# Вариант 2: MAX=0 if(X.GT.MAX) MAX=X TYPE*, MAX

t = None            # тип текущей лексемы
pos = -1            # указатель на текущую лексему
tokens = []         # (код, значение, текст)
BP = False
postfix = []            # список строк постфиксной записи (по операторам)
source_lines = []       # список строк исходного кода (по операторам)
current_operator = []   # постфиксная запись текущего оператора

CODES = {
    'if': 1, 'TYPE': 2, '.GT.': 3, '=': 4,
    '(': 5, ')': 6, '*': 7, ',': 8,
    'ид': 9, 'конст': 10, '+': 11, '-': 12, 'div': 13
}

# ---------- Лексический анализатор ----------
def lexer(src):
    lexemes = []
    sym_table = {'MAX': "<ident{0}>", 'X': "<ident{1}>"}
    i = 0
    while i < len(src):
        if src[i].isspace():
            i += 1
            continue
        if src[i:i+4] == '.GT.':
            lexemes.append((3, '.GT.', '.GT.')); i += 4; continue
        if src[i].isalpha():
            start = i
            while i < len(src) and src[i].isalnum():
                i += 1
            w = src[start:i]
            if w in CODES:
                lexemes.append((CODES[w], w, w))
            else:
                if w not in sym_table:
                    sym_table[w] = len(sym_table) + 1
                lexemes.append((9, sym_table[w], w))
            continue
        if src[i].isdigit():
            start = i
            while i < len(src) and src[i].isdigit():
                i += 1
            #lexemes.append((10, int(src[start:i]), src[start:i]))
            lexemes.append((10, "<const{0}>", src[start:i]))
            #lexemes.append((10, int(src[start:i]), "<const{0}>"))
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
    if t == 9:
        add(tokens[pos][1])          # ид левой части
        next_token()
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
            if logical_expr() and t == 6:   # )
                next_token()
                if operator():       # тело if (строку НЕ завершаем!)
                    add('if')
                    BP = True
    return BP

def logical_expr():
    global BP
    BP = False
    if arithmetic_expr() and t == 3:  # .GT.
        next_token()
        if arithmetic_expr():
            add('.GT.')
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
    if value():
        BP = True
        while t in (7, 13) and BP:    # * div
            op = tokens[pos][1]
            next_token()
            if value(): add(op)
            else: BP = False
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
    """<вывод> -> TYPE * , <список переменных>
       постфикс: TYPE * <ид1> , {<ид_k> ,}  — запятая как бинарная операция"""
    global BP
    BP = False
    if t == 2:                        # TYPE
        next_token()
        if t == 7:                    # *  — 1-й параметр (куда выводить)
            add('*')
            next_token()
            if t == 8:                # ,
                next_token()
                if t == 9:
                    add(tokens[pos][1])   # 2-й параметр (что выводить)
                    add(',')              # разделитель — после операндов
                    next_token()
                    BP = True
                    while t == 8 and BP:  # {, ид}
                        next_token()
                        if t == 9:
                            add(tokens[pos][1]); add(',')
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