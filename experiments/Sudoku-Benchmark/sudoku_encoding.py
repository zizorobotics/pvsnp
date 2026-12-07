"""Sudoku as polynomial equations over GF(3), for the degree-4 solver.

Each EMPTY cell k gets two GF(3) variables a_k = x[2k], b_k = x[2k+1], and its digit is
3*a_k + b_k + 1 (so every pair (a, b) is one of the digits 1..9). Givens are substituted.
  [x = y] is 1 - (x - y)^2 over GF(3)
  two empty cells in one row, column or box differ:  (1-(a1-a2)^2) * (1-(b1-b2)^2) = 0   (degree 4)
  an empty cell differs from a given digit d:        (1-(a-p)^2)  * (1-(b-q)^2)  = 0,  d-1 = 3p+q
Nothing else is added.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from quartic_bridge_SAT_full import multiply

UNITS = ([[r * 9 + c for c in range(9)] for r in range(9)] + [[r * 9 + c for r in range(9)] for c in range(9)] +
         [[(br * 3 + i) * 9 + bc * 3 + j for i in range(3) for j in range(3)] for br in range(3) for bc in range(3)])
PEERS = [sorted({q for u in UNITS if p in u for q in u if q != p}) for p in range(81)]

def parse(s):
    s = s.strip().replace('.', '0')
    assert len(s) == 81, f"a puzzle has 81 cells, got {len(s)}"
    return [int(ch) for ch in s]

def _lin(x, y=None, c=0):              # x - y - c
    p = {(x,): 1}
    if y is not None: p[(y,)] = 2
    if c % 3: p[()] = (-c) % 3
    return p

def _same(p):                           # 1 - p^2
    out = {(): 1}
    for m, c in multiply(p, p).items(): out[m] = (out.get(m, 0) - c) % 3
    return {m: c for m, c in out.items() if c}

def encode(grid):
    """Returns (number of variables, equations, list of empty cells)."""
    empty = [i for i in range(81) if grid[i] == 0]
    var = {cell: k for k, cell in enumerate(empty)}
    eqs, seen = [], set()
    for cell in empty:
        k = var[cell]
        for q in PEERS[cell]:
            if grid[q]:
                p0, q0 = divmod(grid[q] - 1, 3)
                e = multiply(_same(_lin(2 * k, None, p0)), _same(_lin(2 * k + 1, None, q0)))
            elif var[q] > k:
                j = var[q]
                e = multiply(_same(_lin(2 * k, 2 * j)), _same(_lin(2 * k + 1, 2 * j + 1)))
            else:
                continue
            key = tuple(sorted(e.items()))
            if key not in seen: seen.add(key); eqs.append(e)
    return 2 * len(empty), eqs, empty

def decode(grid, empty, x):
    g = list(grid)
    for k, cell in enumerate(empty): g[cell] = 3 * x[2 * k] + x[2 * k + 1] + 1
    return g

def valid(g):
    return all(sorted(g[i] for i in u) == list(range(1, 10)) for u in UNITS)
