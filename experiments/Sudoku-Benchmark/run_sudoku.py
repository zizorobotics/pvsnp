"""Run the degree-4 solver on Sudoku puzzles.

Usage:
  python run_sudoku.py PUZZLE            81 characters, digits and '.' for empty cells
  python run_sudoku.py --all             every puzzle in results.json

Uses the public reference solver (../quartic_bridge_SAT_full.py), which gives the same
answers as the recorded runs but takes much longer on the hard puzzles.
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from quartic_bridge_SAT_full import solve
from sudoku_encoding import parse, encode, decode, valid

def show(g):
    return "\n".join(" ".join(str(g[r * 9 + c]) if g[r * 9 + c] else "." for c in range(9)) for r in range(9))

def run(puzzle):
    grid = parse(puzzle)
    n, eqs, empty = encode(grid)
    t = time.perf_counter()
    r = solve(n, eqs, validator=lambda x: valid(decode(grid, empty, x)))
    r["seconds"] = time.perf_counter() - t
    if r["verdict"] == "SAT":
        r["grid"] = decode(grid, empty, r["witness"])
    return n, r

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--all":
        for p in json.load(open(os.path.join(HERE, "results.json"))):
            n, r = run(p["puzzle"])
            print(f"{p['name']:50s} {n} vars -> {r['verdict']} (expected {p['truth']}) {r['seconds']:.1f}s", flush=True)
    else:
        n, r = run(sys.argv[1])
        print(f"{n} variables -> {r['verdict']} ({r['reason']}), {r['seconds']:.1f}s")
        if r["verdict"] == "SAT":
            print(show(r["grid"]))
