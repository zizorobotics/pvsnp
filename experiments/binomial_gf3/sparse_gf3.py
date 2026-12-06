"""Exact feasibility over GF(3) for binomials and clauses (x_i != 0 or x_j != 0).

Input equations use the pvsnp Python format. A key is a tuple of variable
indices, repeated for powers, and its value is a coefficient modulo three.
An empty tuple denotes the constant monomial. Each equation equals zero.
"""

from dataclasses import dataclass
from typing import Iterable, Mapping


Polynomial = Mapping[tuple[int, ...], int]


@dataclass(frozen=True)
class Term:
    support: int     # Variable set, as a bit mask
    odd_powers: int  # Variables with an odd exponent
    negative: int    # Sign bit of the coefficient


def _terms(n: int, polynomial: Polynomial) -> list[Term]:
    coefficients = {}
    for monomial, coefficient in polynomial.items():
        support = odd_powers = 0
        for i in monomial:
            if not isinstance(i, int) or not 0 <= i < n:
                raise ValueError("Variable index outside the specified range")
            support |= 1 << i
            odd_powers ^= 1 << i
        key = support, odd_powers
        coefficients[key] = (coefficients.get(key, 0) + coefficient) % 3
    terms = [Term(support, odd, int(c == 2))
             for (support, odd), c in coefficients.items() if c]
    if len(terms) > 2:
        raise ValueError("Equation has more than two terms after normalization")
    return terms


def _parity_solution(rows: Iterable[tuple[int, int]]) -> int | None:
    """Solve XOR equations and return the bit mask for a solution."""
    pivots = {}
    for mask, rhs in rows:
        while mask:
            pivot = mask.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = mask, rhs
                break
            basis_mask, basis_rhs = pivots[pivot]
            mask ^= basis_mask
            rhs ^= basis_rhs
        if mask == 0 and rhs:
            return None

    negative = 0
    for pivot in sorted(pivots):
        mask, rhs = pivots[pivot]
        if ((mask & negative).bit_count() % 2) != rhs:
            negative |= 1 << pivot
    return negative


def _least_solution(forced: int, zero_terms: list[Term],
                    pairs: list[tuple[Term, Term]]) -> tuple[int, int] | None:
    """Return (nonzero mask, negative mask) for the least feasible support."""
    support = forced
    while True:
        previous = support
        for a, b in pairs:
            if a.support & ~support == 0:
                support |= b.support
            if b.support & ~support == 0:
                support |= a.support
        if support == previous:
            break
    if any(t.support & ~support == 0 for t in zero_terms):
        return None
    rows = ((a.odd_powers ^ b.odd_powers, 1 ^ a.negative ^ b.negative)
            for a, b in pairs if a.support & ~support == 0)
    negative = _parity_solution(rows)
    return None if negative is None else (support, negative)


def solve(n: int, equations: Iterable[Polynomial],
          nonzero_pairs: Iterable[tuple[int, int]] = ()) -> list[int] | None:
    """Return a GF(3) witness, or None exactly when the input is infeasible."""
    if not isinstance(n, int) or n < 0:
        raise ValueError("Expected a nonnegative variable count")
    zero_terms, pairs = [], []
    for p in equations:
        terms = _terms(n, p)
        if len(terms) == 1:
            zero_terms.append(terms[0])
        elif len(terms) == 2:
            pairs.append((terms[0], terms[1]))

    clauses = []
    for i, j in nonzero_pairs:
        if not all(isinstance(v, int) and 0 <= v < n for v in (i, j)):
            raise ValueError("Clause variable outside the specified range")
        clauses.append((1 << i, 1 << j))

    pending = [0]
    while pending:
        solution = _least_solution(pending.pop(), zero_terms, pairs)
        if solution is None:
            continue
        support, negative = solution
        for a, b in clauses:
            if support & (a | b) == 0:
                pending.append(support | a)
                if a != b:
                    pending.append(support | b)
                break
        else:
            return [0 if not support & (1 << i) else 1 + ((negative >> i) & 1)
                    for i in range(n)]
    return None


def three_color(n: int, edges: Iterable[tuple[int, int]]) -> list[int] | None:
    """Color each remaining 3-core component, then extend to the peeled vertices."""
    if not isinstance(n, int) or n < 0:
        raise ValueError("Expected a nonnegative vertex count")
    neighbors = [set() for _ in range(n)]
    for u, v in edges:
        if not all(isinstance(w, int) and 0 <= w < n for w in (u, v)):
            raise ValueError("Edge endpoint outside the specified range")
        if u == v:
            return None
        neighbors[u].add(v)
        neighbors[v].add(u)

    removable = [u for u in range(n) if len(neighbors[u]) <= 2]
    peeled = []
    while removable:
        u = removable.pop()
        remaining = tuple(neighbors[u])
        peeled.append((u, remaining))
        for v in remaining:
            neighbors[v].remove(u)
            if len(neighbors[v]) == 2:
                removable.append(v)
        neighbors[u].clear()

    colors = [0] * n
    unseen = {u for u in range(n) if neighbors[u]}
    while unseen:
        vertices = [unseen.pop()]
        for u in vertices:
            for v in neighbors[u]:
                if v in unseen:
                    unseen.remove(v)
                    vertices.append(v)
        index = {u: i for i, u in enumerate(vertices)}
        local_edges = [(index[u], index[v]) for u in vertices for v in neighbors[u] if u < v]
        equations = [{(a, a, b): 1, (a, b, b): 1} for a, b in local_edges]
        witness = solve(len(vertices), equations, local_edges)
        if witness is None:
            return None
        for u, c in zip(vertices, witness):
            colors[u] = c

    for u, remaining in reversed(peeled):
        used = {colors[v] for v in remaining}
        colors[u] = next(c for c in range(3) if c not in used)
    return colors
