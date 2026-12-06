"""Check solution.txt against challenge_100v_400c.cnf. Uses no solver code at all.

Usage: python check_solution.py [FILE.cnf] [SOLUTION.txt]
"""
import sys

cnf = sys.argv[1] if len(sys.argv) > 1 else "challenge_100v_400c.cnf"
sol = sys.argv[2] if len(sys.argv) > 2 else "solution.txt"

n, clauses = None, []
for line in open(cnf):
    t = line.split()
    if not t or t[0] == "c":
        continue
    if t[0] == "p":
        n = int(t[2])
        continue
    clauses.append([int(x) for x in t if x != "0"])

lits = [int(x) for line in open(sol) if line.startswith("v ")
        for x in line.split()[1:] if x != "0"]
assert sorted(abs(x) for x in lits) == list(range(1, n + 1)), "assignment must set every variable once"
true = set(lits)
sat = sum(any(l in true for l in c) for c in clauses)
print(f"{sat} of {len(clauses)} clauses satisfied")
print("VALID" if sat == len(clauses) else "INVALID")
