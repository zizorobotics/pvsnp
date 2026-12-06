# Graph Colouring Is Hard on Average for Polynomial Calculus and Nullstellensatz

Tests of the degree-4 solver on the graph families from:

> J. Conneryd, S. F. de Rezende, J. Nordström, S. Pang, K. Risse,
> **"Graph Colouring Is Hard on Average for Polynomial Calculus and Nullstellensatz"**,
> FOCS 2023. [arXiv:2503.17022](https://arxiv.org/abs/2503.17022) ·
> [ECCC TR25-032](https://eccc.weizmann.ac.il/report/2025/032/)

The paper proves that polynomial calculus (over any field) needs degree growing linearly
in n, almost surely, to refute that **random d-regular graphs (d ≥ 6)** and **sparse
Erdős–Rényi graphs G(n, d/n)** are 3-colourable. It is a theorem about these random
families and gives no fixed benchmark instances, so the instances here are fresh random
samples from both families.

## Same solver

Every run uses **the same polynomial solver as the rest of this repository**, the degree-4
GF(3) closure with greedy probing (`../quartic_bridge_SAT_full.py`), unchanged in method,
run through a faster build that gives identical results. The faster build is not released
yet; the runner falls back to the public reference solver when it is absent.

## Method

- For each size n, graphs are drawn until there are enough that are **not 3-colourable**,
  checked independently with CaDiCaL (as the paper's statement concerns non-3-colourable
  graphs). Colourable draws are skipped.
- Each kept graph goes through `solve_graph` at **degree 4**: one GF(3) variable per
  vertex and one equation (y_u − y_v)² − 1 = 0 per edge.
- `UNSAT` means the degree-4 closure derived the constant 1: a refutation, with no probes.

## Results

All 158 non-3-colourable graphs were refuted at degree 4. No graph was left `UNDECIDED`
and no verdict was wrong.

| Family | Sizes (vertices) | Non-3-colourable graphs | Refuted at degree 4 | Undecided | Wrong | Slowest |
|---|---|---|---|---|---|---|
| Random 6-regular | 10 – 80 (13 sizes, 5 each) | 65 | **65** | 0 | 0 | 76.7 s (n = 80) |
| Random 6-regular | 90, 100, 110 (3 each) | 9 | **9** | 0 | 0 | 2,760 s (n = 100) |
| Erdős–Rényi, average degree 6 | 12 – 80 (11 sizes, 5 each) | 55 | **55** | 0 | 0 | 1.4 s (n = 80) |

Random 6-regular, larger sizes (seconds per graph):

| n | Times |
|---|---|
| 90 | 362.5, 40.2, 19.6 |
| 100 | 2,760.2, 352.1, 461.4 |
| 110 | 1,869.6, 1,336.8, 1.3 |

Times vary widely between graphs of the same size: a refutation is fast when the
contradiction is local and slow when the closure has to fill most of the degree-4 space.

These refutations are not just local K4s. A K4 (four mutually adjacent vertices) makes
non-colourability trivial, and almost every small sample has one; from about 30 vertices
up most samples have none (0–1 of 5 for the 6-regular graphs, 1 of 5 for Erdős–Rényi at
60–80 vertices).

## How this relates to the paper

The results do not contradict the paper. Its lower bound is asymptotic: the degree it
proves is about d^(−Cd)·n, with C an absolute constant, and it assumes n is very large
relative to d (roughly 6d³ ≤ log n). At these sizes that bound can still be below 4.
What the results show is that on samples up to 110 vertices from both of the paper's
families, degree 4 refuted every non-3-colourable graph. Where degree 4 stops as n keeps
growing is the open question these runs are tracking.

## Files

| File | What it is |
|---|---|
| `run_random_graphs.py` | Generates samples from either family, keeps the non-3-colourable ones (CaDiCaL), and runs `solve_graph` on each: `python run_random_graphs.py regular 90,100,110 3` |
| `results_n10-80.json` / `.log` | Both families, n = 10–80, 5 graphs per size |
| `results_regular_90-100-110-120.json` | Random 6-regular, n = 90–110 (n = 120 still running when this was written) |
| `run_regular_large.log` | The log of the large-size run |

Each JSON record holds the family, n, number of edges, random seed, verdict and time, so
each graph can be regenerated from its seed:

- n = 90–110 (`results_regular_…json`): with `run_random_graphs.py` (6-regular graphs from
  the pairing model, retried until simple).
- n = 10–80 (`results_n10-80.json`): 6-regular graphs from `networkx.random_regular_graph(6, n, seed=seed)`;
  Erdős–Rényi graphs exactly as in `run_random_graphs.py` (`random.Random(seed)`, each edge
  (i, j), i < j, kept with probability 6/n).

`run_random_graphs.py` needs `python-sat` (`pip install python-sat`) for the ground truth.
