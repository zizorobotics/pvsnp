# 100-Variable 3-SAT Challenge

A random 3-CNF with 100 variables and 400 clauses was posted as a public challenge:
solve it, then report the time taken and the memory used.

**Result: SATISFIABLE.** The assignment satisfies all 400 clauses.

## Same solver, made faster

This was solved with **the same polynomial solver as the rest of this repository**:
the degree-4 GF(3) closure with greedy probing in `../quartic_bridge_SAT_full.py`.
Nothing in the method was changed: same equations, same closure, same probing
order, same polynomial bound, and no backtracking.

What changed is only how fast that solver runs. We built an optimised version of
the same solver, about **100 times faster**, and used it for this run. It performs
the same steps, so its results are identical to the original's:

- **Checked against the original solver:**
  - 110 instances (graph colouring, exact cover, integer programs and bridge
    products): every verdict, witness, probe count, multiplication count and the
    full final basis is identical.
  - One test script from each of the 10 problem families in `experiments/`: every
    result matches the stored results.
- **Measured speed-up (the gap grows with input size):**

  | Instance | Original Python | Optimised |
  |---|---|---|
  | 3-colouring, 24 vertices | 5.1 s | 0.05 s |
  | Subset sum, 25 variables (random) | 148 s | 0.80 s |
  | Subset sum, 25 variables (modular) | 358 s | 2.18 s |

The optimised build is not released yet.

## Statistics

| | |
|---|---|
| Verdict | SATISFIABLE |
| Solve time | 1,622.6 s (about 27 minutes); 1,626.3 s end to end |
| Peak memory | about 56.2 GB (process memory, sampled every 30 s) |
| Machine | AMD Ryzen 9 9950X3D, 16 threads, Windows 11 |
| Closure calls | 148 (1 initial + 147 probes; the bound for 100 variables is 201) |
| Polynomial multiplications | 17,675,000 |
| Backtracks | 0 |

## Files

| File | What it is |
|---|---|
| `challenge_100v_400c.cnf` | The challenge formula, exactly as posted |
| `solution.txt` | The answer in standard SAT-solver output (`s SATISFIABLE`, `v` lines) |
| `result.json` | The solver's full output: verdict, witness, probes, multiplications, time |
| `run_log.txt` | The run's log, with memory use every 30 s |
| `check_solution.py` | Checks `solution.txt` against the `.cnf` using no solver code: `python check_solution.py` |
| `run_challenge.py` | Runs the public reference solver on any `.cnf`, with the same encoding |

## Encoding

Each clause is passed to the solver's own `solve_ilp` as the 0/1 constraint
`-(positive literals) + (negated literals) <= (number negated) - 1`. `solve_ilp`
turns that into one cubic equation (the product of the literals' falsity
indicators = 0) and adds `x^2 = x` for every variable. Nothing else is added.

At 100 variables the pure-Python reference needs far more memory than a 94 GB
machine has. `run_challenge.py` runs it quickly on small CNFs.
