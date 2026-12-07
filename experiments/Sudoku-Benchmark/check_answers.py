"""Independent check of results.json with a plain backtracking Sudoku solver (no solver
code from this repository, no libraries).

For every puzzle it counts solutions (up to 2) and checks:
  - solvable puzzles really are solvable, and the recorded unique solution is a valid
    grid that keeps every given;
  - unsolvable puzzles really have no solution.
"""
import json, os

UNITS = ([[r * 9 + c for c in range(9)] for r in range(9)] + [[r * 9 + c for r in range(9)] for c in range(9)] +
         [[(br * 3 + i) * 9 + bc * 3 + j for i in range(3) for j in range(3)] for br in range(3) for bc in range(3)])
PEERS = [sorted({q for u in UNITS if p in u for q in u if q != p}) for p in range(81)]

def count(g, cap=2):
    best, opts = None, None
    for i in range(81):
        if g[i] == 0:
            o = [d for d in range(1, 10) if all(g[q] != d for q in PEERS[i])]
            if best is None or len(o) < len(opts): best, opts = i, o
            if not o: return 0
    if best is None: return 1
    total = 0
    for d in opts:
        g[best] = d; total += count(g, cap - total); g[best] = 0
        if total >= cap: break
    return total

def valid(g):
    return all(sorted(g[i] for i in u) == list(range(1, 10)) for u in UNITS)

rows = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")))
bad = 0
for p in rows:
    g = [int(c) for c in p["puzzle"].replace(".", "0")]
    k = count(list(g))
    ok = (k > 0) == (p["truth"] == "SAT") and p["verdict"] == p["truth"]
    if p["unique_solution"]:
        s = [int(c) for c in p["unique_solution"]]
        ok = ok and k == 1 and valid(s) and all(g[i] in (0, s[i]) for i in range(81))
    bad += not ok
    print(f"{p['name']:50s} solutions found: {'none' if k == 0 else ('1' if k == 1 else '2+')} | "
          f"recorded {p['verdict']:5s} | {'OK' if ok else 'MISMATCH'}")
print(f"\n{len(rows)} puzzles checked, mismatches: {bad}")
