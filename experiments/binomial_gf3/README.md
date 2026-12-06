# Binomial equations over GF(3)

The quartic solver returns `UNDECIDED` on an unsatisfiable system of 24 quadratic equations. Put 16 variables in a 4 by 4 grid and require $x_{ij}^2=1$ for every entry. Require product $-1$ in the first row and $+1$ in each remaining row and column. For four signs $a,b,c,d$, encode the product requirement $abcd=s$ as $ab=s\,cd$.

Multiplying the four row products gives $-1$. Multiplying the four column products gives $+1$. Both multiply the same 16 entries.

Run the comparison from the repository root with Python 3.10 or later.

```sh
python3 experiments/binomial_gf3/verify.py
```

At commit [ca37916](https://github.com/zizorobotics/pvsnp/commit/ca3791673e311a33091645383ea382ae830201b2), the quartic closure stops with 4,124 basis rows. The binomial solver reports the contradiction. Enumeration of all 65,536 sign assignments gives the reference verdict for each of the 256 choices of row and column products. Exactly 128 choices have a solution.

## Binomial solver

`sparse_gf3.solve(n, equations)` returns a list of field values or `None` for an unsatisfiable system. It accepts the same monomial dictionaries as `quartic_bridge_SAT_full.py`. Each equation has at most two terms after normalization.

For an equality of signed monomials, if all variables on one side are nonzero, every variable on the other side must be nonzero. Apply this rule in both directions until it forces no more variables. The empty product is always nonzero. A monomial required to vanish gives a contradiction if the rule forces all its variables nonzero.

Set the remaining variables to zero. Each equality then either vanishes on both sides or involves only forced nonzero variables. Any solution on a larger support still satisfies the equations after this restriction. Write each forced value as $(-1)^{b_i}$. The remaining equalities are linear in the bits $b_i$ modulo two. At most $n$ passes add variables, and Gaussian elimination solves the sign equations in polynomial time. [Binomial method over finite fields](https://mathoverflow.net/a/517011)

## Graph coloring

Over GF(3), $u\ne v$ holds exactly when $u^2v+uv^2=0$ and at least one endpoint is nonzero. When both endpoints are nonzero, the binomial requires opposite signs.

`three_color(n, edges)` removes vertices with at most two neighbors and solves each connected component of the remaining 3-core. If a candidate makes both endpoints of an edge zero, the solver tries forcing each endpoint nonzero in turn. It restores the removed vertices in reverse order, with at least one color available at each step. For input size $L$ and at most $b$ edges per 3-core component, the time bound is $O(2^b\operatorname{poly}(L))$.

For a matching of $k$ edges, an explicit union of binomial systems needs $2^k$ cases to represent every coloring in the original variables. A binomial solution set is closed under coordinatewise products of three solutions because $c^3=c$ for every coefficient. Projecting out auxiliary variables preserves closure. Consider the $2^k$ colorings that use either $(1,0)$ or $(0,1)$ on each edge. If one case contains distinct colorings $p$ and $q$, it contains $p^2q$, which gives $(0,0)$ on an edge where they differ. Hence each case covers at most one of these colorings. Choosing one endpoint per edge and forcing it nonzero gives the matching upper bound. This counts cases in the representation. The algorithm colors a matching during vertex removal.
