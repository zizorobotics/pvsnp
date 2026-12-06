"""Check the binomial solver against enumeration and run the quartic solver on the grid."""

import importlib.util
from itertools import combinations, combinations_with_replacement, product
from math import prod
from pathlib import Path

from sparse_gf3 import solve, three_color


def satisfies(assignment, equations):
    return all(sum(c * prod(assignment[i] for i in monomial)
                   for monomial, c in p.items()) % 3 == 0 for p in equations)


def test_binomials():
    monomials = [(0,) * i + (1,) * j for i, j in product(range(3), repeat=2)]
    polynomials = [{}] + [{a: 1} for a in monomials]
    polynomials += [{a: 1, b: c} for a, b in combinations(monomials, 2) for c in (1, 2)]
    assignments = list(product(range(3), repeat=2))
    clause_list = [(0, 0), (0, 1), (1, 1)]
    systems = 0
    for equations in combinations_with_replacement(polynomials, 2):
        roots = [x for x in assignments if satisfies(x, equations)]
        for selection in range(8):
            clauses = [c for k, c in enumerate(clause_list) if selection & (1 << k)]
            valid = [x for x in roots if all(x[i] or x[j] for i, j in clauses)]
            result = solve(2, equations, clauses)
            assert (result is not None) == bool(valid)
            assert result is None or tuple(result) in valid
            systems += 1
    return systems


def test_graphs():
    count = 0
    for n in range(7):
        edges = list(combinations(range(n), 2))
        # Each assignment determines a bit mask of edges it can color.
        # Mark its subgraphs by a subset recurrence to obtain brute-force truth.
        truth = bytearray(1 << len(edges))
        for x in product(range(3), repeat=n):
            mask = sum(1 << k for k, (u, v) in enumerate(edges) if x[u] != x[v])
            truth[mask] = 1
        for mask in range(len(truth) - 1, -1, -1):
            if truth[mask]:
                for k in range(len(edges)):
                    truth[mask & ~(1 << k)] = 1
        for mask, colorable in enumerate(truth):
            graph = [edge for k, edge in enumerate(edges) if mask & (1 << k)]
            result = three_color(n, graph)
            assert (result is not None) == bool(colorable)
            assert result is None or all(result[u] != result[v] for u, v in graph)
            count += 1
    assert three_color(1, [(0, 0)]) is None
    bipartite = [(a, b) for a in range(3) for b in range(3, 6)]
    many_components = [(u + 6 * i, v + 6 * i) for i in range(200) for u, v in bipartite]
    witness = three_color(1200, many_components)
    assert witness is not None and all(witness[u] != witness[v] for u, v in many_components)
    assert three_color(1204, many_components + list(combinations(range(1200, 1204), 2))) is None
    return count


def grid_equations(charges):
    """Sixteen signs. Four row products and four column products are prescribed."""
    equations = [{(i, i): 1, (): 2} for i in range(16)]
    lines = [tuple(4 * r + c for c in range(4)) for r in range(4)]
    lines += [tuple(4 * r + c for r in range(4)) for c in range(4)]
    for k, (a, b, c, d) in enumerate(lines):
        # For signs, ab = target * cd iff abcd = target.
        equations.append({(a, b): 1, (c, d): 1 if charges & (1 << k) else 2})
    return equations


def test_grid():
    line_masks = [15 << (4 * r) for r in range(4)] + [0x1111 << c for c in range(4)]
    # Enumerate every +/- assignment, independently of both algebraic solvers.
    attainable = {sum(((negative & mask).bit_count() % 2) << k
                      for k, mask in enumerate(line_masks)) for negative in range(1 << 16)}
    assert len(attainable) == 128
    for charges in range(256):
        equations = grid_equations(charges)
        result = solve(16, equations)
        assert (result is not None) == (charges in attainable)
        assert result is None or satisfies(result, equations)
    return len(attainable)


def compare_quartic_solver():
    path = Path(__file__).resolve().parents[1] / "quartic_bridge_SAT_full.py"
    spec = importlib.util.spec_from_file_location("quartic_bridge_SAT_full", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    equations = grid_equations(1)
    closure = module.EquationClosure(16, equations)
    assert all(closure.contains(p) for p in equations)
    if not closure.refuted:
        # Input equations were checked above. Here we check closure under multiplication.
        assert closure.verify_closed([])
    result = module.solve(16, equations)
    verdict = result["verdict"]
    assert verdict in {"UNDECIDED", "UNSAT"}
    print(f"Quartic solver returned {verdict} on the inconsistent grid ({len(closure.rows)} basis rows).")


def main():
    assert solve(3, [{(0, 0, 1, 2): 1}, {(0, 1, 1, 2): 1, (): 2}]) is None
    assert solve(1, [{(0, 0, 0): 1, (0,): 2}]) == [0]
    assert solve(0, []) == []
    assert solve(0, [{(): 2}]) is None
    print(f"Checked {test_binomials()} two-variable systems with support clauses.")
    print(f"Checked {test_graphs()} labeled simple graphs on zero through six vertices.")
    print(f"Checked 256 sign patterns against all 65,536 grid assignments. {test_grid()} are feasible.")
    compare_quartic_solver()


if __name__ == "__main__":
    main()
