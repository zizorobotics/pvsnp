"""Run the solver on a DIMACS CNF, exactly as it was run for this challenge.

Encoding (the solver's own solve_ilp, nothing added): each clause becomes the 0/1
constraint  -sum(positive vars) + sum(negated vars) <= (#negated - 1). solve_ilp
turns that into the single cubic equation "product of the literals' falsity
indicators = 0", and adds x^2 = x for every variable.

This script uses the public reference solver, quartic_bridge_SAT_full.py. The
timing in README.md comes from a faster build of the same solver (not released
yet) that gives identical results. At 100 variables the pure-Python reference
needs far more time and memory than a normal machine has; on small CNFs it runs
quickly.

Usage: python run_challenge.py [FILE.cnf]
"""
import json, os, sys, time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from quartic_bridge_SAT_full import solve_ilp


def read_cnf(path):
    n, clauses = None, []
    for line in open(path):
        t = line.split()
        if not t or t[0] in ("c", "%"):
            continue
        if t[0] == "p":
            n = int(t[2])
            continue
        lits = [int(x) for x in t if x != "0"]
        if lits:
            clauses.append(lits)
    return n, clauses


def to_constraints(clauses):
    cons = []
    for c in clauses:
        assert len({abs(l) for l in c}) == len(c) <= 4, c
        ids = tuple(abs(l) - 1 for l in c)
        weights = tuple(-1 if l > 0 else 1 for l in c)
        rhs = sum(1 for l in c if l < 0) - 1
        cons.append((ids, weights, rhs))
    return cons


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "challenge_100v_400c.cnf"
    n, clauses = read_cnf(path)
    t = time.perf_counter()
    res = solve_ilp(n, to_constraints(clauses))
    res["seconds_total"] = time.perf_counter() - t
    if res["witness"] is not None:
        a = res["witness"]
        res["cnf_check"] = all(any((a[abs(l) - 1] == 1) == (l > 0) for l in c) for c in clauses)
    print(json.dumps(res, indent=1))
