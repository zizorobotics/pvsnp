# Technical breakdown: how this actually works

A plain-language, mathematical walkthrough of the real mechanism — what goes in, what comes
out, and how. Written after going back through every piece of the Lean code involved, checking
by grep which pieces are actually called by the proven theorems versus which are side
explorations that never got wired in. The Python solver (`experiments/quartic_bridge*.py`) is
not a separate thing to explain here: it's the same algorithm, communicated in code instead of
in proof. The Lean code is the real artifact, so that's what this document is about.

## 1. The one-paragraph version

Give every vertex of a graph a number in `{0, 1, 2}` for its color. "Vertex `u` and vertex `v`
have different colors" turns into one polynomial equation. "This graph has no valid 3-coloring"
turns into "this system of polynomial equations has no common solution." Proving *that* turns
into finding an algebraic combination of the equations that adds up to the constant `1` — a
flat contradiction, since `1` can never equal `0`. The search for that combination is kept
bounded by capping how large (what *degree*) the polynomials you're allowed to build are
allowed to get. Everything else in this project is either making that search fast and
mechanically checkable (`Closure4Port.lean`), or proving the search is guaranteed to eventually
succeed for every non-colorable graph (`PCHajosThm.lean` and what it's built on).

## 2. The algebraic trick: turning "different colors" into algebra

Work over GF(3) — arithmetic mod 3, so the only values are `0`, `1`, `2`, and every nonzero
value squared is `1` (`1² = 1`, `2² = 4 = 1 mod 3`).

Give vertex `v` a value `y_v ∈ {0, 1, 2}` — its color. For an edge `(u, v)`, define

```
E(u, v) := (y_u − y_v)² − 1
```

If `y_u = y_v`, then `(y_u − y_v)² = 0`, so `E(u, v) = −1 ≠ 0`.
If `y_u ≠ y_v`, then `y_u − y_v` is nonzero, so `(y_u − y_v)² = 1`, so `E(u, v) = 0`.

So: **`E(u, v) = 0` exactly captures "`u` and `v` have different colors."** A proper 3-coloring
of a graph `G` is exactly an assignment of values to every vertex that makes `E(u, v) = 0` for
every edge `(u, v)` in `G`. This is `PCTight.E`/`Lin` in the Lean code, and `edge(u, v)` in the
Python.

`G` has **no** 3-coloring exactly when this system of equations — one `E(u, v) = 0` per edge —
has no common solution at all.

## 3. Proving "no common solution": deriving a flat contradiction

Over a finite field like GF(3), there's a clean way to prove a system of polynomial equations
has no solution: find polynomials `c_1, c_2, ...` (one per equation) such that

```
c_1 · (equation 1) + c_2 · (equation 2) + ... = 1
```

identically. If every equation is forced to be `0` by some valid assignment, the left side would
have to equal `0` too — but it equals the constant `1`. Contradiction. So no valid assignment
can exist. This kind of certificate is the algebraic cousin of a resolution refutation in SAT
solving, specialized to this field.

The project's whole machinery is a way to **search for** such a certificate, and to make that
search terminate quickly: the certificate is built by

1. starting from the edge equations themselves,
2. multiplying existing known-zero polynomials by a single vertex variable `y_v` to get new
   known-zero polynomials (if `P = 0` then `y_v · P = 0` too) — using `y³ = y` (true for every
   value in `{0, 1, 2}`) to fold any cubic term straight back down to a linear one, so degree
   never explodes from this step alone,
3. combining known-zero polynomials linearly (Gaussian-elimination style — same idea as row
   reduction) to cancel terms and find simpler equivalent ones,
4. stopping the moment the constant `1` turns up among what's been derived — that's the
   contradiction, i.e. the proof that the graph has no 3-coloring.

**The degree cap is what keeps this a real algorithm instead of an infinite search.** Every
polynomial the process is allowed to build is capped at some fixed degree `d` (4, in this
project's main results) — meaning only polynomials built from at most `d` vertex-variables
multiplied together are ever considered. There are only so many such polynomials in `n`
variables (roughly `n^d` of them), so the whole search space is finite and, in fact,
polynomial-sized in `n`. This is the thing the project calls the "degree-4 closure": compute
every polynomial of degree ≤ 4 that the edge equations force to be zero, and see whether `1` is
among them.

**K4** (four vertices, every pair an edge) is the simplest graph with no 3-coloring, and it's
refuted directly at degree 3 — it's the literal base case the whole recursive argument
(section 6) builds up from.

## 4. The "derivator": what actually gets trusted

The word that matters here is `Derives` (`lean/PCTight.lean`) — the formal judgment "polynomial
`p` is a valid consequence of the axioms `S`, built using only these four moves, never
exceeding degree `d`":

- **`ax`**: an axiom itself (an edge equation) counts, if its degree is within budget.
- **`lin`**: `a·p + b·q` is valid if `p` and `q` are (any GF(3) scalars `a, b`).
- **`mulv`**: `y_v · p` is valid if `p` is, and multiplying by one more variable doesn't push
  past the degree budget.
- **`congr`**: if `p` and `q` have the same value at every possible color assignment (checked by
  brute-force truth-table, since there are only 3 values per variable), you can swap one for the
  other.

`DPoly` (`Closure4Port.lean`) is a polynomial bundled together with an actual `Derives` proof
that it equals zero. This is the whole soundness story in one sentence: **every function that
hands back a `DPoly` is forced, by the type system, to hand back a real proof alongside it** —
there's no code path that can produce a wrong answer and have Lean accept it, because "wrong
answer" and "valid `DPoly`" are mutually exclusive at the type level, not just checked
separately after the fact.

## 5. Two engines, same idea, different code

There are **two** separate, independently-built Lean implementations of this exact algorithm —
not one reused by the other. Worth being precise about which is which, since they prove
different things:

- **`Closure4Port.lean`** (`buildClosure`/`checkMembership`) — the clean, modern port of the
  Python algorithm. Fully proven: sound, total (decisive), and polynomial-cost/complexity,
  unconditionally (see the main README). It has **not** been connected to a completeness
  argument — it's never been proven that *this specific engine* always finds a refutation when
  one exists, for every graph.
- **`PCCert.lean`/`PCCertSize.lean`** (`certify`/`certifyT`, `check`, `run`) — a differently
  structured implementation (bitset `Form`s and `Line`s instead of `DPoly`/`Poly`, explicit
  `Step` values — `edge`/`mul`/`comb` — recorded as a certificate and replayed by a separate
  checker). This is the engine that's actually wired into the Hajós completeness theorem
  (`PCHajosThm.refuted_some_degree`, see the main README's Hajós section) — *this* one is
  proven to always eventually find the refutation for every non-colorable graph, at some degree.

Neither one calls the other. They're two honest, separate formalizations of the same
mathematical idea, each carrying its own soundness proof from scratch.

## 6. Why "some degree" instead of "always degree 4": the recursive argument

The completeness result above doesn't fall out of the closure search itself — brute-force
search can't prove a *negative* ("no refutation of this size exists, so don't bother looking
further"). It comes from a completely different, structural argument: **Hajós' theorem**,
formalized as an induction (`PCHajosThm.hajos_rec`): every graph with no 3-coloring can be built
up, step by step, from K4 by a specific operation (a "fold": take two graphs that are each one
vertex-pair short of sharing an edge, and glue them together along it). Each fold step costs
exactly one unit of degree (`PCHajosThm.fold_step`, `TightU d → TightU d → TightU (d+1)`) — so a
graph built from `k` folds needs degree `3 + k`, not a fixed number.

A separate, complementary finding (`PCHajosBudget`, the "joins and merges" result in the main
README) shows that *not every* construction step actually costs a degree — some are free — and
isolates a real, proven degree-4 result for graphs needing at most one costly step. Whether that
can be pushed to cover every graph at a single fixed degree is the genuinely open question this
whole project keeps circling back to (`FoldStep`, `Collapse`, `KeyStep` — three independent
attempts at exactly this, found, checked, and confirmed still unproven, not secretly solved and
left lying around — see the README's history of removing them once confirmed dormant).

## 7. What this project built but doesn't actually use: the "integrator"

`Integrator.lean` contains a second, completely different approach to 3-coloring, built earlier
and never connected to anything above. Worth explaining what it was trying to do, since real
work went into it, before saying plainly that it isn't part of the live mechanism.

The idea: the *number* of valid 3-colorings of a graph can be written exactly two different
ways and set equal. One way sums over all `3^n` color assignments directly (using a cosine-based
weight per edge that's `1` when colors differ, `0` otherwise). The other way comes from
expanding that same product using the cube roots of unity, which turns it into a sum over
"flows" — labelings of the edges satisfying one conservation equation per vertex, mod 3. The
file builds machinery (`WEdge`, `series`, `parallel`, `contract`, `coreSum`,
`contractionHolds`) to simplify that flow-sum step by step — contracting degree-1/2 vertices and
merging parallel edges — down to a "core" where, if the core is empty, the exact count can be
read off in polynomial time, with the contraction steps themselves serving as the certificate.
This is a genuinely different idea from the closure/refutation approach above: it's aimed at
**counting** colorings exactly, not at refuting non-existence via a degree-bounded algebraic
search.

Checked directly, not assumed: **nothing outside `Integrator.lean` calls any of this.** Every
other file that uses `Integrator` at all uses only its plain data definitions — `Graph`, `Mono`,
`monoDeg`, `monoMul`, `monosUpTo` — the bare types and arithmetic, not the counting/contraction
logic. The one place `Integrator.pcRefutes` is even mentioned elsewhere (`PCCert.lean`'s own
docstring) is as prose — "the same closure as `Integrator.pcRefutes`" — pointing out that
`PCCert`'s engine does a conceptually similar thing, not that it calls this code. So: not
complementary. A real, separate piece of work, sitting unused, not load-bearing for anything
claimed as proven.

## 8. Glossary (your words → the actual names)

| What you called it | What it actually is | Where |
|---|---|---|
| "the derivator" | `Derives` — the formal proof judgment every soundness claim is built on | `PCTight.lean` |
| "the integrator" | `Integrator.Graph`/`Mono` (used) + the counting/contraction machinery (not used anywhere else) | `Integrator.lean` |
| "the polynomial contraction thing" | `WEdge`/`series`/`parallel`/`contract`/`coreSum` — the flow-sum reduction for *counting* colorings exactly | `Integrator.lean`, same unused section |
| "degree kept constant" | Correct instinct, confirmed: both engines cap the monomial universe at a fixed degree (`monosUpTo n 4` / `columns n d`); the open question is whether *one* fixed degree can ever cover *every* graph, not whether degree is bounded at all | `Closure4Port.lean`, `PCCert.lean`, and the Hajós-chain section of the README |
