"""Samples from the two random-graph families of
  J. Conneryd, S. F. de Rezende, J. Nordstrom, S. Pang, K. Risse,
  "Graph Colouring Is Hard on Average for Polynomial Calculus and Nullstellensatz",
  FOCS 2023, arXiv:2503.17022:
random d-regular graphs (d >= 6) and sparse Erdos-Renyi graphs G(n, d/n).

For each size, draws graphs until it has the requested number that are NOT
3-colourable (checked independently with CaDiCaL), then runs the degree-4 solver's
solve_graph on each and records the verdict and time.

Requires python-sat (pip install python-sat) for the ground truth.
Solver: the public reference solver (../quartic_bridge_SAT_full.py) by default; set
PVSNP_ENGINE to the path of a faster build of the same solver to use that instead.

Usage: python run_random_graphs.py MODEL SIZES SAMPLES [THREADS]
  MODEL   regular | erdos
  SIZES   comma-separated, e.g. 90,100,110,120
  SAMPLES non-3-colourable samples per size, e.g. 3
"""
import json, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
if os.environ.get("PVSNP_ENGINE"):              # optional: path to a faster build of the same solver
    import importlib.util
    _spec = importlib.util.spec_from_file_location("engine", os.environ["PVSNP_ENGINE"])
    engine = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(engine)
    SOLVER = "faster build of the same solver"
else:
    import quartic_bridge_SAT_full as engine
    SOLVER = "public reference solver"
from pysat.solvers import Solver

def random_regular(n, d, seed):
    """Uniform-ish random simple d-regular graph: pairing model, retried until simple."""
    rng = random.Random(seed)
    assert n * d % 2 == 0 and d < n
    for _ in range(100000):
        points = [v for v in range(n) for _ in range(d)]; rng.shuffle(points)
        E = set(); ok = True
        for i in range(0, len(points), 2):
            u, v = points[i], points[i + 1]
            if u == v or (min(u, v), max(u, v)) in E: ok = False; break
            E.add((min(u, v), max(u, v)))
        if ok: return sorted(E)
    raise RuntimeError("no simple pairing found")

def erdos_renyi(n, d, seed):
    rng = random.Random(seed); p = d / n
    return [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < p]

def three_colourable(n, E):
    var = lambda v, k: 3 * v + k + 1
    cl = [[var(v, k) for k in range(3)] for v in range(n)] + [[-var(u, k), -var(v, k)] for u, v in E for k in range(3)]
    with Solver(name="cadical195", bootstrap_with=cl) as s:
        return s.solve()

def main():
    model, sizes, samples = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], int(sys.argv[3])
    threads = int(sys.argv[4]) if len(sys.argv) > 4 else 16
    if hasattr(engine, "_lib"): engine._lib.cl_set_threads(threads)
    gen = random_regular if model == "regular" else erdos_renyi
    out = os.path.join(HERE, f"results_{model}_{sys.argv[2].replace(',', '-')}.json")
    rows = json.load(open(out)) if os.path.exists(out) else []
    print(f"solver: {SOLVER}; model {model}, d = 6", flush=True)
    for n in sizes:
        got = sum(1 for r in rows if r["n"] == n); seed = max([r["seed"] for r in rows if r["n"] == n], default=-1) + 1
        while got < samples:
            E = gen(n, 6, seed)
            if not three_colourable(n, E):
                t = time.perf_counter(); r = engine.solve_graph(n, E); dt = time.perf_counter() - t
                rows.append(dict(model=model, d=6, n=n, m=len(E), seed=seed, three_colourable=False,
                                 verdict=r["verdict"], reason=r["reason"], seconds=round(dt, 2), solver=SOLVER))
                json.dump(rows, open(out, "w"), indent=1)
                print(f"n={n} seed={seed} m={len(E)}: {r['verdict']} ({dt:.1f}s)", flush=True)
                got += 1
            seed += 1

if __name__ == "__main__":
    main()
