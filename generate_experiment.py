# -*- coding: utf-8 -*-
"""
Генератор набора задач для итогового эксперимента (50 задач, 5 типов по 10).

Типы: умножение матриц, определитель, обратная матрица, ранг, системы линейных уравнений.
Внутри каждого типа три «ступени» размера/величины чисел (уровни сложности 3, 4, 5).
Случайность воспроизводима: random.seed(777).
Эталонные ответы считаются в SymPy (точная арифметика) и перепроверяются в NumPy.
Запуск:  pip install sympy numpy   ->   python generate_experiment.py   (создаёт tasks50.json)
"""
import random, json
import sympy as sp
from sympy import Matrix
import numpy as np

random.seed(777)

def rnd(m, n, lo, hi): return Matrix(m, n, lambda i, j: random.randint(lo, hi))
def mtxt(M):
    w = max(len(str(int(x))) for x in M) + 1
    return "\n".join("[ " + "  ".join(f"{int(M[i,j]):>{w}d}" for j in range(M.cols)) + " ]" for i in range(M.rows))
def fr(x): return str(sp.nsimplify(x))
def mans(M): return "[" + ", ".join("[" + ", ".join(fr(M[i,j]) for j in range(M.cols)) + "]" for i in range(M.rows)) + "]"

T = []
def add(cat, lvl, size, text, ans): T.append(dict(cat=cat, lvl=lvl, size=size, task=text, ans=ans))

# ---------- 1. Умножение матриц (10) ----------
C = "Умножение матриц"
for _ in range(4):
    A, B = rnd(3, 3, 10, 30), rnd(3, 3, 10, 30)
    add(C, 3, "AB, 3×3, элементы 10…30", f"Даны матрицы\nA =\n{mtxt(A)}\nB =\n{mtxt(B)}\nНайдите произведение AB.", mans(A*B))
for _ in range(3):
    A, B = rnd(4, 4, -9, 9), rnd(4, 4, -9, 9)
    add(C, 4, "AB, 4×4, элементы −9…9", f"Даны матрицы\nA =\n{mtxt(A)}\nB =\n{mtxt(B)}\nНайдите произведение AB.", mans(A*B))
for p in (3, 3, 4):
    A = rnd(3, 3, -3, 3)
    add(C, 5, f"A^{p}, 3×3", f"Дана матрица\nA =\n{mtxt(A)}\nНайдите A{'³' if p==3 else '⁴'} ({'куб' if p==3 else 'четвёртую степень'} матрицы).", mans(A**p))

# ---------- 2. Определитель (10) ----------
C = "Определитель"
for _ in range(4):
    A = rnd(4, 4, -9, 9); add(C, 3, "4×4, элементы −9…9", f"Найдите определитель матрицы\nA =\n{mtxt(A)}", str(A.det()))
for _ in range(3):
    A = rnd(4, 4, 10, 40); add(C, 4, "4×4, элементы 10…40", f"Найдите определитель матрицы\nA =\n{mtxt(A)}", str(A.det()))
for _ in range(3):
    A = rnd(5, 5, -5, 5); add(C, 5, "5×5, элементы −5…5", f"Найдите определитель матрицы\nA =\n{mtxt(A)}", str(A.det()))

# ---------- 3. Обратная матрица (10) ----------
C = "Обратная матрица"
def inv_task(n, lo, hi, maxdet):
    while True:
        A = rnd(n, n, lo, hi); d = A.det()
        if d != 0 and abs(d) <= maxdet: return A
FR = "\n(элементы запишите в виде несократимых дробей p/q)."
for _ in range(3):
    A = inv_task(3, -9, 9, 150); add(C, 3, "3×3, элементы −9…9", f"Найдите обратную матрицу A⁻¹ для\nA =\n{mtxt(A)}{FR}", mans(A.inv()))
for _ in range(4):
    A = inv_task(4, -3, 4, 60); add(C, 4, "4×4, элементы −3…4", f"Найдите обратную матрицу A⁻¹ для\nA =\n{mtxt(A)}{FR}", mans(A.inv()))
for _ in range(3):
    A = inv_task(4, -6, 8, 250); add(C, 5, "4×4, элементы −6…8", f"Найдите обратную матрицу A⁻¹ для\nA =\n{mtxt(A)}{FR}", mans(A.inv()))

