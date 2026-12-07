# Sudoku Benchmark: the World's Hardest Sudoku, and 26 More

**27 Sudoku puzzles. 27 correct answers. No backtracking, no wrong verdicts.**

Among them is **Arto Inkala's 2012 puzzle, widely called "the world's hardest Sudoku"**,
along with the other famous hard puzzles AI Escargot and Easter Monster. All were solved
by **the same polynomial solver used everywhere else in this repository**: the degree-4
GF(3) closure with greedy probing (`../quartic_bridge_SAT_full.py`), with no change to the
method and no Sudoku-specific rules. The solver never backtracks: it fixes cells one at a
time and keeps the first value its degree-4 closure does not refute.

| Group | Puzzles | Variables | Result |
|---|---|---|---|
| **World's hardest** (Inkala 2012) | 1 | 120 | **Solved** |
| Famous hard puzzles (AI Escargot, Easter Monster) | 2 | 116 – 120 | **Solved** |
| Random minimal puzzles (no clue can be removed) | 12 | 110 – 118 | **12 / 12 solved** |
| Sparse puzzles, only 17 clues (the minimum any unique Sudoku needs) | 4 | 128 | **4 / 4 solved** |
| Unsolvable variants (one clue changed, no solution exists) | 8 | 110 – 120 | **8 / 8 proved unsolvable** |
| **Total** | **27** | | **27 correct, 0 wrong, 0 undecided** |

## Highlights

- **The world's hardest Sudoku, solved without backtracking** (120 variables, 240 probes).
- **Every unsolvable puzzle proved impossible by algebra alone.** For all 8, the very first
  degree-4 closure derives the contradiction 1 = 0 directly, with no probing at all,
  including the unsolvable version of the world's hardest puzzle.
- **One unchanged solver.** The same equations-in, verdict-out solver that decides graph
  colouring, exact cover, integer programs, circuits and the rest of this repository.

## Results

| Puzzle | Clues | Variables | Answer | Probes | Time |
|---|---|---|---|---|---|
| Inkala 2012 ("world's hardest") | 21 | 120 | Solved | 240 | 1,740 s |
| AI Escargot | 23 | 116 | Solved | 232 | 303 s |
| Easter Monster | 21 | 120 | Solved | 238 | 171 s |
| Random minimal #1 – #12 | 22 – 26 | 110 – 118 | All solved | 215 – 240 | 7 – 31 s each |
| Sparse, 17 clues #1 – #4 | 17 | 128 | All solved | 247 – 259 | 175 – 3,269 s |
| Unsolvable variants (8) | 21 – 26 | 110 – 120 | All proved unsolvable | 0 | 1.5 – 293 s |

Every row is in `results.json` and `results.log`.

Times were measured with a faster implementation of the same solver, which gives identical
verdicts. The public reference implementation (`run_sudoku.py`) reaches the same answers
but takes much longer on the large puzzles.

## How a Sudoku becomes equations

Each empty cell gets two GF(3) variables a, b, and its digit is 3a + b + 1, so every pair is
exactly one of the digits 1–9. Two cells must differ unless both their variables match:

    (1 − (a₁ − a₂)²) · (1 − (b₁ − b₂)²) = 0        (degree 4)

That equation is written for every pair of cells sharing a row, column or box, with the
given digits substituted. Nothing else is added. A puzzle with 21 clues becomes 120
variables.

## Checking the answers yourself

- **`python check_answers.py`** re-checks all 27 puzzles with a plain backtracking Sudoku
  solver that shares no code with this repository: solvable puzzles really are solvable
  (and the recorded solution is valid and keeps every clue), and unsolvable ones really
  have no solution. It prints `27 puzzles checked, mismatches: 0`.
- **`python run_sudoku.py PUZZLE`** runs the solver on any puzzle (81 characters, `.` for an
  empty cell) and prints the completed grid.

## The puzzles

- **The three famous puzzles** are the published ones.
- **The 12 random minimal puzzles** were made by filling a random valid grid and removing
  clues in random order while the solution stayed unique, until no further clue could be
  removed.
- **The 4 sparse puzzles** keep 17 clues of a random filled grid; they have many solutions.
- **The 8 unsolvable variants** change one clue of a solvable puzzle (never creating an
  immediate clash), checked to have no solution.

Every puzzle is listed in `results.json` as an 81-character string, with its known answer.
For the puzzles with a unique solution the recorded solution is the only one, so it is the
grid the solver returned. The sparse puzzles have many valid solutions; the solver's grid
for each was checked against every row, column and box when it ran.

## Files

| File | What it is |
|---|---|
| `results.json` | All 27 puzzles: the grid, the known answer, the solver's verdict, probes, multiplications and time |
| `results.log` | The benchmark's run log |
| `sudoku_encoding.py` | The Sudoku-to-equations encoding above |
| `run_sudoku.py` | Runs the solver on one puzzle or on all of them |
| `check_answers.py` | Independent backtracking check of every recorded answer |