# ---------- 4. Ранг (10) ----------
C = "Ранг матрицы"
def rank_mat(m, n, r):
    while True:
        L, R = rnd(m, r, -3, 3), rnd(r, n, -3, 3); M = L*R
        if M.rank() == r and max(abs(x) for x in M) <= 40: return M
for (m, n, r, l) in [(4,5,3,3)]*3 + [(5,5,3,4)]*3 + [(5,6,4,5)]*2 + [(5,6,3,5)]*2:
    M = rank_mat(m, n, r); add(C, l, f"{m}×{n}, ранг {r}", f"Найдите ранг матрицы\nA =\n{mtxt(M)}", str(M.rank()))

# ---------- 5. Системы линейных уравнений (10) ----------
C = "Системы линейных уравнений"
names = ["x", "y", "z", "t", "u"]
def sys_text(A, b, nm):
    L = []
    for i in range(A.rows):
        terms = []
        for j in range(A.cols):
            c = int(A[i, j])
            if c == 0: continue
            a = abs(c); t = nm[j] if a == 1 else f"{a}{nm[j]}"
            if not terms: terms.append(("−" if c < 0 else "") + t)
            else: terms.append(f" {'−' if c < 0 else '+'} {t}")
        L.append("".join(terms) + f" = {int(b[i])}")
    return "\n".join(L)
SUFF = "\n(ответ запишите в виде x = …, y = …; дроби – в виде p/q)."
def uniq(n, lo, hi, xlo, xhi):
    while True:
        A = rnd(n, n, lo, hi)
        if A.det() != 0:
            x = Matrix(n, 1, lambda i, j: random.randint(xlo, xhi)); return A, A*x, x
def rat(n, lo, hi, dlo, dhi):
    while True:
        A = rnd(n, n, lo, hi); d = A.det()
        if dlo <= abs(d) <= dhi:
            b = rnd(n, 1, -10, 10); x = A.inv()*b
            if any(sp.fraction(v)[1] != 1 for v in x): return A, b, x
spec = [("int", 4, -9, 9, 3, 3), ("int", 5, -3, 5, 4, 3), ("rat", 4, -4, 6, 4, 2), ("rat", 5, -3, 4, 5, 2)]
for kind, n, lo, hi, lvl, cnt in spec:
    for _ in range(cnt):
        if kind == "int": A, b, x = uniq(n, lo, hi, -4, 6); size = f"{n}×{n}, целое решение"
        else: A, b, x = rat(n, lo, hi, 2, 40 if n == 4 else 120); size = f"{n}×{n}, дробное решение"
        nm = names[:n]
        add(C, lvl, size, "Решите систему линейных уравнений:\n" + sys_text(A, b, nm) + SUFF, ", ".join(f"{nm[i]} = {fr(x[i])}" for i in range(n)))

# ---------- независимая проверка в NumPy ----------
def parse(text):
    return np.array([[float(v) for v in r.strip("[] ").split()] for r in text.split("\n") if r.strip().startswith("[")])
bad = 0
for t in T:
    if t["cat"] == "Определитель":
        d = np.linalg.det(parse(t["task"]));  bad += abs(d - float(t["ans"])) > 1e-6 * max(1, abs(float(t["ans"])))
    if t["cat"] == "Ранг матрицы":
        bad += np.linalg.matrix_rank(parse(t["task"])) != int(t["ans"])
    if t["cat"] == "Обратная матрица":
        I = np.linalg.inv(parse(t["task"])); Ans = np.array(sp.Matrix(sp.sympify(t["ans"])).tolist(), dtype=float); bad += not np.allclose(I, Ans)
print("задач:", len(T), "| расхождений с NumPy:", bad)

P_A = ("Решите задачу по линейной алгебре. НЕ показывайте ход решения и никаких пояснений: выведите только "
       "итоговый ответ одной строкой в виде «Ответ: …». Матрицу записывайте построчно, например [[1, 2], [3, 4]]; "
       "дроби – в виде p/q.\n\n")
P_B = ("Решите задачу по линейной алгебре. Покажите ход решения, а в последней строке напишите итоговый ответ "
       "в виде «Ответ: …». Матрицу записывайте построчно, например [[1, 2], [3, 4]]; дроби – в виде p/q.\n\n")
out = [dict(id=i+1, p_ans=P_A + t["task"], p_sol=P_B + t["task"], **t) for i, t in enumerate(T)]
json.dump(out, open("tasks50.json", "w"), ensure_ascii=False, indent=1)
