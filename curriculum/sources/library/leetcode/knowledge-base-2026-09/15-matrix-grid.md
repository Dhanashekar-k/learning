# 15 — Matrix & Grid Problems

> A grid is not a data structure. It is a **shape**, and almost every "matrix problem" is a
> problem you already know wearing that shape: a prefix sum, a DP, a BFS, a monotonic stack.
> The difficulty is never the algorithm — it is the *coordinate mechanics* around it, and the
> fact that a 2-D index gives you four ways to be off by one instead of two.
>
> So this file is organised around three questions, in order:
>
> 1. **What are the coordinates doing?** (`DIRS`, one bounds predicate, `r*C+c`, `r±c`,
>    the aliasing trap.) Part 1. This is where most wrong answers actually come from.
> 2. **Can I rewrite the grid instead of allocating another one?** (rotate, spiral, marker
>    rows, two states in one cell.) Patterns 1–5.
> 3. **Which 1-D problem is hiding in here?** (prefix sums, histograms, row pairs, DP,
>    multi-source BFS, state-augmented search, diagonals.) Patterns 6–16.
>
> **Scope note.** Graph traversal theory — BFS/DFS correctness, Dijkstra's proof, union-find
> — live in files **20–22**; backtracking lives in **17**. Nothing here re-teaches them. What is
> here is what changes *because the graph is a grid*: the neighbour function is implicit, the
> node id is a pair, coordinates have arithmetic, and you are usually allowed to scribble on
> the input.
>
> Throughout: **R** = number of rows, **C** = number of columns. Never "n". A grid has two
> dimensions and saying "O(n²)" hides which one you meant. Every code block below was
> executed and cross-checked against a brute force on randomised grids.

---

## Recognition card

**Structure in one line:** an R×C array of cells where the interesting relation between cells
is **positional** — neighbour, same row, same column, same diagonal, same rectangle.

**The invariant:** every algorithm here maintains *a frontier or a boundary that only moves
one way.* Spiral: four boundaries that only shrink. BFS: a frontier whose distance only
grows. Staircase search: a rectangle that only loses a row or a column. Cell DP: a scan line
that only advances. **If you cannot name the monotone thing, you do not yet have the
algorithm.**

**Signals in the problem statement**

| Literal phrase | Go to |
|---|---|
| "adjacent", "4-directionally", "neighbouring cells" | grid-as-graph → Patterns 12–15 |
| "in-place", "O(1) extra space", "do not allocate another matrix" | Patterns 1, 3, 4 |
| "spiral", "layer by layer", "rings" | Pattern 2 |
| "sorted left-to-right **and** top-to-bottom" | Pattern 5 (staircase) |
| "sum of the submatrix / rectangle", many queries | Pattern 6 |
| "count submatrices with sum = target", "max sum rectangle ≤ k" | Pattern 11 |
| "largest square / rectangle of 1s" | Patterns 9, 10 |
| "minimum path sum", "how many paths", "falling path" | Patterns 7, 8 |
| "distance to the nearest 0 / gate / rotten orange", "minutes until all…" | Pattern 12 |
| "regions surrounded by", "cannot reach the border", "flows to both oceans" | Pattern 13 |
| "you may remove at most k obstacles", "collect keys", "with a state" | Pattern 14 |
| "minimise the maximum difference along the path", "effort", "swim" | Pattern 15 |
| "diagonal order", "same diagonal", "anti-diagonal" | Pattern 16 |

**Anti-signals — looks like a grid problem, isn't**

| Looks like | Actually |
|---|---|
| LC 79 *Word Search* — a grid and neighbours | Backtracking with an undo step, not a traversal → file **17**. BFS is wrong here; paths, not reachability. |
| LC 1091 vs LC 1631 — both "shortest path in a grid" | 1091's edges all cost 1 → BFS. 1631's cost is a **max** along the path → Dijkstra/binary search. Uniform cost is what licenses BFS. |
| LC 200 *Number of Islands* | Plain connected components → files **20–22**. Nothing about the grid shape matters except the neighbour function. |
| "matrix" in an LC title, e.g. 1572 *Matrix Diagonal Sum* | Sometimes it really is just two nested loops. Not every matrix problem hides an algorithm. |
| LC 378 *Kth Smallest in a Sorted Matrix* | The staircase (Pattern 5) finds a value; a *k-th* query needs binary search on value or a k-way heap merge. |
| LC 51 *N-Queens* | Backtracking → **17**. What this file contributes is only the `r+c` / `r−c` conflict keys (Pattern 16). |

**Cost table** (R rows, C columns, N = R·C cells)

| Operation | Cost | Reason |
|---|---|---|
| full scan / build a prefix-sum table | O(R·C) time | one visit per cell, O(1) work each |
| BFS or DFS over the grid | O(R·C) time | each cell enters the queue at most once; each pop does 4 (or 8) constant-time neighbour tests |
| Dijkstra over the grid | O(R·C·log(R·C)) | up to 4·R·C heap pushes, each O(log heap size), heap size ≤ pushes |
| rectangle sum after an O(R·C) prefix build | O(1) per query | four table lookups, inclusion–exclusion |
| staircase search on a doubly-sorted grid | O(R + C) | each step deletes one whole row or one whole column, so at most R + C steps |
| flattened binary search on a fully sorted grid | O(log(R·C)) | halving over R·C positions |
| row-pair compression | O(R²·C) | R(R+1)/2 row pairs × O(C) per pair |
| column-pair compression with a sorted list | O(C²·R·log R) | C² pairs × R insertions × O(log R) per `insort` |
| DP over cells with O(1) transition | O(R·C) time, O(C) space | one pass, one rolling row of C entries |
| state-augmented BFS with a k-dimension | O(R·C·k) | one node per (cell, resource value) |

**Template skeleton**

```python
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))          # right, down, left, up

def walk(grid):
    R, C = len(grid), len(grid[0])                 # C is defined once, from row 0
    def ok(r, c):                                  # ONE bounds predicate, written once
        return 0 <= r < R and 0 <= c < C
    seen = [[False] * C for _ in range(R)]         # NOT [[False]*C]*R  (see 1.3)
    for r in range(R):
        for c in range(C):
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if ok(nr, nc) and not seen[nr][nc]:
                    ...                            # the whole problem lives here
    return seen

assert walk([[0, 0], [0, 0]]) == [[False, False], [False, False]]
```

---

## Trick index

The inventory of *moves*. Scan this page when stuck; each line is written so the cue on the
right triggers the move on the left.

1. **Keep the four offsets in one module-level tuple** `DIRS = ((0,1),(1,0),(0,-1),(-1,0))` and loop `for dr, dc in DIRS` — reach for it the moment a statement says "adjacent" or "4-directionally", so the four cases can never be typed out inconsistently.
2. **Generate the 8-direction set** with `[(dr,dc) for dr in (-1,0,1) for dc in (-1,0,1) if (dr,dc) != (0,0)]` — reach for it when the statement says "including diagonally" (Game of Life, LC 1091).
3. **Write the bounds check once, as a single conjunction** `0 <= nr < R and 0 <= nc < C` — reach for it whenever you catch yourself splitting the low and high checks onto different lines; the missing half hides in the split.
4. **Never allocate with `[[0]*C]*R`** — reach for `[[0]*C for _ in range(R)]` every single time, because the `*R` form makes R aliases of *one* row.
5. **Pad the grid with a sentinel border** — reach for it when a fixed stencil (3×3 neighbourhood, convolution) makes the bounds test the hot inner statement.
6. **Flatten `(r,c)` to `r*C + c`, invert with `divmod(i, C)`** — reach for it when something wants one integer: a union-find parent array, a `bytearray` visited, a binary search over the whole matrix, a compact dict key.
7. **Transpose with `zip(*grid)`** — reach for it when you need columns as rows and allocation is allowed.
8. **Rotate 90° CW in one expression:** `[list(t) for t in zip(*grid[::-1])]` — reach for it when the rotation is *not* required to be in place.
9. **Rotate in place by composing two reflections** (transpose, then reverse each row) — reach for it when the statement bans a second matrix (LC 48).
10. **Turn a direction vector 90° clockwise with `dr, dc = dc, -dr`** — reach for it in any "walk forward, turn when blocked" simulation.
11. **Carry four shrinking boundaries `top/bot/left/right`** — reach for it for spirals and ring/layer peeling, in preference to a visited matrix.
12. **Guard the third and fourth legs of a spiral** with `if top <= bot:` and `if left <= right:` — reach for it the instant the remaining rectangle can degenerate to a single row or column.
13. **Use row 0 and column 0 of the matrix itself as the marker arrays** — reach for it when "O(1) extra space" is attached to a task whose obvious solution wants an O(R+C) flag array (LC 73).
14. **Give the one contested cell its own scalar flag** — reach for it whenever a row-marker array and a column-marker array both want to own cell (0,0).
15. **Pack the old state in bit 0 and the new state in bit 1 of the same cell** — reach for it when every cell must update *simultaneously* from its neighbours with no copy allowed (LC 289).
16. **Read `cell & 1`, write `cell |= 2`, finish with one `>>= 1` sweep** — the generic shape of trick 15, and it generalises to any two-state-in-one-slot problem.
17. **Start at the corner where the two sorted directions disagree** — reach for it in any doubly-sorted matrix (LC 240); the top-right and bottom-left are the only corners where one move strictly increases and the other strictly decreases.
18. **Build prefix tables with one extra row and column of zeros** — reach for it to delete every `if r == 0` branch from the recurrence.
19. **Rectangle sum by inclusion–exclusion:** `P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]` — reach for it when a static grid gets many rectangle-sum queries.
20. **2-D difference array:** `+1` at the corner, `-1` past the right and bottom edges, `+1` past both, then a 2-D prefix sum — reach for it when there are many *range updates* and a single final read (LC 2536).
21. **Fix a pair of rows (or columns) and collapse the strip to a 1-D array** — reach for it when the answer ranges over *submatrices* and you already know the 1-D version of the question (LC 1074, 363).
22. **Run the pair loop over the smaller dimension** (transpose first if needed) — reach for it whenever row-pair compression is O(min² · max); it can be a 100× constant on a 1×10⁵-shaped grid.
23. **Compose with a solved 1-D problem: per-row histogram + largest-rectangle-in-histogram** — reach for it for "largest rectangle of 1s" (LC 85). The move is *reuse*, not invention.
24. **"Best object ending at this cell", with a `min` over three predecessors** — reach for it for maximal square (LC 221): the three (k−1)-squares plus the cell exactly tile the k-square.
25. **Roll the DP down to one row** (`dp` of length C, overwritten left-to-right) — reach for it when the recurrence only touches the previous row and the cell to the left.
26. **Iterate backwards when the value depends on the future, not the past** — reach for it when the objective is "minimum resource needed to survive the *rest* of the path" (LC 174).
27. **When one forward scalar cannot summarise a prefix, ask what a *suffix* needs** — this is the reflex that produces trick 26, and it is the general cure for "two objectives, neither dominating".
28. **Seed the BFS queue with every source before the first pop** — reach for it whenever the question is "distance to the nearest X" over many X, or "how long until a spread finishes" (LC 542, 994, 286).
29. **Count BFS levels with `for _ in range(len(q)):`** — reach for it when you need a distance but do not want to store one per node.
30. **Mark visited by writing into the grid itself** — reach for it when the input may be destroyed and O(1) extra space is wanted; say out loud that you are destroying it.
31. **Invert the question: compute the complement, negate at the end** — reach for it when the property is "enclosed", "cannot escape", "not reachable from the border" (LC 130).
32. **Flood inwards from the border, once per boundary class, then intersect** — reach for it when a cell must reach *two* different targets (LC 417).
33. **Reverse the direction of the relation** — "can this cell reach the ocean going downhill" becomes "which cells can the ocean reach going uphill". Reach for it when many sources share one target, or vice versa.
34. **Add a dimension to the visited set** — reach for it whenever legal moves depend on a resource: `(r, c, k_left)`, `(r, c, keys_mask)`, `(r, c, direction)`, `(r, c, steps % k)` (LC 1293, 864).
35. **Keep only the best value of the extra dimension per cell** — reach for it when that dimension is monotone (more budget is never worse); it collapses O(R·C·k) states to O(R·C).
36. **Short-circuit with a Manhattan bound** — reach for it in LC 1293: if `k >= R + C - 3` the answer is exactly `R + C - 2` and no search is needed.
37. **Dijkstra with `max(path, edge)` instead of `path + edge`** — reach for it when the path cost is a *bottleneck* (minimise the maximum), not a sum (LC 1631, 778).
38. **Binary search the answer, verify with a plain flood fill** — reach for it as the alternative to 37 whenever feasibility is monotone in the threshold; it is easier to get right under pressure.
39. **0-1 BFS with a deque** (`appendleft` for a 0-cost edge, `append` for a 1-cost edge) — reach for it when every edge costs 0 or 1 (LC 1368); it is Dijkstra minus the log factor.
40. **Make one "edge" a whole roll until a wall** — reach for it when the mover does not stop at every cell (LC 505, 499).
41. **Index "/" diagonals by `r + c` and "\\" diagonals by `r - c`** — reach for it for any diagonal traversal, diagonal sum, or "no two on a diagonal" constraint.
42. **Shift `r - c` by `+ (C - 1)`** to make it a non-negative array index — reach for it when you want a list rather than a dict for the "\\" diagonals.
43. **Bucket cells by `r + c` and reverse alternate buckets** — reach for it for zig-zag diagonal traversal (LC 498, 1424); it replaces a four-case boundary simulation with six lines.
44. **Use `r + c` and `r - c` as conflict keys in a set** — reach for it in N-Queens and every "no two on the same diagonal" placement problem.
45. **Convert to an explicit graph only when adjacency is *not* the neighbour relation** — portals, contracted nodes, MST/union-find over cells, or edge weights the grid cannot express.
46. **Prefer a `bytearray` over a set of tuples for a plain visited array** — *measured*: 1.6× faster on a 300×300 full BFS. A big-int bitmask is 6.8× **slower** at that size, because every `|=` copies the whole integer; bitmasks are for state that fits in a word, not for visited arrays.

---

# Part 1 — Grid mechanics

Nothing in this part is an algorithm. It is the layer where wrong answers are actually
produced, so it comes first.

## 1.1 `DIRS`, and why it is a constant

The four-neighbour relation, written out longhand, is four nearly identical blocks — which is
four opportunities to mistype a sign. The fix is to make the *offsets* data:

```python
DIRS  = ((0, 1), (1, 0), (0, -1), (-1, 0))          # right, down, left, up
DIRS8 = tuple((dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0))

assert len(DIRS) == 4 and len(DIRS8) == 8
assert set(DIRS) <= set(DIRS8)
assert (0, 0) not in DIRS8
# every 8-neighbour offset is at Chebyshev distance 1
assert all(max(abs(dr), abs(dc)) == 1 for dr, dc in DIRS8)
# every 4-neighbour offset is at Manhattan distance 1
assert all(abs(dr) + abs(dc) == 1 for dr, dc in DIRS)
```

Three points that matter more than they look:

- **A tuple of tuples, at module level.** It is built once, it is immutable, and it cannot be
  accidentally mutated by an inner function. A list literal rebuilt inside a hot loop is pure
  waste.
- **The order is right/down/left/up, and that order is a clockwise cycle.** That is not
  cosmetic: for spiral-style simulations you want `DIRS[(i+1) % 4]` to be a right turn, and it
  is. Equivalently, `dr, dc = dc, -dr` maps `(0,1) → (1,0) → (0,-1) → (-1,0) → (0,1)`:

```python
d = (0, 1)                     # facing right
turns = []
for _ in range(4):
    turns.append(d)
    d = (d[1], -d[0])          # rotate 90° clockwise
assert turns == [(0, 1), (1, 0), (0, -1), (-1, 0)]
assert d == (0, 1)             # four turns is the identity
```

- **`DIRS8` as a comprehension, not a literal.** Eight hand-typed pairs is eight chances to
  write `(-1,-1)` twice and omit `(1,-1)`. The comprehension cannot make that mistake.

Two more offset sets worth knowing, both of which show up:

```python
KNIGHT = tuple((dr, dc) for dr in (-2, -1, 1, 2) for dc in (-2, -1, 1, 2)
               if abs(dr) != abs(dc))                    # LC 688, 1197
DIAG   = ((1, 1), (1, -1), (-1, 1), (-1, -1))            # diagonal-only moves, LC 1594-style
assert len(KNIGHT) == 8 and all(abs(a) + abs(b) == 3 for a, b in KNIGHT)
assert len(DIAG) == 4
```

## 1.2 Bounds checking as a single predicate

Python does not raise on a negative index. `grid[-1]` is the **last row**, silently. This is
the single most common source of a grid solution that "runs fine and gives the wrong answer".

```python
grid = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
assert grid[-1][0] == 7          # NOT an error — it wrapped to the bottom row
try:
    grid[3][0]
    raise AssertionError("unreachable")
except IndexError:
    pass                         # the positive side does raise; the negative side does not
```

So a bounds test that only checks the upper end is not a bounds test at all:

```python
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def neighbour_sum_broken(g, r, c):
    R, C = len(g), len(g[0])
    return sum(g[r + dr][c + dc] for dr, dc in DIRS
               if r + dr < R and c + dc < C)          # missing the >= 0 half

def neighbour_sum(g, r, c):
    R, C = len(g), len(g[0])
    return sum(g[r + dr][c + dc] for dr, dc in DIRS
               if 0 <= r + dr < R and 0 <= c + dc < C)

grid = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
assert neighbour_sum(grid, 0, 0) == 2 + 4 == 6
assert neighbour_sum_broken(grid, 0, 0) == 16        # 2 + 4 + grid[0][-1]=3 + grid[-1][0]=7
```

`neighbour_sum_broken(grid, 0, 0)` returns **16**; the correct answer is **6**. It picked up
`grid[0][-1] == 3` (wrapped around the row) and `grid[-1][0] == 7` (wrapped around the
column). No exception, no warning — just a wrong number, on a corner cell, which is exactly
where your two hand-checked test cases were not.

**The rule: write the bounds test once, as one chained comparison, and reuse it.**

```python
def make_ok(R, C):
    def ok(r, c):
        return 0 <= r < R and 0 <= c < C
    return ok

ok = make_ok(3, 4)
assert ok(0, 0) and ok(2, 3)
assert not ok(-1, 0) and not ok(0, -1) and not ok(3, 0) and not ok(0, 4)
```

`0 <= r < R` is one chained comparison in Python: `r` is evaluated once and both halves are
tested. There is no cheaper *and* no safer spelling. In a hot inner loop, inline it rather
than paying a function call — but inline the **whole** conjunction, never half of it.

**When the bounds test is genuinely hot:** pad instead (§1.6).

## 1.3 The aliasing trap: `[[0]*C]*R`

`list * k` does not copy the elements; it copies the *references* k times. For a list of ints
that is invisible, because ints are immutable and you rebind rather than mutate. For a list
of **lists** it is a disaster:

```python
bad = [[0] * 3] * 2
bad[0][0] = 1
assert bad == [[1, 0, 0], [1, 0, 0]]        # both rows changed — they ARE one row
assert bad[0] is bad[1]                     # the smoking gun

good = [[0] * 3 for _ in range(2)]
good[0][0] = 1
assert good == [[1, 0, 0], [0, 0, 0]]
assert good[0] is not good[1]
```

The concrete wrong output: after `bad[0][0] = 1`, `bad` is `[[1, 0, 0], [1, 0, 0]]` when you
expected `[[1, 0, 0], [0, 0, 0]]`. In a real problem this surfaces as "my `visited` marks
every row at once", or "my DP table has the same row repeated", and it is maddening to find
because the *code* around it is correct.

The trap survives one level of comprehension, which is how it sneaks into 3-D DP tables:

```python
bad3 = [[[0] * 2] * 3 for _ in range(2)]    # the INNER *3 still aliases
bad3[0][0][0] = 9
assert bad3[0] == [[9, 0], [9, 0], [9, 0]]  # three aliases of one length-2 list

good3 = [[[0] * 2 for _ in range(3)] for _ in range(2)]
good3[0][0][0] = 9
assert good3[0] == [[9, 0], [0, 0], [0, 0]]
```

**Rule:** the repetition operator `*` may appear only on the **innermost** dimension, whose
elements are immutable scalars. Every other dimension is a comprehension. Two safe idioms:

```python
R, C = 2, 3
a = [[0] * C for _ in range(R)]             # canonical
b = [[0 for _ in range(C)] for _ in range(R)]   # equivalent, slightly slower
c = list(map(list, [[0] * C] * R))          # also fine: map(list, ...) copies each row
assert a == b == c
a[0][0] = 1; c[0][0] = 1
assert a == c == [[1, 0, 0], [0, 0, 0]]
```

Two safe places `*` *is* fine, worth knowing so you do not over-correct:

```python
row = [0] * 5                               # a flat list of immutables — fine
grid_of_none = [[None] * 3 for _ in range(2)]   # None is immutable — fine
seen = bytearray(3 * 4)                     # flat visited — fine and fast (§1.4)
assert row == [0, 0, 0, 0, 0] and len(seen) == 12
```

And one deep-copy note: `[row[:] for row in grid]` copies a 2-D grid of scalars correctly;
`grid[:]` and `list(grid)` do **not** — they copy the outer list only, and the rows stay
shared.

```python
g = [[1, 2], [3, 4]]
shallow = g[:]
shallow[0][0] = 99
assert g == [[99, 2], [3, 4]]               # the original was mutated
g = [[1, 2], [3, 4]]
deep = [row[:] for row in g]
deep[0][0] = 99
assert g == [[1, 2], [3, 4]]                # safe
```

## 1.4 Flattening: `r*C + c` and `divmod(i, C)`

Row-major flattening is a bijection between `(r, c)` with `0 <= r < R, 0 <= c < C` and
`i` with `0 <= i < R*C`:

```python
R, C = 3, 4
pairs = [(r, c) for r in range(R) for c in range(C)]
flat = [r * C + c for r, c in pairs]
assert flat == list(range(R * C))                  # bijective, and order-preserving
assert all(divmod(r * C + c, C) == (r, c) for r, c in pairs)
```

Note it is `* C`, the number of **columns**, not rows. The mnemonic: moving down one row skips
one whole row's worth of cells, and a row is C cells long. Using `* R` is the single most
common flattening bug and it only shows up on non-square grids — so test on a 2×3.

```python
R, C = 2, 3
wrong = sorted((r * R + c) for r in range(R) for c in range(C))
assert wrong == [0, 1, 2, 2, 3, 4]                 # collisions: (0,2) and (1,0) both -> 2
right = sorted((r * C + c) for r in range(R) for c in range(C))
assert right == [0, 1, 2, 3, 4, 5]
```

**When flattening is worth it.** Not for readability — `grid[r][c]` is clearer than
`grid[r*C+c]`. Flatten when some *other* structure demands one integer:

| Reason | What it buys |
|---|---|
| **union-find** | The parent array is indexed by a single int. `DSU(R*C)`, then `union(r*C+c, nr*C+nc)`. LC 200 / 305 / 803 / 947. |
| **`bytearray` visited** | `bytearray(R*C)` is one contiguous allocation; `seen[r*C+c]` beats both a set of tuples and a list of lists. |
| **binary search over the whole matrix** | LC 74: the matrix is one sorted sequence; binary search over `0..R*C-1` and `divmod` to read a cell. |
| **compact dict key** | `(r*C + c) * K + extra` as an int key instead of a `(r, c, extra)` tuple — *measured* 1.5× faster on 2×10⁵ dict updates. |
| **bitmask state** | Only when `R*C <= ~25`: "set of visited cells" as one int, for TSP-style DP. |

And the measurement that stops you over-applying it — full BFS over a 300×300 open grid,
CPython 3.11:

| visited representation | time | why |
|---|---|---|
| `set` of `(r, c)` tuples | 0.081 s | hashes a tuple per test; allocates a tuple per test |
| `bytearray(R*C)`, index `r*C+c` | 0.051 s | one integer index into contiguous bytes — **1.6× faster** |
| big-int bitmask, `seen \|= 1 << (r*C+c)` | 0.547 s | **6.8× slower**: a 90 000-bit int is 3 000 CPython digits and every `\|=` copies all of them |

The bitmask row is the important one. Flattening to an integer *bitmask* is a trick for state
that fits in one or two machine words (≤ ~64 cells). Used as a visited array on a real grid it
is an accidental O(R·C) per operation, i.e. an O((R·C)²) algorithm hiding in a one-liner.

```python
import timeit
# tiny sanity check of the bitmask mechanics (not a benchmark)
R, C = 3, 4
seen = 0
for r, c in [(0, 0), (2, 3)]:
    seen |= 1 << (r * C + c)
assert (seen >> (0 * C + 0)) & 1 == 1
assert (seen >> (2 * C + 3)) & 1 == 1
assert (seen >> (1 * C + 1)) & 1 == 0
assert bin(seen).count("1") == 2
```

## 1.5 Transpose, rotate, reflect — the one-liners

`zip(*grid)` is the transpose, and it is worth internalising *why*: `*grid` unpacks the rows
as separate arguments, and `zip` takes one element from each — which is exactly a column.

```python
M = [[1, 2, 3],
     [4, 5, 6]]
assert [list(t) for t in zip(*M)] == [[1, 4], [2, 5], [3, 6]]     # transpose, 2x3 -> 3x2

# the four dihedral moves you actually need
assert [list(t) for t in zip(*M[::-1])]        == [[4, 1], [5, 2], [6, 3]]   # rotate 90° CW
assert [list(t) for t in zip(*M)][::-1]        == [[3, 6], [2, 5], [1, 4]]   # rotate 90° CCW
assert [row[::-1] for row in M]                == [[3, 2, 1], [6, 5, 4]]     # mirror L-R
assert M[::-1]                                 == [[4, 5, 6], [1, 2, 3]]     # mirror U-D
```

Three warnings:

- `zip(*grid)` yields **tuples**, not lists. If you plan to mutate, wrap in `list`.
- It allocates a new matrix. LC 48 forbids that; §Pattern 1 shows the in-place version.
- `zip` on a ragged (jagged) list silently truncates to the shortest row. On a genuine matrix
  that is fine; on a list-of-lists of varying length it is a silent data loss:

```python
ragged = [[1, 2, 3], [4, 5]]
assert [list(t) for t in zip(*ragged)] == [[1, 4], [2, 5]]     # the 3 is gone, silently
```

`itertools.zip_longest(*ragged, fillvalue=None)` is the loud version.

## 1.6 Padding with a sentinel border

If the neighbourhood is a fixed stencil and the bounds test is the hot statement, you can
delete the test entirely by growing the grid by one cell on each side:

```python
D8 = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)]

def live_neighbours_padded(board):
    R, C = len(board), len(board[0])
    P = [[0] * (C + 2) for _ in range(R + 2)]          # a ring of zeros around the board
    for r in range(R):
        P[r + 1][1:C + 1] = board[r]
    return [[sum(P[r + 1 + dr][c + 1 + dc] for dr, dc in D8)   # no bounds test at all
             for c in range(C)] for r in range(R)]

def live_neighbours_plain(b):
    R, C = len(b), len(b[0])
    return [[sum(b[r + dr][c + dc] for dr, dc in D8
                 if 0 <= r + dr < R and 0 <= c + dc < C)
             for c in range(C)] for r in range(R)]

b = [[1, 0, 1], [0, 1, 0], [1, 1, 0]]
assert live_neighbours_padded(b) == live_neighbours_plain(b)
assert live_neighbours_padded([[1]]) == [[0]]
```

Cost: O(R + C) extra cells (the ring) and one O(R·C) copy. Benefit: the inner loop loses a
four-term conjunction per neighbour. Use it for stencil sweeps and simulations; **do not** use
it for BFS/DFS, where you would then have to keep the +1 offset straight in the queue, and the
bookkeeping error rate goes up more than the speed does.

## 1.7 The iteration-order vocabulary

Naming the order you need is half of writing it. These are the ones that recur:

```python
M = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
R, C = 3, 3

row_major   = [M[r][c] for r in range(R) for c in range(C)]
col_major   = [M[r][c] for c in range(C) for r in range(R)]
reverse     = [M[r][c] for r in range(R - 1, -1, -1) for c in range(C - 1, -1, -1)]
boustro     = [M[r][c] for r in range(R)
               for c in (range(C) if r % 2 == 0 else range(C - 1, -1, -1))]   # snake
main_diag   = [M[i][i] for i in range(min(R, C))]
anti_diag   = [M[i][C - 1 - i] for i in range(min(R, C))]
by_sum      = [(r + c, M[r][c]) for r in range(R) for c in range(C)]          # "/" diagonals
by_diff     = [(r - c, M[r][c]) for r in range(R) for c in range(C)]          # "\" diagonals

assert row_major == [1, 2, 3, 4, 5, 6, 7, 8, 9]
assert col_major == [1, 4, 7, 2, 5, 8, 3, 6, 9]
assert reverse   == [9, 8, 7, 6, 5, 4, 3, 2, 1]
assert boustro   == [1, 2, 3, 6, 5, 4, 7, 8, 9]
assert main_diag == [1, 5, 9] and anti_diag == [3, 5, 7]
assert sorted({d for d, _ in by_sum}) == [0, 1, 2, 3, 4]        # R+C-1 = 5 "/" diagonals
assert sorted({d for d, _ in by_diff}) == [-2, -1, 0, 1, 2]     # R+C-1 = 5 "\" diagonals
```

Two facts to keep: there are exactly **R + C − 1** diagonals in each family, and `r + c`
ranges over `0 .. R+C-2` while `r − c` ranges over `−(C−1) .. R−1`. Shift the second by
`+(C−1)` when you want a list index (trick 42).

**Direction of iteration is a real degree of freedom.** Forward, backward, by diagonal, by
ring — a DP that is impossible in one order can be trivial in another. Pattern 8 (Dungeon
Game) is the canonical case; Pattern 3 (Set Matrix Zeroes) is a smaller one.

## 1.8 The cost model, in R and C

Two habits that pay off in interviews:

1. **Never say "n" for a grid.** "O(n²)" could mean O(R·C), O((R·C)²), O(R²·C) — three wildly
   different algorithms. Say what you mean.
2. **State what each factor counts.** "O(R·C) because every cell is pushed at most once and
   each pop does four constant-time neighbour tests" is an answer. "O(R·C)" alone is a guess
   that happened to be right.

The recurring shapes:

| Shape | Reads as |
|---|---|
| O(R·C) | one pass per cell |
| O(R·C·log(R·C)) | a heap or a sort over cells (Dijkstra, LC 778) |
| O(R²·C) | a pair of rows × a linear pass (row-pair compression) |
| O(R·C·k) | a state-augmented search with a k-valued resource |
| O(R + C) | a staircase walk that discards a whole row or column per step |
| O(log(R·C)) | binary search over the flattened matrix |
| O(R·C·4^L) | backtracking paths of length L (LC 79) — the one that isn't polynomial |

Space claims deserve the same treatment: "O(C) because the DP only reads the previous row, so
one rolling array of C entries suffices" is a different sentence from "O(1)".
---

# Part 2 — The patterns

## Pattern 1 — Rotate in place by composing two reflections

### 1. Intuition, no code

You cannot rotate a matrix by "moving each element to where it goes", not comfortably: the
destination of a cell is occupied by another cell whose destination is occupied by another,
and you end up chasing 4-cycles with a temporary. That works (it is the "four-way swap" method)
but it needs careful index arithmetic on the ring boundaries and it is easy to run twice over
the same ring.

The alternative is to notice that a rotation is **not a primitive**. In the plane, the
composition of two reflections about lines meeting at angle θ is a rotation by 2θ. Matrix
indices give you two reflections for free:

- **transpose** = reflect about the main diagonal (the line `r == c`),
- **reverse each row** = reflect about the vertical centre line.

Those two lines meet at 45°, so doing both is a rotation by 90°. Both reflections are
*involutions* (doing one twice is the identity) and both are easy to do in place with plain
swaps, because a reflection pairs cells up: cell A goes where cell B was and vice versa. A
swap needs no temporary array, only a temporary scalar — and Python does not even need that.

That is the whole trick: **decompose the hard in-place move into easy in-place moves.**

### 2. Recognition — how to spot it in an unseen problem

The pattern is legal when:

- the transformation is an element of the **dihedral group** of the square — one of the 8
  symmetries (4 rotations × optional mirror). Any of them factors into at most 2 of
  {transpose, reverse-rows, reverse-cols}.
- the matrix is **square** for an in-place version. A non-square transpose changes the shape
  (R×C → C×R), so it cannot be done in place in a Python list-of-lists at all.
- the statement says "**in place**" / "do not allocate another 2-D matrix".

Cues: "rotate the image by 90 degrees (clockwise)", "in-place", `n == matrix.length == matrix[i].length`.

**Where it looks applicable and is not:** LC 867 *Transpose Matrix* on a 2×3 input. The
transpose of a 2×3 is a 3×2 — a different object with a different number of rows. There is no
in-place version; the correct answer is to allocate, and `[list(t) for t in zip(*M)]` is it.
Trying to be clever here is a way to fail an easy problem. Likewise LC 189-style "rotate an
array by k" is a *different* trick (three reversals), even though it also factors into
reversals — do not import the 2-D reasoning into 1-D.

### 3. Minimal template, derived from the invariant

The invariant to hold onto: **after the transpose, the element originally at `(r, c)` sits at
`(c, r)`; after reversing every row of an n-column matrix, the element at `(i, j)` sits at
`(i, n-1-j)`.** Compose them and read off where `(r, c)` ends up.

Start from the definition. Rotating 90° clockwise sends the cell at row `r`, column `c` to row
`c`, column `n-1-r`: the top row becomes the right column, in order. So the target satisfies

```
    result[c][n-1-r] = M[r][c]        equivalently        result[i][j] = M[n-1-j][i]
```

Now compose the two reflections. Let `T[i][j] = M[j][i]` (transpose). Reverse each row of `T`:

```
    Rev[i][j] = T[i][n-1-j] = M[n-1-j][i]
```

which is *exactly* the formula for `result`. That is the proof, in two substitutions — and it
also tells you the order: transpose **first**, reverse rows **second**. Swap the order and you
get the other rotation.

The in-place transpose swaps `(r, c)` with `(c, r)` — so iterate only the **strict upper
triangle** `c > r`, or you swap every pair twice and land back where you started:

```python
def rotate(M):
    n = len(M)
    for r in range(n):
        for c in range(r + 1, n):                 # c > r: each unordered pair exactly once
            M[r][c], M[c][r] = M[c][r], M[r][c]
    for row in M:
        row.reverse()                             # in place, no new list
    return M

A = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
assert rotate(A) == [[7, 4, 1], [8, 5, 2], [9, 6, 3]]
```

Every line is forced: `range(r+1, n)` because `c == r` is a self-swap and `c < r` is the same
pair again; `row.reverse()` rather than `row[::-1]` because the latter allocates.

### 4. Worked example — LC 48 *Rotate Image*

**a. Problem.** Given an `n × n` matrix `matrix` representing an image, rotate it by 90°
**clockwise**, **in place**. Constraints: `n == matrix.length == matrix[i].length`,
`1 <= n <= 20`, `-1000 <= matrix[i][j] <= 1000`. "You have to modify the input 2-D matrix
directly. **DO NOT** allocate another 2-D matrix."

**Thought process — what actually goes through your head, in order:**

1. *"n × n, and it says **in place**, twice, in capitals."* The squareness is a gift and the
   in-place demand is the whole problem. If it were R × C I would stop worrying and call `zip`,
   because a non-square transpose changes the object's shape and cannot be in place at all.
   Square means the destination of every cell is another cell of the same matrix, so a
   permutation-in-place is at least *possible*.
2. *First idea: just move each element where it goes.* `out[c][n-1-r] = M[r][c]`, done. Then I
   read the constraint again — no second matrix. So I try to do it directly on `M`, and it dies
   immediately: writing `M[c][n-1-r]` destroys a value I have not read yet. Concretely on
   `[[1,2],[3,4]]`, `M[0][0]=1` wants to go to `(0,1)`, which currently holds `2`, which wants
   `(1,1)`… I am chasing a cycle and I need a temporary and a way to know which cycles I have
   already done. **Killed by bookkeeping, not by impossibility.**
3. *Second idea: chase the cycles deliberately.* Rotation decomposes the matrix into 4-cycles,
   one per position in each concentric ring. That is the "four-way swap" solution — it works and
   it is O(1) space. But writing the ring bounds under pressure (`for layer in range(n//2): for
   i in range(layer, n-1-layer)` and four index expressions) is where I *always* make a sign
   error. I want something with fewer indices.
4. *The observation that unlocks it:* a rotation is not a primitive. It is a **composition of
   two reflections** — and a reflection is a set of independent 2-cycles, i.e. plain swaps, with
   no cycle-chasing and no temporary array. The two reflections a matrix hands me for free are
   the transpose (about the main diagonal) and the row reversal (about the vertical centre).
   They meet at 45°, so their composition is a 90° rotation. The cue that triggered it: *"in
   place" + "I keep making index errors" → look for a factorisation into moves that are
   individually trivial.* Then I verify the direction on a 2×2 rather than trusting my memory
   of which order gives clockwise.

**b. Brute force.** Allocate `out = [[0]*n for _ in range(n)]`, write
`out[c][n-1-r] = M[r][c]`, then copy back row by row. **O(n²) time** (one write per cell) and
**O(n²) extra space** (the whole second matrix) — which the problem explicitly forbids. Note
the copy-back `M[:] = out` is legal and does not "allocate another matrix" in spirit, but the
`out` table itself does.

**c. The key observation.** A 90° rotation is a *product of two reflections*, and each
reflection is realisable by swaps, which need O(1) extra space. Concretely
`M[r][c] → M[c][n-1-r]` factors as `M[r][c] → M[c][r] → M[c][n-1-r]`.

**d. Derivation.** From (c): step one is the transpose (`(r,c) → (c,r)`), step two is a
per-row reversal (`(i,j) → (i,n-1-j)`). Composing: `(r,c) → (c,r) → (c, n-1-r)` ✓. Each step
is a set of independent 2-cycles, so each is safe as a sequence of swaps in any order.

**e. Dry run** on `n = 3`, `M = [[1,2,3],[4,5,6],[7,8,9]]`:

| stage | matrix | what happened |
|---|---|---|
| start | `[[1,2,3],[4,5,6],[7,8,9]]` | — |
| swap (0,1)↔(1,0) | `[[1,4,3],[2,5,6],[7,8,9]]` | 2 and 4 exchanged |
| swap (0,2)↔(2,0) | `[[1,4,7],[2,5,6],[3,8,9]]` | 3 and 7 exchanged |
| swap (1,2)↔(2,1) | `[[1,4,7],[2,5,8],[3,6,9]]` | 6 and 8 exchanged — transpose done |
| reverse row 0 | `[[7,4,1],[2,5,8],[3,6,9]]` | |
| reverse row 1 | `[[7,4,1],[8,5,2],[3,6,9]]` | |
| reverse row 2 | `[[7,4,1],[8,5,2],[9,6,3]]` | **answer** |

Check one cell against the spec: `M[0][0] = 1` must end at `(0, n-1-0) = (0,2)`. It did.

**f. Code.**

```python
def rotate(matrix):
    """LC 48 — rotate n x n clockwise, in place."""
    n = len(matrix)
    for r in range(n):                              # reflect about the main diagonal
        for c in range(r + 1, n):
            matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]
    for row in matrix:                              # reflect about the vertical centre
        row.reverse()
    return matrix

def rotate_reference(M):
    n = len(M)
    return [[M[n - 1 - j][i] for j in range(n)] for i in range(n)]

import random
random.seed(0)
for n in range(1, 12):                              # cross-check against the definition
    A = [[random.randint(-1000, 1000) for _ in range(n)] for _ in range(n)]
    want = rotate_reference(A)
    got = rotate([row[:] for row in A])
    assert got == want, (n, A)
    for r in range(n):                              # and against the geometric spec
        for c in range(n):
            assert want[c][n - 1 - r] == A[r][c]
assert rotate([[1]]) == [[1]]
assert rotate([[1, 2], [3, 4]]) == [[3, 1], [4, 2]]
print("LC 48 ok")
```

**g. Complexity.** **Time O(n²)** — the transpose touches each of the n(n−1)/2 strict
upper-triangle pairs once, and the reversal touches each of the n² cells once; both are
Θ(n²). **Space O(1)** — the swap uses a tuple of two scalars, and `list.reverse()` is in
place. (For a general R×C grid this pattern only applies when R == C, so writing "n" here is
legitimate — one of the few places in this file where it is.)

### 5. Correctness / invariant proof

Let `σ(r,c) = (c,r)` (transpose) and `τ(i,j) = (i, n-1-j)` (row reversal). Both are
involutions on the index set and both are bijections.

- The transpose loop realises σ: for each unordered pair `{(r,c),(c,r)}` with `r < c` it
  performs exactly one swap, and diagonal cells `(r,r)` are fixed points of σ so they need no
  work. Because `c` ranges over `r+1..n-1`, each unordered pair is visited exactly once, so no
  swap is undone.
- The reversal loop realises τ, one row at a time, independently.
- Therefore the final content of index `p` is the original content of `σ⁻¹(τ⁻¹(p))`. With
  `p = (i,j)`: `τ⁻¹(i,j) = (i, n-1-j)` and `σ⁻¹(i, n-1-j) = (n-1-j, i)`. So
  `final[i][j] = M[n-1-j][i]`, which is the definition of a 90° clockwise rotation. ∎

The step that people get wrong is "each unordered pair exactly once". That is what
`range(r+1, n)` buys, and the proof breaks immediately without it.

### 6. Common mistakes, with counterexamples

**M1 — transposing over the full square.**

```python
def rotate_full_square(M):
    n = len(M)
    for r in range(n):
        for c in range(n):                          # BUG: every pair swapped twice
            M[r][c], M[c][r] = M[c][r], M[r][c]
    for row in M:
        row.reverse()
    return M

assert rotate_full_square([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [[3, 2, 1], [6, 5, 4], [9, 8, 7]]
# correct answer is [[7,4,1],[8,5,2],[9,6,3]]
```

Input `[[1,2,3],[4,5,6],[7,8,9]]` → **`[[3,2,1],[6,5,4],[9,8,7]]`**, which is a horizontal
mirror, not a rotation. The double swap cancels the transpose, leaving only the reversal.

**M2 — wrong order, or wrong second reflection.** Transpose then reverse the *rows list*
(`M.reverse()`) instead of each row gives the **counter**-clockwise rotation:

```python
def rotate_ccw(M):
    n = len(M)
    for r in range(n):
        for c in range(r + 1, n):
            M[r][c], M[c][r] = M[c][r], M[r][c]
    M.reverse()                                     # reverse the ORDER OF ROWS
    return M

assert rotate_ccw([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [[3, 6, 9], [2, 5, 8], [1, 4, 7]]
```

That is the right answer to a different question. Keep them straight by the one-line rule:
**CW = transpose + reverse each row; CCW = transpose + reverse the row order.** If you can
only remember one, remember that reversing rows moves the *top row to the right column*, so it
must be the clockwise one.

**M3 — `row = row[::-1]` inside the loop.** Rebinding the loop variable does nothing to the
matrix:

```python
M = [[1, 2], [3, 4]]
for row in M:
    row = row[::-1]                                 # BUG: rebinds a local name
assert M == [[1, 2], [3, 4]]                        # unchanged
for i in range(len(M)):
    M[i] = M[i][::-1]                               # this works, but allocates
assert M == [[2, 1], [4, 3]]
```

**M4 — assuming it generalises to R×C.** For a 2×3, `zip` is the only sane answer; there is no
in-place rotation because the object changes shape.

### 7. Interview variations

| Twist | What changes |
|---|---|
| rotate 180° | Two reflections about perpendicular lines: `M.reverse()` **and** `row.reverse()` for each row. Or just `M[:] = [row[::-1] for row in M[::-1]]`. |
| rotate 270° CW (= 90° CCW) | transpose + reverse row order (M2 above). |
| "rotate by k·90°" | `k %= 4`, then apply the base rotation `k` times — or pick the single closed form. Never loop 4 times. |
| **non-square** transpose (LC 867) | Allocate. `[list(t) for t in zip(*M)]`. O(R·C) time and space. |
| rotate a *ring* at a time (four-way swap) | Also O(1) space; useful when you must rotate only a sub-square, or on a language without cheap row reversal. Harder to get right — the ring loop is `for layer in range(n//2): for i in range(layer, n-1-layer)`. |
| in-place transpose of a **non-square** matrix in a flat array | This is the "in-place matrix transposition" problem — genuinely hard (cycle-following on the permutation `i → (i*R) mod (R*C-1)`). Mention it, do not attempt it under time pressure. |
| LC 2352 *Equal Row and Column Pairs* | `Counter(map(tuple, grid))` against `zip(*grid)` — the transpose used as a *hashing* device, not a transformation. |

Here is the ring version, for completeness, verified against the same reference:

```python
def rotate_rings(M):
    n = len(M)
    for layer in range(n // 2):
        last = n - 1 - layer
        for i in range(layer, last):
            off = i - layer
            top = M[layer][i]
            M[layer][i]            = M[last - off][layer]
            M[last - off][layer]   = M[last][last - off]
            M[last][last - off]    = M[i][last]
            M[i][last]             = top
    return M

import random
random.seed(1)
for n in range(1, 10):
    A = [[random.randrange(100) for _ in range(n)] for _ in range(n)]
    want = [[A[n - 1 - j][i] for j in range(n)] for i in range(n)]
    assert rotate_rings([row[:] for row in A]) == want
print("ring rotation ok")
```

Both are O(n²) time and O(1) space; the reflection version is four lines and the ring version
is ten, which is the whole argument for the reflection version.

### 8. Practice — no solutions

- **Entry:** 867 Transpose Matrix · 832 Flipping an Image · 1572 Matrix Diagonal Sum
- **Core:** 48 Rotate Image · 2352 Equal Row and Column Pairs · 1886 Determine Whether Matrix Can Be Obtained By Rotation
- **Stretch:** 2033 Minimum Operations to Make a Uni-Value Grid · 1861 Rotating the Box · 3212 Count Submatrices With Equal Frequency of X and Y

---

## Pattern 2 — The four-boundary walk (spiral / layer peeling)

### 1. Intuition, no code

There are two ways to walk a spiral, and picking the right one decides whether the problem is
easy or fiddly.

**Simulation:** keep a position and a direction; step forward; when the next cell is off-grid
or already visited, turn right. Correct, needs a visited matrix (O(R·C) extra space) or a
sentinel value written into the grid.

**Boundary shrinking:** keep four numbers — `top`, `bot`, `left`, `right` — describing the
rectangle of *not yet emitted* cells. Emit the top row, then `top += 1`. Emit the right
column, then `right -= 1`. Emit the bottom row, then `bot -= 1`. Emit the left column, then
`left += 1`. Repeat while the rectangle is non-empty.

The second needs O(1) extra space and no visited test at all, because the invariant does the
work: **every cell strictly inside `[top..bot] × [left..right]` has not been emitted, and every
cell outside it has been emitted exactly once.** Each leg both emits a line and shrinks the
rectangle to restore the invariant.

The one subtlety — and it is the whole difficulty of the problem — is that the rectangle can
become *degenerate* in the middle of an iteration. After emitting the top row and the right
column, the rectangle may already be empty; the third and fourth legs must then not run, or
they walk back over cells they already emitted.

### 2. Recognition — how to spot it in an unseen problem

Legal when the traversal decomposes into **nested rings**, i.e. the order is determined by
"peel the outer layer, recurse on the inside". Cues: "spiral order", "clockwise", "layer by
layer", "the outermost ring", "rotate the matrix by one position" (LC 1914), "diagonal
boundary of a rectangle".

The general shape is broader than spirals: any time you process a matrix as a sequence of
concentric rectangles, `top/bot/left/right` is the right state. LC 885 *Spiral Matrix III*
(walk off the grid and back on) and LC 2326 *Spiral Matrix IV* (fill from a linked list) are
the same four-boundary skeleton with a different payload.

**Where it looks applicable and is not:** LC 498 *Diagonal Traverse* also produces a
"zig-zaggy" order and also feels like a boundary walk, so people reach for four boundaries and
a direction flag. It is not a ring decomposition — the natural index is `r + c` (Pattern 16),
and the four-boundary attempt turns into a four-case boundary analysis that is much harder to
get right. Signal to tell them apart: a spiral's order is defined by *distance from the
border*; a diagonal traverse's order is defined by `r + c`.

### 3. Minimal template, derived from the invariant

**Invariant:** the cells not yet emitted are exactly the rectangle `[top..bot] × [left..right]`.

From that, each line writes itself:

- The loop runs while the rectangle is non-empty: `while top <= bot and left <= right`.
- Leg 1 emits row `top`, columns `left..right` — **all** of them, because they are all
  un-emitted by the invariant. Then row `top` is fully emitted, so `top += 1` restores it.
- Leg 2 emits column `right`, rows `top..bot` — note `top` has **already been incremented**,
  which is exactly right: the cell `(old top, right)` was emitted by leg 1 and must not be
  emitted again. Then `right -= 1`.
- Leg 3 emits row `bot`, columns `right..left` descending — but only **if row `bot` is still
  inside the rectangle**, i.e. `top <= bot`. If leg 1 already consumed the last row, `bot` is
  now above `top` and row `bot` is outside the invariant's rectangle. Then `bot -= 1`.
- Leg 4 emits column `left`, rows `bot..top` descending — only **if `left <= right`**, for the
  mirror reason. Then `left += 1`.

The two `if`s are not defensive programming; they are the invariant refusing to be violated.

```python
def spiralOrder(M):
    if not M or not M[0]:
        return []
    out = []
    top, bot, left, right = 0, len(M) - 1, 0, len(M[0]) - 1
    while top <= bot and left <= right:
        for c in range(left, right + 1):            # leg 1: top row, L -> R
            out.append(M[top][c])
        top += 1
        for r in range(top, bot + 1):               # leg 2: right column, T -> B
            out.append(M[r][right])
        right -= 1
        if top <= bot:                              # leg 3 only if a row is left
            for c in range(right, left - 1, -1):
                out.append(M[bot][c])
            bot -= 1
        if left <= right:                           # leg 4 only if a column is left
            for r in range(bot, top - 1, -1):
                out.append(M[r][left])
            left += 1
    return out

assert spiralOrder([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 2, 3, 6, 9, 8, 7, 4, 5]
```

### 4. Worked example — LC 54 *Spiral Matrix*

**a. Problem.** Given an `R × C` matrix, return all elements in spiral order (clockwise,
starting at the top-left). Constraints: `1 <= R, C <= 10`, `-100 <= M[i][j] <= 100`. **The
matrix need not be square** — that is the entire source of difficulty.

**Thought process — what actually goes through your head, in order:**

1. *"R and C are independent, and both can be 1."* That is the sentence I underline. A square
   spiral is easy and everyone's mental model; a 1×n or a 3×5 is where the code breaks. I also
   note there is nothing to optimise — the answer has R·C elements, so any solution is Ω(R·C)
   and the only question is correctness.
2. *First idea: simulate with a direction vector and a `visited` matrix.* Walk; if the next cell
   is off-grid or seen, turn right (`dr, dc = dc, -dr`). This is genuinely correct and I would
   ship it. What I dislike: it costs O(R·C) extra space for `visited`, and if I try to avoid
   that by writing a sentinel into the matrix I have to assume a value that cannot occur — and
   the constraints allow `-100..100`, so there is no safe sentinel. **Rejected for space, not
   for correctness.**
3. *Second idea: the visited set is never an arbitrary shape.* After any whole number of legs,
   the un-emitted cells are exactly a rectangle. So "have I been here?" is not a set query at
   all — it is four integers. That replaces an O(R·C) array with `top, bot, left, right`, and
   the loop bounds enforce the invariant so no membership test is ever needed.
4. *The moment it becomes a pattern:* I write the four legs and realise legs 3 and 4 read `bot`
   and `left` **after** legs 1 and 2 have already moved `top` and `right` — so on a thin
   rectangle the row I am about to emit may already be gone. That is the cue ("the rectangle can
   degenerate mid-iteration") and the fix falls straight out of the invariant: guard each of the
   last two legs with the condition that its edge is still inside the rectangle. I then
   *deliberately* test 1×4, 4×1, 3×5 and 5×3, because 3×3 and 2×4 pass even with the bug.

**b. Brute force.** Simulate: position, direction, `visited` matrix, turn right when the next
cell is off-grid or seen. **O(R·C) time** (one cell per step, R·C steps) and **O(R·C) space**
for `visited`. Perfectly acceptable, and worth stating first — but the boundary version is
O(1) space and has no visited test in the inner loop.

**c. The key observation.** The visited set is never an arbitrary shape. After `k` complete
legs, the emitted cells are exactly the complement of a rectangle. So the visited *set* can be
replaced by **four integers**, and "have I been here?" becomes "am I inside the rectangle?",
which is implied by the loop bounds and never has to be tested.

**d. Derivation.** Take the invariant "un-emitted = `[top..bot] × [left..right]`" and write
the four legs that each strip one edge off that rectangle, as in §3. The two guards fall out
of the requirement that a leg only runs when its edge is still inside the rectangle.

**e. Dry run** on the 3×4 matrix `[[1,2,3,4],[5,6,7,8],[9,10,11,12]]`:

| step | leg | emits | top | bot | left | right | output so far |
|---|---|---|---|---|---|---|---|
| — | init | — | 0 | 2 | 0 | 3 | `[]` |
| 1 | top row | 1,2,3,4 | **1** | 2 | 0 | 3 | `[1,2,3,4]` |
| 2 | right col (r=1..2) | 8,12 | 1 | 2 | 0 | **2** | `[…,8,12]` |
| 3 | `top(1) <= bot(2)` ✓ bottom row (c=2..0) | 11,10,9 | 1 | **1** | 0 | 2 | `[…,11,10,9]` |
| 4 | `left(0) <= right(2)` ✓ left col (r=1..1) | 5 | 1 | 1 | **1** | 2 | `[…,5]` |
| — | loop test: 1≤1 and 1≤2 ✓ | | | | | | |
| 5 | top row (c=1..2) | 6,7 | **2** | 1 | 1 | 2 | `[…,6,7]` |
| 6 | right col (r=2..1) → empty | — | 2 | 1 | 1 | **1** | — |
| 7 | `top(2) <= bot(1)` ✗ | *skipped* | 2 | 1 | 1 | 1 | — |
| 8 | `left(1) <= right(1)` ✓ left col (r=1..1) → `range(1, 1, -1)` empty | — | 2 | 1 | **2** | 1 | — |
| — | loop test: 2≤1 ✗ → stop | | | | | | |

Final: `[1,2,3,4,8,12,11,10,9,5,6,7]`. Step 7 is the guard earning its keep: without it, leg 3
would emit row `bot = 1`, columns 1 down to 1 — that is `7`, **again**.

**f. Code.**

```python
def spiralOrder(matrix):
    """LC 54."""
    if not matrix or not matrix[0]:
        return []
    out = []
    top, bot, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1
    while top <= bot and left <= right:
        for c in range(left, right + 1):
            out.append(matrix[top][c])
        top += 1
        for r in range(top, bot + 1):
            out.append(matrix[r][right])
        right -= 1
        if top <= bot:
            for c in range(right, left - 1, -1):
                out.append(matrix[bot][c])
            bot -= 1
        if left <= right:
            for r in range(bot, top - 1, -1):
                out.append(matrix[r][left])
            left += 1
    return out

def spiral_by_simulation(M):
    """Reference: the O(R*C)-space simulation, used only to cross-check."""
    R, C = len(M), len(M[0])
    seen = [[False] * C for _ in range(R)]
    out = []
    r = c = 0
    dr, dc = 0, 1
    for _ in range(R * C):
        out.append(M[r][c])
        seen[r][c] = True
        nr, nc = r + dr, c + dc
        if not (0 <= nr < R and 0 <= nc < C and not seen[nr][nc]):
            dr, dc = dc, -dr                     # turn right (trick 10)
            nr, nc = r + dr, c + dc
        r, c = nr, nc
    return out

for R in range(1, 8):                            # every shape from 1x1 to 7x7
    for C in range(1, 8):
        M = [[r * C + c + 1 for c in range(C)] for r in range(R)]
        assert spiralOrder(M) == spiral_by_simulation(M), (R, C)
assert spiralOrder([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]) == \
       [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]
assert spiralOrder([[7]]) == [7]
assert spiralOrder([[1, 2, 3]]) == [1, 2, 3]
assert spiralOrder([[1], [2], [3]]) == [1, 2, 3]
print("LC 54 ok")
```

**g. Complexity.** **Time O(R·C)** — every cell is appended exactly once, and the loop bounds
never revisit a cell, so the total number of iterations across all four legs is R·C. **Space
O(1)** beyond the output list (four integer boundaries; the output itself is O(R·C) because the
answer is that big).

### 5. Correctness / invariant proof

**Invariant I:** at the top of each `while` iteration, the multiset of emitted cells is exactly
the complement of `[top..bot] × [left..right]`, and every emitted cell was emitted once.

*Initially* the rectangle is the whole grid and nothing is emitted. ✓

*Preservation.* Leg 1 emits row `top` for `c ∈ [left..right]` — all un-emitted by I — then
`top += 1` removes exactly those cells from the rectangle. Leg 2 emits column `right` for
`r ∈ [top..bot]` where `top` is the **new** top, so the corner `(top-1, right)` is excluded
(it was emitted by leg 1); then `right -= 1`. Legs 3 and 4 are the mirror images, each guarded
so that it runs only if its edge is still inside the rectangle. In every case the emitted set
grows by exactly the cells removed from the rectangle. ✓

*Termination and completeness.* Each iteration strictly decreases `(bot - top) + (right - left)`
by at least 2 (legs 1 and 2 always run and always move `top` and `right`), so the loop
terminates. It exits only when the rectangle is empty, at which point by I every cell has been
emitted exactly once. ∎

The guards are the *only* place the proof could fail, which is why the next section is
entirely about them.

### 6. Common mistakes, with counterexamples

**M1 — omitting the two guards.** This is the bug.

```python
def spiral_no_guards(M):
    out = []
    top, bot, left, right = 0, len(M) - 1, 0, len(M[0]) - 1
    while top <= bot and left <= right:
        for c in range(left, right + 1): out.append(M[top][c])
        top += 1
        for r in range(top, bot + 1): out.append(M[r][right])
        right -= 1
        for c in range(right, left - 1, -1): out.append(M[bot][c])   # NO GUARD
        bot -= 1
        for r in range(bot, top - 1, -1): out.append(M[r][left])     # NO GUARD
        left += 1
    return out

# 1 x 4 : the whole row comes back
assert spiral_no_guards([[1, 2, 3, 4]]) == [1, 2, 3, 4, 3, 2, 1]     # want [1,2,3,4]
# 4 x 1 : the whole column comes back
assert spiral_no_guards([[1], [2], [3], [4]]) == [1, 2, 3, 4, 3, 2]  # want [1,2,3,4]
# 3 x 5 : the MIDDLE ROW is re-emitted (guard 1)
M35 = [[1, 2, 3, 4, 5], [6, 7, 8, 9, 10], [11, 12, 13, 14, 15]]
assert spiral_no_guards(M35) == [1,2,3,4,5,10,15,14,13,12,11,6,7,8,9,8,7]
#                                                        correct ends here ^^^^  (…,8,9)
# 5 x 3 : the MIDDLE COLUMN is re-emitted (guard 2)
M53 = [[1, 2, 3], [4, 5, 6], [7, 8, 9], [10, 11, 12], [13, 14, 15]]
assert spiral_no_guards(M53) == [1,2,3,6,9,12,15,14,13,10,7,4,5,8,11,8]
#                                                       correct ends here ^^^^ (…,8,11)
```

Concretely, on the 3×5 matrix the un-guarded version returns 17 values for a 15-cell matrix,
with `8, 7` tacked on the end; the correct answer is
`[1,2,3,4,5,10,15,14,13,12,11,6,7,8,9]`. On the 5×3 it returns 16 values with a spurious
trailing `8`.

**Why it survives casual testing:** a 3×3 and a 2×4 both come out *right* without the guards.
The guards only matter when a **middle row or column is left over**, which needs an odd
dimension bigger than 1, or a degenerate 1×C / R×1 input. If your test suite is
`[[1,2,3],[4,5,6],[7,8,9]]` you will ship the bug.

**M2 — using `top` before incrementing it in leg 2.** `for r in range(top, bot+1)` must run
*after* `top += 1`, or the corner cell `(top, right)` is emitted twice. On `[[1,2],[3,4]]` that
yields `[1,2,2,4,3]` instead of `[1,2,4,3]`.

**M3 — `while top < bot and left < right`.** Strict inequality drops the final single row or
column. `[[1,2,3]]` returns `[]`. The invariant says "rectangle non-empty", and a 1×3 rectangle
is non-empty, so `<=` is forced.

**M4 — `range(right, left, -1)` instead of `range(right, left - 1, -1)`.** Python's `range`
excludes the stop value, so the first spelling never emits column `left` on the bottom row.
`[[1,2],[3,4]]` → `[1,2,4]`, missing `3`.

**M5 — computing `C` from `len(matrix[0])` without checking `matrix` is non-empty.** LC 54's
constraints forbid it, but LC 59-style variants and interview follow-ups do not. One `if not
matrix or not matrix[0]: return []` costs nothing.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **LC 59** *Spiral Matrix II* — fill an n×n with 1..n² in spiral order | Identical skeleton; replace `out.append(M[..])` with `M[..] = v; v += 1`. The guards are still needed for odd `n` (the centre cell). |
| **LC 885** *Spiral Matrix III* — start anywhere, walk off the grid and back on | Boundaries no longer work. Use the *simulation* form with a growing step pattern 1,1,2,2,3,3,… and skip off-grid cells. |
| **LC 2326** *Spiral Matrix IV* — fill from a linked list, `-1` for leftovers | Same skeleton, initialise the matrix to `-1` and stop early when the list runs out. |
| counter-clockwise | Swap the roles: emit the left column downward first, then the bottom row, etc. Or spiral the transpose. |
| start from the inside and go out | Generate the outward spiral and reverse it. Cheaper than re-deriving. |
| **rotate the outer ring by k** (LC 1914) | Flatten each ring to a list, rotate it with slicing, write it back. The boundary loop is the ring *extractor*. |
| only the boundary (LC 2946-style) | One iteration of the four legs, no loop. |

LC 59, verified:

```python
def generateMatrix(n):
    """LC 59 — spiral fill 1..n*n."""
    M = [[0] * n for _ in range(n)]
    top, bot, left, right = 0, n - 1, 0, n - 1
    v = 1
    while top <= bot and left <= right:
        for c in range(left, right + 1):
            M[top][c] = v; v += 1
        top += 1
        for r in range(top, bot + 1):
            M[r][right] = v; v += 1
        right -= 1
        if top <= bot:
            for c in range(right, left - 1, -1):
                M[bot][c] = v; v += 1
            bot -= 1
        if left <= right:
            for r in range(bot, top - 1, -1):
                M[r][left] = v; v += 1
            left += 1
    return M

def read_spiral(M):
    """LC 54 again, compactly — used here only to check LC 59's output."""
    out, t, b, l, rt = [], 0, len(M) - 1, 0, len(M[0]) - 1
    while t <= b and l <= rt:
        out += [M[t][c] for c in range(l, rt + 1)]; t += 1
        out += [M[r][rt] for r in range(t, b + 1)]; rt -= 1
        if t <= b:
            out += [M[b][c] for c in range(rt, l - 1, -1)]; b -= 1
        if l <= rt:
            out += [M[r][l] for r in range(b, t - 1, -1)]; l += 1
    return out

assert generateMatrix(1) == [[1]]
assert generateMatrix(3) == [[1, 2, 3], [8, 9, 4], [7, 6, 5]]
for n in range(1, 12):                                  # every cell filled exactly once…
    M = generateMatrix(n)
    assert sorted(v for row in M for v in row) == list(range(1, n * n + 1))
    assert read_spiral(M) == list(range(1, n * n + 1))  # …and in the right order
print("LC 59 ok")
```

Note the self-check: reading the generated matrix back with LC 54's function must give
`1..n²` in order. Two independent implementations agreeing is worth more than eyeballing a
3×3.

### 8. Practice — no solutions

- **Entry:** 54 Spiral Matrix · 59 Spiral Matrix II · 2482 Difference Between Ones and Zeros in Row and Column
- **Core:** 2326 Spiral Matrix IV · 1914 Cyclically Rotating a Grid · 1861 Rotating the Box
- **Stretch:** 885 Spiral Matrix III · 2109 Adding Spaces to a String *(not a grid — but the same "boundary bookkeeping" discipline)* · 6 Zigzag Conversion

---

## Pattern 3 — The grid as its own marker array

### 1. Intuition, no code

Many grid problems have an obvious two-pass solution: **pass 1** collects a summary (which
rows contain a zero, which columns do), **pass 2** applies it. The summary is O(R + C) booleans.

When the problem demands O(1) extra space, the move is: **the matrix already has R + C cells
you are about to overwrite anyway.** Row 0 has C cells and column 0 has R cells. Use them as
the two flag arrays. You are not saving memory in some abstract sense — you are noticing that
the output does not depend on those cells' original values *except through the summary*, so
they can be repurposed once you have read what you need from them.

Two consequences that are the entire difficulty:

1. **Cell (0,0) is in both arrays.** Row 0 wants it to mean "column 0 has a zero"; column 0
   wants it to mean "row 0 has a zero". One of the two must be moved out to a scalar.
2. **Order matters.** The markers must be *written* before anything reads them, and *consumed*
   before they are overwritten by the answer. Get the order wrong and you clobber a marker
   mid-pass and produce a strictly larger set of zeros than the answer.

### 2. Recognition — how to spot it in an unseen problem

Legal when:

- the natural auxiliary structure is a **row-indexed and/or column-indexed array of flags**,
  size O(R + C), and
- the final value of the cells you want to borrow is **determined by the flags themselves**,
  so you can reconstruct them last.

Cues: "**in place**", "O(1) extra space" attached to a problem whose obvious solution is
O(R+C) space, "modify the matrix directly".

**Where it looks applicable and is not:** LC 289 *Game of Life* also says "in place" and also
has a two-pass smell, but its summary is *per cell*, not per row/column — there is no O(R+C)
structure to squeeze into a border. Its trick is different (two states in one cell, Pattern 4).
Signal: if the auxiliary data is O(R·C), no border can hold it, and you need bit-packing
instead of borrowing.

Also note the honest interview point: **the O(R+C) version is not wrong.** For a 200×200 grid
it is 400 booleans. The O(1) version exists because interviewers ask for it, and because the
reasoning — "which cells can I safely destroy, and when?" — is the transferable part.

### 3. Minimal template, derived from the invariant

**Invariant to maintain:** after the marking pass, for every `r ≥ 1` and `c ≥ 1`,
`M[r][0] == 0` iff row `r` originally contained a zero somewhere in columns `1..C-1`, and
`M[0][c] == 0` iff column `c` originally contained a zero somewhere in rows `1..R-1` — **plus**
the original row 0 / column 0 zeros, folded in.

That "plus" is where (0,0) becomes contested, so pull one of the two facts out first:

```python
def setZeroes(M):
    R, C = len(M), len(M[0])
    col0 = any(M[r][0] == 0 for r in range(R))   # rescue the fact row 0 would overwrite
    for r in range(R):                            # marking pass — read c >= 1 only
        for c in range(1, C):
            if M[r][c] == 0:
                M[r][0] = 0                       # "row r must be zeroed"
                M[0][c] = 0                       # "column c must be zeroed"
    for r in range(R - 1, -1, -1):                # apply pass — bottom-up, right-to-left
        for c in range(C - 1, 0, -1):
            if M[r][0] == 0 or M[0][c] == 0:
                M[r][c] = 0
        if col0:
            M[r][0] = 0                           # column 0 last, after its marker is used
    return M

assert setZeroes([[1, 1, 1], [1, 0, 1], [1, 1, 1]]) == [[1, 0, 1], [0, 0, 0], [1, 0, 1]]
```

Why each choice is forced:

- `col0` is computed **first**, before any marking, because marking writes into column 0.
- The marking loop starts at `c = 1`: column 0 is the marker array and must not be read as
  data. Its zeros are already captured in `col0`. Row 0's own zeros *are* read (when `r == 0`,
  `c ≥ 1`) and they correctly set `M[0][0] = 0`, which then means "row 0 must be zeroed".
- The apply loop goes **right-to-left, stopping at `c = 1`**, and handles column 0 only after
  the row's marker `M[r][0]` has been consumed. Bottom-up is not strictly required for the
  interior (`M[r][0]` and `M[0][c]` are never written by the interior loop), but it makes the
  ordering obviously safe when `r == 0` and keeps the rule simple: *consume markers before you
  overwrite them.*

### 4. Worked example — LC 73 *Set Matrix Zeroes*

**a. Problem.** Given an `R × C` integer matrix, if an element is `0`, set its **entire row and
column** to `0`. Do it **in place**. Constraints: `1 <= R, C <= 200`,
`-2³¹ <= M[i][j] <= 2³¹ - 1`. Follow-ups: an O(R·C) space solution is trivial; can you do
O(R + C)? Can you do it with **constant space**?

**Thought process — what actually goes through your head, in order:**

1. *"If an element is 0, set its entire row and column to 0"* — and the values are the full
   32-bit range. Two things register: (i) I must not let the zeros I *write* be mistaken for the
   zeros that were *there*, and (ii) there is no spare value I can use as a marker, so any
   "sentinel" plan is already dead.
2. *First idea: just do it in place, one pass.* Immediately wrong: `[[1,0],[1,1]]` becomes
   `[[0,0],[0,0]]` because the zero I write at `(0,0)` is then read as an input zero and takes
   out column 0 too. The correct answer is `[[0,0],[1,0]]`. **Killed by the cascade.**
3. *Second idea: two passes with two sets.* Collect `rows` and `cols` containing a zero, then
   rewrite. Clean, O(R·C) time, O(R+C) space, and I would offer it first in an interview. Then
   the follow-up asks for **constant** space and I have to give up the two sets.
4. *The unlock:* I ask *which cells am I allowed to destroy?* — and notice that any cell in a
   row that contains a zero is going to be 0 in the answer anyway. So marking `M[0][c] = 0` is
   not vandalism: it writes a value the answer already has. Row 0 and column 0 have exactly
   R + C cells, exactly the size of the summary. The cue is **"O(1) space demanded for an
   O(R+C) summary" → store the summary inside cells whose final value the summary determines.**
   The one wrinkle I then have to notice by myself: cell (0,0) belongs to both markers and can
   only mean one thing, so one of the two facts moves out to a scalar — and the order of the
   passes must consume every marker before overwriting it.

**b. Brute force.** Copy the matrix, then for each zero in the copy write a full row and column
of zeros into the original. **Time O(R·C·(R+C))** in the worst case — up to R·C zeros, each
costing R + C writes — or O(R·C) if you first collect the zero positions. **Space O(R·C)** for
the copy. The reason you cannot just do it in one pass on the original is the obvious one:

```python
def wrong_in_place(M):
    R, C = len(M), len(M[0])
    for r in range(R):
        for c in range(C):
            if M[r][c] == 0:
                for k in range(C): M[r][k] = 0
                for k in range(R): M[k][c] = 0
    return M

assert wrong_in_place([[1, 0], [1, 1]]) == [[0, 0], [0, 0]]   # want [[0,0],[1,0]]
```

The zeros you write are indistinguishable from the zeros that were there, so they cascade.
Input `[[1,0],[1,1]]` gives **`[[0,0],[0,0]]`**; the answer is `[[0,0],[1,0]]`.

**c. The key observation.** Two facts, together. (i) The answer depends on the input only
through *which rows* and *which columns* contain a zero — an O(R + C) summary. (ii) Every cell
of row 0 whose column contains a zero will end up 0 anyway, and likewise for column 0. So row
0 and column 0 can carry the summary: writing a marker there only ever writes a value that the
final answer also has.

That second half is the part people skip, and it is what makes the trick *safe* rather than
lucky. Marking `M[0][c] = 0` is not vandalism — column `c` contains a zero, so `M[0][c]` is
going to be 0 in the answer regardless.

**d. Derivation.** Rescue the one bit that row 0's markers will destroy (`col0`), mark using
`M[r][0]` and `M[0][c]` while reading only `c ≥ 1`, then apply. The only remaining question is
ordering, answered in §3.

**e. Dry run** on `M = [[1,1,1],[1,0,1],[1,1,1]]` (R = C = 3):

| stage | matrix | note |
|---|---|---|
| start | `[[1,1,1],[1,0,1],[1,1,1]]` | |
| `col0` | `False` | no zero in column 0 |
| mark (1,1)=0 | `[[1,0,1],[0,0,1],[1,1,1]]` | wrote `M[1][0]=0` and `M[0][1]=0` |
| apply r=2 | `[[1,0,1],[0,0,1],[1,0,1]]` | `M[0][1]==0` → `M[2][1]=0`; `M[2][0]` marker is 1 |
| apply r=1 | `[[1,0,1],[0,0,0],[1,0,1]]` | `M[1][0]==0` → the whole row |
| apply r=0 | `[[1,0,1],[0,0,0],[1,0,1]]` | `M[0][0]==1`, only `M[0][1]` already 0 |
| **answer** | `[[1,0,1],[0,0,0],[1,0,1]]` | ✓ |

Notice that at "apply r=1" the row marker `M[1][0]` is read *and then overwritten* by the same
value it already had; that is why bottom-up-with-column-0-last is safe.

**f. Code.**

```python
def setZeroes(matrix):
    """LC 73 — O(1) extra space."""
    R, C = len(matrix), len(matrix[0])
    col0 = any(matrix[r][0] == 0 for r in range(R))
    for r in range(R):
        for c in range(1, C):
            if matrix[r][c] == 0:
                matrix[r][0] = 0
                matrix[0][c] = 0
    for r in range(R - 1, -1, -1):
        for c in range(C - 1, 0, -1):
            if matrix[r][0] == 0 or matrix[0][c] == 0:
                matrix[r][c] = 0
        if col0:
            matrix[r][0] = 0
    return matrix

def setZeroes_reference(M):
    R, C = len(M), len(M[0])
    rows = {r for r in range(R) for c in range(C) if M[r][c] == 0}
    cols = {c for r in range(R) for c in range(C) if M[r][c] == 0}
    return [[0 if r in rows or c in cols else M[r][c] for c in range(C)] for r in range(R)]

import random
random.seed(2)
for _ in range(5000):
    R, C = random.randint(1, 4), random.randint(1, 4)
    M = [[random.choice([0, 1, 2, 3]) for _ in range(C)] for _ in range(R)]
    assert setZeroes([row[:] for row in M]) == setZeroes_reference(M), M
assert setZeroes([[1, 1, 1], [1, 0, 1], [1, 1, 1]]) == [[1, 0, 1], [0, 0, 0], [1, 0, 1]]
assert setZeroes([[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]) == \
       [[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]]
print("LC 73 ok")
```

**g. Complexity.** **Time O(R·C)** — the `col0` scan is R, the marking pass is R·C, the apply
pass is R·C; three passes, each with O(1) work per cell. **Space O(1)** — one boolean, plus
loop indices; the markers live inside the matrix.

### 5. Correctness / invariant proof

Write `Z_row(r)` for "row `r` contains a zero in the original matrix", `Z_col(c)` likewise. The
answer is: `out[r][c] == 0` iff `Z_row(r) or Z_col(c)`, else `out[r][c] == M[r][c]`.

*After the marking pass*, for `r ≥ 1`: `M[r][0] == 0` iff (the original `M[r][0]` was 0) or
(some `M[r][c] == 0` with `c ≥ 1`) — i.e. iff `Z_row(r)`. Symmetrically for `c ≥ 1`,
`M[0][c] == 0` iff `Z_col(c)`. And `M[0][0] == 0` iff (original `M[0][0]` was 0) or (some
`M[0][c] == 0`, `c ≥ 1`) — i.e. iff `Z_row(0)`. Meanwhile `col0` was captured before any
writing and equals `Z_col(0)`. So all four facts are available and each is stored exactly once.
✓

*The apply pass* writes `M[r][c] = 0` for `r ≥ 0, c ≥ 1` exactly when `M[r][0] == 0 or M[0][c]
== 0`, i.e. exactly when `Z_row(r) or Z_col(c)` — for `c ≥ 1` and any `r`, including `r = 0`
(where `M[0][0] == 0 ⇔ Z_row(0)`). ✓ Column 0 is set to 0 for every `r` iff `col0 = Z_col(0)`;
and if `Z_row(r)` holds then `M[r][0]` was already set to 0 during marking and is never
restored. ✓

*No marker is read after being overwritten*: the interior apply loop writes only `c ≥ 1` and
reads `M[r][0]`, `M[0][c]` with `c ≥ 1`. It could in principle overwrite `M[0][c]` while later
rows still need it — which is precisely why the row loop runs **bottom-up**, so row 0 is
written last. ∎

### 6. Common mistakes, with counterexamples

**M1 — clearing row 0 / column 0 before applying the interior.**

```python
def setZeroes_reference(M):
    R, C = len(M), len(M[0])
    rows = {r for r in range(R) for c in range(C) if M[r][c] == 0}
    cols = {c for r in range(R) for c in range(C) if M[r][c] == 0}
    return [[0 if r in rows or c in cols else M[r][c] for c in range(C)] for r in range(R)]

def setZeroes_wrong_order(M):
    R, C = len(M), len(M[0])
    col0 = any(M[r][0] == 0 for r in range(R))
    for r in range(R):
        for c in range(1, C):
            if M[r][c] == 0:
                M[r][0] = 0; M[0][c] = 0
    if M[0][0] == 0:                       # BUG: destroys the column markers
        for c in range(C): M[0][c] = 0
    if col0:
        for r in range(R): M[r][0] = 0     # BUG: destroys the row markers
    for r in range(1, R):
        for c in range(1, C):
            if M[r][0] == 0 or M[0][c] == 0:
                M[r][c] = 0
    return M

bad = [[0, 1, 2], [3, 4, 5]]
assert setZeroes_wrong_order([row[:] for row in bad]) == [[0, 0, 0], [0, 0, 0]]
assert setZeroes_reference(bad) == [[0, 0, 0], [0, 4, 5]]
```

Input `[[0,1,2],[3,4,5]]` → **`[[0,0,0],[0,0,0]]`**, correct answer **`[[0,0,0],[0,4,5]]`**.
Trace: `M[0][0]` is 0 because the *input* had a zero there, meaning `Z_row(0)`. Clearing row 0
sets `M[0][1] = M[0][2] = 0`, which the interior loop then reads as "columns 1 and 2 contain a
zero" — they do not. The markers were consumed by the very write that destroyed them.

A second failing case found by random search: `[[1,1,0],[3,2,3]]` → wrong `[[0,0,0],[3,0,0]]`,
correct `[[0,0,0],[3,2,0]]`.

**M2 — forgetting the `col0` scalar and letting `M[0][0]` mean both things.** Cell (0,0) has
to answer two different questions: "does row 0 contain a zero?" and "does column 0 contain a
zero?". One cell, one bit, two questions — so one of them must move out to a scalar.

```python
def setZeroes_reference(M):
    R, C = len(M), len(M[0])
    rows = {r for r in range(R) for c in range(C) if M[r][c] == 0}
    cols = {c for r in range(R) for c in range(C) if M[r][c] == 0}
    return [[0 if r in rows or c in cols else M[r][c] for c in range(C)] for r in range(R)]

def setZeroes_no_flag(M):
    R, C = len(M), len(M[0])
    for r in range(R):
        for c in range(C):                          # BUG: reads column 0 as data too
            if M[r][c] == 0:
                M[r][0] = 0; M[0][c] = 0
    for r in range(R - 1, -1, -1):
        for c in range(C - 1, -1, -1):
            if M[r][0] == 0 or M[0][c] == 0:
                M[r][c] = 0
    return M

m = [[1, 0], [1, 1]]
assert setZeroes_no_flag([row[:] for row in m]) == [[0, 0], [0, 0]]
assert setZeroes_reference(m) == [[0, 0], [1, 0]]
```

`[[1,0],[1,1]]` → **`[[0,0],[0,0]]`**, correct **`[[0,0],[1,0]]`**. Trace it: `M[0][1] == 0`
sets `M[0][0] = 0` as the *row-0* marker. The apply pass then reads `M[0][0] == 0` as the
*column-0* marker and zeroes column 0, taking `M[1][0] = 1` with it. One shared cell, two
meanings, one wrong answer. (Sibling failures found by exhaustive search on 2×2 inputs:
`[[1,1],[0,1]]` → `[[0,0],[0,0]]` instead of `[[0,1],[0,0]]`.)

**M3 — using a sentinel value like `-1` or `None` instead of the border.** Tempting: "mark
cells to be zeroed with `None`, then sweep". It works only if the sentinel cannot appear in the
input — and LC 73 allows the full 32-bit range, so there is no safe sentinel. Saying this out
loud is worth points; silently assuming values are non-negative is how this fails on a hidden
test.

**M4 — the `wrong_in_place` cascade** from §b: `[[1,0],[1,1]]` → `[[0,0],[0,0]]`.

### 7. Interview variations

| Twist | What changes |
|---|---|
| O(R + C) space allowed | Two sets `rows`, `cols`. Simpler, and a completely reasonable first answer — offer it, then the O(1) version. |
| **set to a value that appears in the input** | The border trick still works (the border cells' final values are determined); a sentinel trick does not. |
| "if a cell is 0, set its row/col to 0, **but only for the original zeros**" | That is the problem as stated; the cascade bug (M4) is exactly the misreading. |
| LC 2352-style: mark rows/columns by some *predicate* | Same skeleton — the border stores the predicate result per row/column. |
| a **streaming** matrix (one row at a time, cannot revisit) | Impossible in one pass: a zero in the last row affects the first. Two passes minimum, or store the column flags (O(C)). Good "why is this lower-bounded" answer. |
| **LC 289** *Game of Life* | Looks like the same trick, is not — the summary is per-cell. → Pattern 4. |

### 8. Practice — no solutions

- **Entry:** 73 Set Matrix Zeroes · 566 Reshape the Matrix · 2482 Difference Between Ones and Zeros in Row and Column
- **Core:** 289 Game of Life · 1275 Find Winner on a Tic Tac Toe Game · 2352 Equal Row and Column Pairs
- **Stretch:** 2033 Minimum Operations to Make a Uni-Value Grid · 3242 Design Neighbor Sum Service · 419 Battleships in a Board *(the "no extra space, no modification" variant)*

---

## Pattern 4 — Two states in one cell (simultaneous in-place update)

### 1. Intuition, no code

Cellular-automaton updates are **simultaneous**: every cell's new value is a function of the
*old* values of its neighbours. Writing new values into the grid as you go breaks that — cells
processed later see a mixture of old and new.

The obvious fix is a second grid (O(R·C) space). The trick is to notice that the cell has room
for both: the old value needs 1 bit and the new value needs 1 bit, and an `int` has plenty.
Put the old state in **bit 0** and the new state in **bit 1**.

Then the two states coexist:

- **reading** a neighbour's *old* state is `board[r][c] & 1` — bit 1 is masked away, so it does
  not matter whether that neighbour has been processed yet;
- **writing** the *new* state is `board[r][c] |= 2` — it never disturbs bit 0;
- a final sweep of `board[r][c] >>= 1` promotes bit 1 to bit 0 and discards the old state.

The generalisation is worth naming, because it comes up beyond Game of Life: **when a value
must be updated in place but old values are still needed, widen the cell instead of copying the
grid.** With k old states and k new states you need `2k` values per cell, i.e. store
`old + k*new` and recover with `divmod`. Bits are just the k = 2 case.

### 2. Recognition — how to spot it in an unseen problem

Legal when:

- the update is **simultaneous** (a cell reads neighbours' pre-update values), **and**
- the cell's domain is small enough that the old and new values fit together in whatever the
  cell can hold (2 bits for booleans, or a small product for small alphabets), **and**
- the statement asks for in-place / O(1) extra space.

Cues: "in place", "all cells update simultaneously", "the next state", "you cannot update some
cells first and then use their updated values".

**Where it looks applicable and is not:** any update where the new value depends on new values
of neighbours (a sequential/chain update, e.g. "propagate a fire until it stops"). There the
update is *not* simultaneous, so the copy is not needed at all — a BFS in the original grid is
correct and simpler. Test: ask "if I process cells in a different order, do I get a different
answer?" If yes, it is simultaneous and you need this trick; if the answer is order-independent
by construction (a fixed point), you probably want BFS.

### 3. Minimal template, derived from the invariant

**Invariant:** at every moment during the update sweep, for every cell,
`board[r][c] & 1` is the **original** state and `(board[r][c] >> 1) & 1` is the **new** state
(0 if not yet decided). Nothing ever clears bit 0, and nothing ever reads a cell without
masking.

Every line follows:

```python
DIRS8 = tuple((dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0))

def step(board, next_state):
    """next_state(alive: int, live_neighbours: int) -> 0/1"""
    R, C = len(board), len(board[0])
    for r in range(R):
        for c in range(C):
            live = sum(board[r + dr][c + dc] & 1          # & 1 -> always the OLD state
                       for dr, dc in DIRS8
                       if 0 <= r + dr < R and 0 <= c + dc < C)
            if next_state(board[r][c] & 1, live):
                board[r][c] |= 2                          # |= 2 -> never touches bit 0
    for r in range(R):
        for c in range(C):
            board[r][c] >>= 1                             # promote, discard the old
    return board

alive_rule = lambda alive, live: (live in (2, 3)) if alive else (live == 3)
assert step([[0, 1, 0], [0, 1, 0], [0, 1, 0]], alive_rule) == [[0, 0, 0], [1, 1, 1], [0, 0, 0]]
```

- `& 1` on **every** read, including the cell's own state.
- `|= 2` (not `= 2`, not `+= 2`) so that repeated marking is idempotent and bit 0 survives.
- The promotion sweep is separate; doing it inline would destroy old states other cells still
  need.

### 4. Worked example — LC 289 *Game of Life*

**a. Problem.** An `R × C` board of `0`/`1`. Compute the next state, where each cell's fate
depends on its 8 neighbours: a live cell with fewer than 2 or more than 3 live neighbours
dies; a live cell with 2 or 3 lives; a dead cell with exactly 3 live neighbours becomes live.
**All cells update simultaneously.** Constraints: `1 <= R, C <= 25`, `board[i][j]` is 0 or 1.
Follow-up: solve it **in place**; and: the board is infinite — what problems could that cause?

**Thought process — what actually goes through your head, in order:**

1. *"All cells update simultaneously."* That single word is the problem. Everything else — the
   three rules, the 8 neighbours — is a lookup table I can transcribe. The follow-up asks for
   in-place, which means "simultaneously" and "one array" have to coexist.
2. *First idea: just write the new value into the cell.* It reads well and it is completely
   wrong: the blinker `[[0,1,0],[0,1,0],[0,1,0]]` becomes **all zeros** instead of a horizontal
   bar, because killing `(0,1)` early starves `(1,1)`, which starves `(2,1)`, and the damage
   cascades down the scan order. **Killed by a three-cell test case.**
3. *Second idea: sentinel values* — mark "was live, now dead" as `-1` and "was dead, now live"
   as `2`. This works, and I have seen it in solutions. My objection is that reads then need
   `abs(v) == 1` in one place and `v <= 0` in another; that is two rules and four cases, and I
   will get one of them backwards under time pressure.
4. *The unlock:* the cell is an `int` and the problem only uses two of its values. The old state
   needs one bit and the new state needs one bit — **there is room for both in the same cell.**
   Put old in bit 0 and new in bit 1: then there is exactly **one** read rule (`& 1`) and
   exactly **one** write rule (`|= 2`), and neither can disturb the other. The cue that triggers
   it: *"simultaneous update + in place + a tiny value domain" → widen the cell instead of
   copying the grid.* And it generalises: `k` states become `old + k*new` with `divmod`.

**b. Brute force.** Build `out = [[0]*C for _ in range(R)]`, compute each cell from `board`,
then `board[:] = out`. **Time O(R·C)** — 8 neighbour reads per cell is a constant.
**Space O(R·C)** — the second board, which the follow-up forbids.

**c. The key observation.** The cell holds an `int`, and the problem only uses two of its
values. There is room for a second bit. The old and new states do not have to live in
different *arrays*; they only have to live in different *bits*.

**d. Derivation.** Encode `value = old + 2*new`. Reads become `value & 1` (old) and the write
becomes `value |= 2`. Because the encoding never disturbs bit 0, cells processed early and
cells processed late are indistinguishable to a reader that masks — which restores
simultaneity. One final `>>= 1` per cell converts to the required output format.

**e. Dry run** on the blinker, `board = [[0,1,0],[0,1,0],[0,1,0]]` — a vertical bar that must
become a horizontal one. Cell by cell in scan order, with the stored integer shown:

| cell | old (`v&1`) | live nbrs (all `&1`) | rule | write | board after |
|---|---|---|---|---|---|
| (0,0) | 0 | (0,1)=1,(1,0)=0,(1,1)=1 → 2 | dead, 2 ≠ 3 | — | `[[0,1,0],[0,1,0],[0,1,0]]` |
| (0,1) | 1 | (0,0)=0,(0,2)=0,(1,0)=0,(1,1)=1,(1,2)=0 → 1 | live, 1 < 2 → dies | — | unchanged |
| (0,2) | 0 | 2 | dead | — | unchanged |
| (1,0) | 0 | (0,0)=0,(0,1)=1,(1,1)=1,(2,0)=0,(2,1)=1 → 3 | dead, **3 → live** | `\|= 2` | `board[1][0] = 2` |
| (1,1) | 1 | (0,0..2)=1,(1,0)= **2&1=0**,(1,2)=0,(2,*)=1 → 2 | live, 2 → lives | `\|= 2` | `board[1][1] = 3` |
| (1,2) | 0 | 3 | dead → live | `\|= 2` | `board[1][2] = 2` |
| (2,0) | 0 | (1,0)= **2&1=0**,(1,1)= **3&1=1**,(2,1)=1 → 2 | dead | — | |
| (2,1) | 1 | 1 | dies | — | |
| (2,2) | 0 | 2 | dead | — | |

Row `[2, 3, 2]` then `>>= 1` gives `[1, 1, 1]`; rows 0 and 2 are all `0`. Answer
`[[0,0,0],[1,1,1],[0,0,0]]` — the blinker rotated. The two bold entries are the point: cells
(1,0) and (1,1) had already been written when (2,0) and (1,1) read them, and the `& 1` made
that invisible.

**f. Code.**

```python
DIRS8 = tuple((dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0))

def gameOfLife(board):
    """LC 289 — in place, O(1) extra space. bit 0 = old state, bit 1 = new state."""
    R, C = len(board), len(board[0])
    for r in range(R):
        for c in range(C):
            live = sum(board[r + dr][c + dc] & 1
                       for dr, dc in DIRS8
                       if 0 <= r + dr < R and 0 <= c + dc < C)
            if board[r][c] & 1:
                if live in (2, 3):
                    board[r][c] |= 2
            elif live == 3:
                board[r][c] |= 2
    for r in range(R):
        for c in range(C):
            board[r][c] >>= 1
    return board

def gameOfLife_reference(b):
    R, C = len(b), len(b[0])
    out = [[0] * C for _ in range(R)]
    for r in range(R):
        for c in range(C):
            live = sum(b[r + dr][c + dc] for dr, dc in DIRS8
                       if 0 <= r + dr < R and 0 <= c + dc < C)
            out[r][c] = 1 if (live in (2, 3) if b[r][c] else live == 3) else 0
    return out

import random
random.seed(3)
for _ in range(3000):
    R, C = random.randint(1, 5), random.randint(1, 5)
    B = [[random.randint(0, 1) for _ in range(C)] for _ in range(R)]
    assert gameOfLife([row[:] for row in B]) == gameOfLife_reference(B), B
assert gameOfLife([[0, 1, 0], [0, 0, 1], [1, 1, 1], [0, 0, 0]]) == \
       [[0, 0, 0], [1, 0, 1], [0, 1, 1], [0, 1, 0]]
assert gameOfLife([[1, 1], [1, 0]]) == [[1, 1], [1, 1]]
print("LC 289 ok")
```

**g. Complexity.** **Time O(R·C)** — each cell does at most 8 neighbour reads (a constant) plus
one write, and the promotion sweep is another R·C constant-time writes. **Space O(1)** — no
array is allocated; the extra bit lives inside cells that were already there.

### 5. Correctness / invariant proof

Define `old(r,c)` as the input value and `new(r,c)` as the required output.

**Claim (loop invariant).** Before processing cell `p` in scan order, every cell `q` satisfies
`board[q] & 1 == old(q)`, and `(board[q] >> 1) & 1 == new(q)` for `q` already processed, `0`
for `q` not yet processed.

*Base:* initially all values are 0 or 1, so bit 0 is `old` and bit 1 is 0. ✓

*Step:* processing `p` reads only `board[q] & 1` for the 8 neighbours, which by the invariant is
`old(q)` regardless of whether `q` was processed. So `live` is the true count of live *old*
neighbours, and the rule applied to `(old(p), live)` yields `new(p)`. The write `|= 2` sets bit
1 to `new(p)` (or leaves it 0, which is `new(p)` when the rule says dead) and provably does not
change bit 0. ✓

*After the sweep:* every cell has bit 1 = `new`, and `>>= 1` makes the value exactly `new`. ∎

The proof turns entirely on "reads mask, writes OR". Break either and it collapses.

### 6. Common mistakes, with counterexamples

**M1 — reading a neighbour without `& 1`.**

```python
DIRS8 = tuple((dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0))

def gameOfLife_reference(b):
    R, C = len(b), len(b[0])
    return [[1 if ((sum(b[r + dr][c + dc] for dr, dc in DIRS8
                        if 0 <= r + dr < R and 0 <= c + dc < C) in (2, 3)) if b[r][c] else
                   (sum(b[r + dr][c + dc] for dr, dc in DIRS8
                        if 0 <= r + dr < R and 0 <= c + dc < C) == 3)) else 0
             for c in range(C)] for r in range(R)]

def gol_no_mask(board):
    R, C = len(board), len(board[0])
    for r in range(R):
        for c in range(C):
            live = sum(board[r + dr][c + dc]                 # BUG: no & 1
                       for dr, dc in DIRS8
                       if 0 <= r + dr < R and 0 <= c + dc < C)
            if board[r][c] & 1:
                if live in (2, 3): board[r][c] |= 2
            elif live == 3: board[r][c] |= 2
    for r in range(R):
        for c in range(C): board[r][c] >>= 1
    return board

b = [[0, 1, 0], [0, 1, 0], [0, 1, 0]]
assert gol_no_mask([row[:] for row in b]) == [[0, 0, 0], [1, 0, 1], [0, 0, 0]]
assert gameOfLife_reference(b) == [[0, 0, 0], [1, 1, 1], [0, 0, 0]]
```

Blinker `[[0,1,0],[0,1,0],[0,1,0]]` → **`[[0,0,0],[1,0,1],[0,0,0]]`**, correct
**`[[0,0,0],[1,1,1],[0,0,0]]`**. The centre cell (1,1) is read *after* (1,0) has been marked, so
(1,0) contributes `2` to the neighbour count instead of `0`: the count comes out as 4 instead
of 2, and a live cell with 4 neighbours dies. One un-masked read, one hole in the middle of the
answer.

**M2 — writing the new state directly into the cell (no encoding).**

```python
DIRS8 = tuple((dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0))

def gol_naive_inplace(board):
    R, C = len(board), len(board[0])
    for r in range(R):
        for c in range(C):
            live = sum(board[r + dr][c + dc] for dr, dc in DIRS8
                       if 0 <= r + dr < R and 0 <= c + dc < C)
            board[r][c] = 1 if (live in (2, 3) if board[r][c] else live == 3) else 0
    return board

b = [[0, 1, 0], [0, 1, 0], [0, 1, 0]]
assert gol_naive_inplace([row[:] for row in b]) == [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
```

Same blinker → **`[[0,0,0],[0,0,0],[0,0,0]]`**, correct **`[[0,0,0],[1,1,1],[0,0,0]]`**. The
whole pattern is annihilated: killing (0,1) first starves (1,1), killing (1,1) starves (2,1),
and the damage cascades down the scan order. Total extinction is the classic symptom of a
non-simultaneous update.

**M3 — `board[r][c] = 2` instead of `|= 2`.** Destroys bit 0, so later neighbours read `2 & 1
== 0` — the cell appears dead. Same failure family as M1, harder to spot because the mask is
present.

**M4 — promoting inline** (`board[r][c] >>= 1` at the end of the inner loop). Then bit 0 is
overwritten with the new state immediately, and the very next cell reads a new value as old.
Blinker again dies.

**M5 — using `-1` / `2` as "was live, now dead" sentinels without a plan for both directions.**
The two-sentinel scheme (`1 → -1` for "live→dead", `0 → 2` for "dead→live") also works, and is
equally valid — but then reads must be `abs(v) == 1` and `v <= 0`-style tests, which is more
cases to get wrong. The bit version has exactly one read rule and one write rule.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **k generations** | Wrap the whole update in a loop. Cost O(k·R·C). Nothing else changes. |
| **the board is infinite** (LC 289 follow-up 2) | You cannot allocate. Represent only the live cells as a `set` of `(r,c)`; each generation, `Counter` the neighbours of live cells, and apply the rules to the keys of that counter plus the live set. O(live cells × 8) per generation. This is the answer they are looking for; say the phrase "sparse representation". |
| **more than 2 states** (e.g. Brian's Brain, 3 states) | Store `old + k*new` with `k` = number of states; read `v % k`, write `v += k*new`, finish with `v //= k`. Bits are the k = 2 special case. |
| toroidal (wrap-around) board | The bounds test becomes `board[(r+dr) % R][(c+dc) % C]` and the trick is unchanged. |
| **you may not modify the input at all** | Then O(R·C) space is unavoidable for the output — but you can still do it with **two rows** of history if you only need to stream the output row by row: O(C) space. |
| LC 2373 *Largest Local Values in a Matrix* | Same 3×3 stencil, no simultaneity issue (the output is a different, smaller matrix). Do not import this trick where it is not needed. |

The sparse infinite version, since it is the follow-up that actually gets asked:

```python
from collections import Counter

DIRS8 = tuple((dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0))

def life_sparse(live, generations=1):
    """live: set of (r, c). Works on an unbounded board."""
    live = set(live)
    for _ in range(generations):
        counts = Counter((r + dr, c + dc) for r, c in live for dr, dc in DIRS8)
        live = {cell for cell, n in counts.items()
                if n == 3 or (n == 2 and cell in live)}
    return live

blinker = {(0, 1), (1, 1), (2, 1)}
assert life_sparse(blinker) == {(1, 0), (1, 1), (1, 2)}
assert life_sparse(blinker, 2) == blinker                 # period 2
block = {(0, 0), (0, 1), (1, 0), (1, 1)}
assert life_sparse(block, 5) == block                     # still life
glider = {(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)}
assert life_sparse(glider, 4) == {(r + 1, c + 1) for r, c in glider}   # moves (1,1) per 4 gens
print("sparse life ok")
```

Time O(L) per generation where L is the number of live cells (each contributes 8 counter
increments); space O(L). Independent of the board size — which is the whole point.

### 8. Practice — no solutions

- **Entry:** 289 Game of Life · 2373 Largest Local Values in a Matrix · 861 Score After Flipping Matrix
- **Core:** 073 Set Matrix Zeroes *(the sibling trick)* · 1706 Where Will the Ball Fall · 999 Available Captures for Rook
- **Stretch:** 803 Bricks Falling When Hit · 1041 Robot Bounded In Circle · 782 Transform to Chessboard

---

## Pattern 5 — The staircase walk on a doubly-sorted matrix

### 1. Intuition, no code

You are given a matrix sorted **left-to-right in every row** and **top-to-bottom in every
column**. That is *not* a fully sorted sequence — `M[0][C-1]` and `M[1][0]` are unrelated —
so you cannot binary search the flattened array.

But there is still structure. Pick a cell and ask what its value tells you. If you stand in
the **middle**, `M[r][c] > target` rules out the entire bottom-right quadrant and
`M[r][c] < target` rules out the entire top-left quadrant; both leave two ambiguous quadrants,
so a middle cell gives you a 1/4 elimination and two recursive calls. That is the divide and
conquer solution — O((R·C)^0.79), real but fiddly.

Now stand at the **top-right corner**. Everything to the left of it in its row is ≤ it;
everything below it in its column is ≥ it. So a mismatch is *decisive*:

- too big → nothing in this **column** (at or below the current row) can be the target →
  delete the column;
- too small → nothing in this **row** (at or left of the current column) can be the target →
  delete the row.

Every comparison removes an entire row or an entire column, so at most `R + C` comparisons.
That is the staircase: you walk left and down, never back.

The general principle worth carrying away: **start where the two orderings disagree.** At the
top-right, moving left decreases and moving down increases. Those opposite senses are what
turn a comparison into a decision.

### 2. Recognition — how to spot it in an unseen problem

Legal when the matrix is **monotone in both axes** in the *same* direction (both non-decreasing,
or both non-increasing), and the query is a membership / threshold question.

Cues: "each row is sorted in ascending order from left to right", "each column is sorted in
ascending order from top to bottom", "sorted matrix", "count elements ≤ x".

**Where it looks applicable and is not:**

- **LC 74** *Search a 2D Matrix* — rows sorted, and the first element of each row is greater
  than the last of the previous row. That is a *fully sorted sequence in disguise*: flatten and
  binary search in O(log(R·C)), which beats O(R+C). Using the staircase there is correct but
  slower, and an interviewer will notice.
- **LC 378** *Kth Smallest Element in a Sorted Matrix* — same matrix shape, but the question is
  order-statistic, not membership. The staircase does not rank. Binary search on the *value*,
  using a staircase **count** as the predicate, is the right composition — the staircase becomes
  a subroutine, not the algorithm.
- A matrix sorted by rows only (no column guarantee) — the elimination step is invalid; you can
  only binary search each row, O(R·log C).

### 3. Minimal template, derived from the invariant

**Invariant:** the target, if present, lies inside the rectangle `[r..R-1] × [0..c]`. Initially
that is the whole matrix (`r = 0`, `c = C-1`).

Why the corner `(r, c)` of that rectangle is the right probe: it is the rectangle's **top-right**
cell, so within the rectangle it is the maximum of its column and the minimum of its row.

- If `M[r][c] > target`: every cell of column `c` inside the rectangle is at rows `≥ r`, hence
  `≥ M[r][c] > target`. Column `c` is empty of the target → `c -= 1` restores the invariant.
- If `M[r][c] < target`: every cell of row `r` inside the rectangle is at columns `≤ c`, hence
  `≤ M[r][c] < target`. Row `r` is empty of the target → `r += 1`.
- If equal, done.

```python
def searchMatrix(M, target):
    if not M or not M[0]:
        return False
    R, C = len(M), len(M[0])
    r, c = 0, C - 1                      # top-right of the candidate rectangle
    while r < R and c >= 0:              # loop while the rectangle is non-empty
        v = M[r][c]
        if v == target:
            return True
        if v > target:
            c -= 1                       # drop a column
        else:
            r += 1                       # drop a row
    return False

assert searchMatrix([[1, 4, 7], [2, 5, 8], [3, 6, 9]], 5) is True
assert searchMatrix([[1, 4, 7], [2, 5, 8], [3, 6, 9]], 0) is False
```

The loop condition `r < R and c >= 0` is exactly "the rectangle `[r..R-1] × [0..c]` is
non-empty". No other condition is defensible.

### 4. Worked example — LC 240 *Search a 2D Matrix II*

**a. Problem.** Write an efficient algorithm that searches for `target` in an `R × C` matrix
where integers in each row are sorted **ascending left to right** and integers in each column
are sorted **ascending top to bottom**. Constraints: `1 <= R, C <= 300`,
`-10⁹ <= M[i][j] <= 10⁹`.

**Thought process — what actually goes through your head, in order:**

1. *"Rows sorted **and** columns sorted."* I immediately check what that does **not** say: it
   does not say row `i+1` starts after row `i` ends. So the flattened array is not sorted, and
   the LC 74 trick is illegal here. `[[1,4],[2,5]]` flattens to `1,4,2,5` — that is the example
   I keep in my head to stop myself.
2. *First idea: binary search each row.* O(R·log C), correct, and it throws away the column
   ordering entirely — which is a smell. If a problem gives me two guarantees and my algorithm
   uses one, I have usually not found the intended solution. **Rejected as "leaves information
   on the table".**
3. *Second idea: divide and conquer from the middle.* Probe the centre; `>` kills the
   bottom-right quadrant, `<` kills the top-left. That is real progress but it leaves **two**
   ambiguous quadrants, so it recurses twice and lands at O((R·C)^0.79). Fiddly to write, hard
   to justify quickly.
4. *The unlock — asking "where is a probe most informative?"* At the middle, a comparison kills
   a quarter and leaves two live branches. At the top-left, both moves increase, so a "too
   small" result tells me nothing about *which* way to go — no elimination at all. At the
   **top-right**, moving left strictly decreases and moving down strictly increases: the two
   directions disagree, so every comparison eliminates an entire row or an entire column and
   there is only one branch. The cue, generalised: **start where the two orderings have opposite
   sign.** The loop then writes itself from the invariant "the target lives in the rectangle
   `[r..R-1] × [0..c]`".

**b. Brute force.** Scan every cell: **O(R·C)**, one comparison per cell. Slightly better:
binary search each row, **O(R·log C)** — this uses the row order but throws away the column
order entirely.

**c. The key observation.** The two sort orders let a *single* comparison delete a whole line,
but only if you probe from a position where the two directions have opposite effect. The
corners: top-left (both directions increase), bottom-right (both decrease), top-right
(left decreases, down increases), bottom-left (right increases, up decreases). Only the
**anti-diagonal** corners are usable.

Concretely, why top-left fails: at `M[0][0]`, if the value is **less** than the target, the
target could be to the right *or* below — no elimination. The only informative case is
"greater", which eliminates everything at once and only ever happens once. So the top-left
corner gives you a decision procedure with no progress guarantee.

**d. Derivation.** Take the invariant "target ∈ `[r..R-1] × [0..c]`" and probe the corner. The
two branches each delete one line, as derived in §3. At most `R + C` iterations because `r`
only increases (≤ R times) and `c` only decreases (≤ C times).

**e. Dry run.** `M = [[1,4,7,11],[2,5,8,12],[3,6,9,16],[10,13,14,17]]`, `target = 9`:

| step | (r, c) | `M[r][c]` | vs 9 | action | remaining rectangle |
|---|---|---|---|---|---|
| 0 | (0, 3) | 11 | > | `c → 2` | rows 0–3, cols 0–2 |
| 1 | (0, 2) | 7 | < | `r → 1` | rows 1–3, cols 0–2 |
| 2 | (1, 2) | 8 | < | `r → 2` | rows 2–3, cols 0–2 |
| 3 | (2, 2) | 9 | = | **found** | |

And a miss, `target = 15`:

| step | (r, c) | `M[r][c]` | vs 15 | action |
|---|---|---|---|---|
| 0 | (0,3) | 11 | < | `r → 1` |
| 1 | (1,3) | 12 | < | `r → 2` |
| 2 | (2,3) | 16 | > | `c → 2` |
| 3 | (2,2) | 9 | < | `r → 3` |
| 4 | (3,2) | 14 | < | `r → 4` → `r == R`, loop ends → `False` |

Five comparisons for a 4×4; the bound `R + C = 8` is respected.

**f. Code.**

```python
def searchMatrix(matrix, target):
    """LC 240 — staircase from the top-right."""
    if not matrix or not matrix[0]:
        return False
    R, C = len(matrix), len(matrix[0])
    r, c = 0, C - 1
    while r < R and c >= 0:
        v = matrix[r][c]
        if v == target:
            return True
        if v > target:
            c -= 1
        else:
            r += 1
    return False

def searchMatrix_from_bottom_left(matrix, target):
    """The mirror-image corner — equally valid."""
    R, C = len(matrix), len(matrix[0])
    r, c = R - 1, 0
    while r >= 0 and c < C:
        v = matrix[r][c]
        if v == target:
            return True
        if v > target:
            r -= 1
        else:
            c += 1
    return False

import random
random.seed(4)
def random_sorted_matrix(R, C, hi=20):
    """Build a doubly-sorted matrix: sort rows, then sort each column."""
    M = [sorted(random.randrange(hi) for _ in range(C)) for _ in range(R)]
    for c in range(C):
        col = sorted(M[r][c] for r in range(R))
        for r in range(R):
            M[r][c] = col[r]
    return M

for _ in range(2000):
    R, C = random.randint(1, 6), random.randint(1, 6)
    M = random_sorted_matrix(R, C)
    assert all(M[r][c] <= M[r][c + 1] for r in range(R) for c in range(C - 1))
    assert all(M[r][c] <= M[r + 1][c] for r in range(R - 1) for c in range(C))
    present = {v for row in M for v in row}
    for t in range(-1, 22):
        assert searchMatrix(M, t) == (t in present)
        assert searchMatrix_from_bottom_left(M, t) == (t in present)
print("LC 240 ok")
```

(The matrix builder is worth noting: sorting rows and *then* sorting each column leaves the
rows sorted. That is a small lemma — column-sorting is a sequence of transpositions between
rows that preserves row order — and it gives you a free random-matrix generator for testing.)

**g. Complexity.** **Time O(R + C)** — `r` never decreases and `c` never increases, and each
iteration changes exactly one of them by 1, so the number of iterations is at most
`R + C - 1`. **Space O(1)** — two indices.

Note that O(R + C) is **not** the same as O(log(R·C)); for a 300×300 matrix it is ~600 steps
versus ~17. That gap is the price of the weaker sortedness guarantee, and for a *square* matrix
it is unavoidable — an adversary can force Ω(R) probes on an R×R doubly-sorted matrix. It is
**not** optimal for lopsided shapes: on a 1×C matrix the staircase takes C steps where binary
search takes log C. The known tight bound for `R ≤ C` is Θ(R·log(2C/R)), achieved by a
divide-and-conquer refinement; the staircase matches it only when R and C are comparable. Worth
one sentence in an interview, not worth implementing.

### 5. Correctness / invariant proof

**Invariant I:** if `target` occurs anywhere in `M`, it occurs in the rectangle
`[r..R-1] × [0..c]`.

*Initially* `r = 0, c = C-1` and the rectangle is the whole matrix. ✓

*Preservation, case `M[r][c] > target`.* Take any cell `(i, c)` with `i ≥ r` in the rectangle's
column `c`. Column monotonicity gives `M[i][c] ≥ M[r][c] > target`, so no occurrence lies in
column `c` within the rectangle. Removing column `c` (i.e. `c -= 1`) therefore preserves I. ✓

*Preservation, case `M[r][c] < target`.* Take any `(r, j)` with `j ≤ c`. Row monotonicity gives
`M[r][j] ≤ M[r][c] < target`, so no occurrence lies in row `r` within the rectangle. `r += 1`
preserves I. ✓

*Termination and completeness.* Each iteration strictly increases `r` or strictly decreases
`c`, so after at most `R + C - 1` iterations the rectangle is empty. If the loop exits, the
rectangle is empty, and by I the target is absent — so returning `False` is correct. If the
loop returns `True`, it read `M[r][c] == target`, so the target is present. ∎

The proof needs **both** monotonicity directions, one per case. A matrix sorted only by rows
breaks the first case; sorted only by columns breaks the second.

### 6. Common mistakes, with counterexamples

**M1 — starting at the top-left.**

```python
def searchMatrix(M, target):
    R, C = len(M), len(M[0])
    r, c = 0, C - 1
    while r < R and c >= 0:
        if M[r][c] == target: return True
        if M[r][c] > target: c -= 1
        else: r += 1
    return False

def search_from_top_left(M, target):
    R, C = len(M), len(M[0])
    r = c = 0
    while r < R and c < C:
        v = M[r][c]
        if v == target: return True
        if v < target: c += 1       # or r += 1 — there is no principled choice
        else: return False
    return False

M = [[1, 4], [2, 5]]
assert search_from_top_left(M, 2) is False      # 2 IS in the matrix
assert searchMatrix(M, 2) is True
```

`M = [[1,4],[2,5]]`, `target = 2` → **`False`**; correct **`True`**. From `(0,0)` the value 1 is
less than 2, so the code moves right to 4, which is greater, and gives up — but 2 was *below*.
The top-left corner cannot distinguish "go right" from "go down", which is the whole content of
"start where the orderings disagree".

**M2 — treating the matrix as fully sorted and binary searching the flattened index.**

```python
def searchMatrix(M, target):
    R, C = len(M), len(M[0])
    r, c = 0, C - 1
    while r < R and c >= 0:
        if M[r][c] == target: return True
        if M[r][c] > target: c -= 1
        else: r += 1
    return False

def flat_binary_search(M, target):
    R, C = len(M), len(M[0])
    lo, hi = 0, R * C - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        r, c = divmod(mid, C)
        v = M[r][c]
        if v == target: return True
        if v < target: lo = mid + 1
        else: hi = mid - 1
    return False

M = [[1, 4], [2, 5]]
assert flat_binary_search(M, 2) is False        # wrong
assert searchMatrix(M, 2) is True
```

Same matrix, same wrong answer. The flattened order is `1, 4, 2, 5` — not sorted. This is the
correct algorithm for **LC 74** and the wrong one for LC 240, and the two problems differ by a
single sentence in the statement ("the first integer of each row is greater than the last
integer of the previous row"). **Read that sentence.**

**M3 — `while r < R and c > 0`.** Off by one on the column: the target in column 0 is never
compared. `[[1,2],[3,4]]`, `target = 3` → misses. The invariant says "rectangle non-empty",
which is `c >= 0`.

**M4 — assuming the answer is unique / returning an index.** Duplicates are allowed in LC 240.
The staircase returns the *first* occurrence it happens to hit, which is not necessarily the
top-most or left-most. If asked for a specific one, say so and adapt (e.g. after finding a hit,
walk up/left while the value is unchanged).

### 7. Interview variations

| Twist | What changes |
|---|---|
| **LC 74** — rows concatenate into one sorted sequence | Flatten + binary search: **O(log(R·C))**. Strictly better; use it when the extra guarantee is given. |
| **count** how many entries are ≤ x | Same walk, but instead of returning on a hit, accumulate: from the bottom-left, `c` steps right add `r+1` cells each. O(R + C). |
| **LC 378** k-th smallest | Binary search on the *value* in `[M[0][0], M[R-1][C-1]]`, using the counting variant as the predicate: O((R+C)·log(max−min)). Or a k-way merge with a heap: O(k·log R). |
| **LC 1428** *Leftmost Column with at Least a One* (rows sorted 0…0 1…1) | Exactly the staircase, from the top-right: move left while you see a 1, down while you see a 0. O(R + C) queries — and the problem is *stated* with a query budget, which is the giveaway. |
| doubly sorted **descending** | Start at the bottom-right (or top-left) — again the corner where the directions disagree. Re-derive rather than memorise. |
| find the **position**, not just presence | Return `(r, c)` at the hit; nothing else changes. |
| the matrix is **huge / remote** (each read is an API call) | O(R + C) reads is the selling point. Say the read count explicitly. |

The counting variant, since it is the bridge to LC 378:

```python
def count_le(M, x):
    """Number of entries <= x in a doubly-sorted matrix. O(R + C)."""
    R, C = len(M), len(M[0])
    r, c, total = R - 1, 0, 0
    while r >= 0 and c < C:
        if M[r][c] <= x:
            total += r + 1        # rows 0..r of column c are all <= M[r][c] <= x
            c += 1
        else:
            r -= 1
    return total

import random
random.seed(5)

def random_sorted_matrix(R, C, hi=20):
    M = [sorted(random.randrange(hi) for _ in range(C)) for _ in range(R)]
    for c in range(C):
        col = sorted(M[r][c] for r in range(R))
        for r in range(R):
            M[r][c] = col[r]
    return M

for _ in range(1000):
    R, C = random.randint(1, 6), random.randint(1, 6)
    M = random_sorted_matrix(R, C)
    for x in range(-1, 22):
        assert count_le(M, x) == sum(v <= x for row in M for v in row), (M, x)
print("count_le ok")
```

### 8. Practice — no solutions

- **Entry:** 74 Search a 2D Matrix · 1351 Count Negative Numbers in a Sorted Matrix
- **Core:** 240 Search a 2D Matrix II · 1428 Leftmost Column with at Least a One · 378 Kth Smallest Element in a Sorted Matrix
- **Stretch:** 668 Kth Smallest Number in Multiplication Table · 719 Find K-th Smallest Pair Distance · 1918 Kth Smallest Subarray Sum
---

## Pattern 6 — 2-D prefix sums and inclusion–exclusion

### 1. Intuition, no code

In one dimension, `P[i] = a[0] + … + a[i-1]` turns any range sum into one subtraction. In two
dimensions the same idea works, but "everything before me" is now a **rectangle anchored at the
origin**: `P[r][c] = sum of all cells strictly above row r and strictly left of column c`.

The build step is where the geometry shows up. To extend the corner rectangle by one cell you
add the rectangle above, add the rectangle to the left — and now the overlap (the rectangle
above-and-left) has been counted twice, so subtract it once. That is inclusion–exclusion, and
it is the *same* argument for the query.

```
        c1        c2                 The rectangle [r1..r2] x [c1..c2] is
    ┌────┬─────────┬──                  P(r2+1,c2+1)          -- everything up to its far corner
 r1 │ A  │    B    │                  - P(r1,  c2+1)          -- strip B above it
    ├────┼─────────┼──                 - P(r2+1,c1  )         -- strip C to its left
    │ C  │  target │                  + P(r1,  c1  )          -- A was removed twice, add it back
 r2 ├────┴─────────┴──
```

That "+A" term is the whole pattern. Everything else in this section is bookkeeping.

The **one extra row and column of zeros** (`P` is `(R+1) × (C+1)`) is not cosmetic: without it,
`P[r1-1]` is a special case when `r1 == 0`, and in Python `P[-1]` silently reads the last row.
Padding turns four `if`s into zero.

### 2. Recognition — how to spot it in an unseen problem

Legal when:

- the grid is **static** between queries (no updates), and
- the aggregate is **invertible**: sum, count, XOR (its own inverse), product of non-zeros. Max
  and min are **not** invertible — you cannot subtract a max — so a prefix-max table does not
  exist. That needs a sparse table / 2-D RMQ instead.

Cues: "return the sum of the elements inside the rectangle defined by (r1,c1) and (r2,c2)",
"multiple calls", "`sumRegion` will be called 10⁴ times", "count submatrices with …".

**Where it looks applicable and is not:**
- **LC 308** *Range Sum Query 2D — Mutable*. Updates break the prefix table (one update costs
  O(R·C) to rebuild). That is a 2-D Fenwick tree / segment tree → file **28**.
- Any "maximum in the rectangle" query. Max has no inverse; inclusion–exclusion fails
  immediately. Concretely, for `[[1,5],[9,2]]`, "prefix max" gives `9` for the whole grid and
  `9` for the top-left 1×1 union… the formula has nothing to subtract.
- **Range *update*, single read** is the mirror problem, and the prefix table goes the other
  way: build a **difference** array, then prefix-sum it once at the end (see §7).

### 3. Minimal template, derived from the invariant

**Invariant:** `P[r][c] == sum(M[i][j] for i < r for j < c)` — the sum of the `r × c` rectangle
anchored at the top-left, for all `0 <= r <= R`, `0 <= c <= C`. Note `P[0][*] == P[*][0] == 0`
by definition, which is exactly the padding.

*Build.* The `(r+1) × (c+1)` corner rectangle is the union of: the `r × (c+1)` rectangle above,
the `(r+1) × c` rectangle to the left, and the single cell `(r,c)`. The first two overlap in the
`r × c` rectangle. Therefore

```
    P[r+1][c+1] = M[r][c] + P[r][c+1] + P[r+1][c] - P[r][c]
```

*Query.* The rectangle `[r1..r2] × [c1..c2]` equals (corner rectangle to `(r2+1, c2+1)`) minus
(the strip above, corner rectangle to `(r1, c2+1)`) minus (the strip to the left, corner
rectangle to `(r2+1, c1)`) plus (their overlap, corner rectangle to `(r1, c1)`, removed twice):

```
    sum = P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]
```

```python
def build_prefix(M):
    R, C = len(M), len(M[0])
    P = [[0] * (C + 1) for _ in range(R + 1)]        # the pad row/col is the base case
    for r in range(R):
        for c in range(C):
            P[r + 1][c + 1] = M[r][c] + P[r][c + 1] + P[r + 1][c] - P[r][c]
    return P

def rect_sum(P, r1, c1, r2, c2):                     # inclusive corners
    return P[r2 + 1][c2 + 1] - P[r1][c2 + 1] - P[r2 + 1][c1] + P[r1][c1]

M = [[3, 0, 1], [5, 6, 3], [1, 2, 0]]
P = build_prefix(M)
assert rect_sum(P, 0, 0, 2, 2) == sum(v for row in M for v in row) == 21
assert rect_sum(P, 1, 1, 2, 2) == 6 + 3 + 2 + 0 == 11
assert rect_sum(P, 1, 1, 1, 1) == 6
```

The `+1` offsets are all forced by the invariant: `P` is indexed by *counts*, not positions, so
the cell `(r, c)` is written at `P[r+1][c+1]` and an inclusive right/bottom edge at `r2`
becomes an exclusive count `r2+1`.

### 4. Worked example — LC 304 *Range Sum Query 2D — Immutable*

**a. Problem.** Implement `NumMatrix(matrix)` and `sumRegion(row1, col1, row2, col2)` returning
the sum of the inclusive rectangle. Constraints: `1 <= R, C <= 200`,
`-10⁵ <= matrix[i][j] <= 10⁵`, `0 <= row1 <= row2 < R`, `0 <= col1 <= col2 < C`, and **at most
10⁴ calls** to `sumRegion`. The matrix is immutable.

**Thought process — what actually goes through your head, in order:**

1. *"At most 10⁴ calls", and the matrix is immutable.* Those two clauses are the whole
   specification: the cost that matters is **per query**, not per build, and immutability means
   I am allowed to precompute anything I like. If the statement had an `update` method I would
   be writing a different data structure.
2. *First idea: cache each answered rectangle in a dict.* Tempting because it is three lines.
   It dies on the arithmetic: there are `R²C²/4 ≈ 4·10⁸` distinct rectangles for a 200×200
   grid, and 10⁴ queries will essentially never repeat, so the cache hit rate is ~0 and I have
   paid memory for nothing. **Killed by counting the key space.**
3. *Second idea: prefix-sum each row independently.* `P[r][c2+1] - P[r][c1]` gives a row slice
   in O(1), so a query costs O(r2−r1+1) — up to 200 instead of 40 000. That is a real 200×
   improvement and it is already good enough for the constraints. But it is *asymmetric*: it
   exploits the column direction and not the row direction, which is the same smell as LC 240's
   per-row binary search.
4. *The unlock:* do the prefix trick **again**, on the rows of the row-prefix table. Now
   `P[r][c]` is the sum of a whole corner rectangle, and the target rectangle is a fixed ±1
   combination of four of them — the extra `+P[r1][c1]` appearing because the two subtracted
   strips overlap. The cue is **"many range queries on static data" → prefix table**, and the
   2-D version is just "apply it once per axis, then fix the double-subtraction". I also
   immediately pad with a zero row and column, because otherwise `r1 == 0` needs a branch and in
   Python `P[-1]` silently returns the *last* row instead of raising.

**b. Brute force.** Sum the rectangle on each call: **O((r2−r1+1)·(c2−c1+1))** per query, up to
O(R·C) = 40 000 per call, so 4·10⁸ operations across 10⁴ calls. Too slow in Python by roughly
two orders of magnitude — and the "at most 10⁴ calls" line in the constraints exists precisely
to tell you that per-query cost is the thing being tested.

**c. The key observation.** Every rectangle sum is a fixed ±1 combination of **four**
origin-anchored rectangle sums. There are only `(R+1)·(C+1)` distinct origin-anchored
rectangles, so precomputing all of them makes every query O(1).

**d. Derivation.** As in §3: define `P` by the corner-rectangle invariant, build it with the
overlap-corrected recurrence, answer with the four-term formula.

**e. Dry run.** `M = [[3,0,1],[5,6,3],[1,2,0]]`. Build `P` row by row (the top row and left
column of `P` are the zero pad):

| `P` | c=0 | c=1 | c=2 | c=3 |
|---|---|---|---|---|
| **r=0** | 0 | 0 | 0 | 0 |
| **r=1** | 0 | 3 | 3 | 4 |
| **r=2** | 0 | 8 | 14 | 18 |
| **r=3** | 0 | 9 | 17 | 21 |

Check one entry against the recurrence: `P[2][2] = M[1][1] + P[1][2] + P[2][1] − P[1][1]
= 6 + 3 + 8 − 3 = 14`, which is `3+0+5+6 = 14` ✓.

Now `sumRegion(1, 1, 2, 2)` (the bottom-right 2×2, values 6, 3, 2, 0 → 11):

| term | value | meaning |
|---|---|---|
| `P[3][3]` | 21 | everything |
| `−P[1][3]` | −4 | strip above (row 0) |
| `−P[3][1]` | −9 | strip left (column 0) |
| `+P[1][1]` | +3 | cell (0,0), subtracted twice, added back |
| **total** | **11** | ✓ |

**f. Code.**

```python
class NumMatrix:
    """LC 304."""

    def __init__(self, matrix):
        R = len(matrix)
        C = len(matrix[0]) if R else 0
        self.P = [[0] * (C + 1) for _ in range(R + 1)]
        for r in range(R):
            for c in range(C):
                self.P[r + 1][c + 1] = (matrix[r][c] + self.P[r][c + 1]
                                        + self.P[r + 1][c] - self.P[r][c])

    def sumRegion(self, row1, col1, row2, col2):
        P = self.P
        return P[row2 + 1][col2 + 1] - P[row1][col2 + 1] - P[row2 + 1][col1] + P[row1][col1]


M = [[3, 0, 1, 4, 2], [5, 6, 3, 2, 1], [1, 2, 0, 1, 5], [4, 1, 0, 1, 7], [1, 0, 3, 0, 5]]
nm = NumMatrix(M)
assert nm.sumRegion(2, 1, 4, 3) == 8
assert nm.sumRegion(1, 1, 2, 2) == 11
assert nm.sumRegion(1, 2, 2, 4) == 12

import random
random.seed(6)
for _ in range(400):                       # every rectangle of every random grid
    R, C = random.randint(1, 6), random.randint(1, 6)
    G = [[random.randint(-9, 9) for _ in range(C)] for _ in range(R)]
    nm = NumMatrix(G)
    for r1 in range(R):
        for r2 in range(r1, R):
            for c1 in range(C):
                for c2 in range(c1, C):
                    want = sum(G[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1))
                    assert nm.sumRegion(r1, c1, r2, c2) == want
print("LC 304 ok")
```

**g. Complexity.** **Build: time O(R·C)** — one constant-time recurrence per cell;
**space O(R·C)** for the `(R+1)×(C+1)` table. **Query: time O(1)** — exactly four array reads
and three additions, independent of the rectangle's size. Across `Q` queries the total is
O(R·C + Q) instead of the brute force's O(Q·R·C).

### 5. Correctness / invariant proof

**Claim:** the build establishes `P[r][c] = Σ_{i<r, j<c} M[i][j]` for all `0 ≤ r ≤ R`,
`0 ≤ c ≤ C`.

*Base:* `P[0][c] = P[r][0] = 0` — an empty rectangle. ✓

*Induction* on `(r, c)` in row-major order. Assume it holds for `(r, c+1)`, `(r+1, c)` and
`(r, c)` (all strictly earlier in the order, since each has a smaller row index or the same row
and smaller column). Let `A = {(i,j) : i<r+1, j<c+1}`. Split `A` by whether `i < r`:

```
Σ_A = Σ_{i<r, j<c+1}  +  Σ_{i=r, j<c+1}
    = P[r][c+1]       +  (Σ_{i=r, j<c} + M[r][c])
```

and `Σ_{i=r, j<c} = P[r+1][c] − P[r][c]` by splitting the `(r+1) × c` rectangle the same way.
Substituting gives `Σ_A = P[r][c+1] + P[r+1][c] − P[r][c] + M[r][c]`, which is the recurrence.
✓

**Query.** For the target rectangle `T = [r1..r2] × [c1..c2]`, let
`A = [0..r1-1] × [0..c1-1]`, `B = [0..r1-1] × [c1..c2]`, `C' = [r1..r2] × [0..c1-1]`. These four
sets are disjoint and their union is the corner rectangle `[0..r2] × [0..c2]`, so
`P[r2+1][c2+1] = ΣA + ΣB + ΣC' + ΣT`. Also `P[r1][c2+1] = ΣA + ΣB` and
`P[r2+1][c1] = ΣA + ΣC'` and `P[r1][c1] = ΣA`. Therefore
`ΣT = P[r2+1][c2+1] − P[r1][c2+1] − P[r2+1][c1] + P[r1][c1]`. ∎

The proof needs only that the aggregate is a **group operation** (associative, commutative,
with inverses). That is exactly why sum and XOR work and max does not.

### 6. Common mistakes, with counterexamples

**M1 — no padding row/column, and `-1` indices.**

```python
def build_prefix_unpadded(M):
    R, C = len(M), len(M[0])
    P = [[0] * C for _ in range(R)]
    for r in range(R):
        for c in range(C):
            P[r][c] = (M[r][c] + (P[r-1][c] if r else 0) + (P[r][c-1] if c else 0)
                       - (P[r-1][c-1] if r and c else 0))
    return P

def rect_sum_unpadded_buggy(P, r1, c1, r2, c2):
    return P[r2][c2] - P[r1-1][c2] - P[r2][c1-1] + P[r1-1][c1-1]   # BUG when r1==0 or c1==0

M = [[1, 2], [3, 4]]
P = build_prefix_unpadded(M)
assert P == [[1, 3], [4, 10]]
# P[-1] is P[1]; P[x][-1] is P[x][1].  10 - 10 - 10 + 10 == 0
assert rect_sum_unpadded_buggy(P, 0, 0, 1, 1) == 0     # want 1+2+3+4 = 10
```

Querying the whole 2×2 of `[[1,2],[3,4]]` returns **0**; the answer is **10**. `P[-1][1]`
silently means `P[1][1] = 10`, and `P[1][-1]` means `P[1][1] = 10` again, so the formula becomes
`10 − 10 − 10 + 10`. No exception, just nonsense. Every `-1` in a prefix-sum index is a bug in
Python. **Pad.**

**M2 — off-by-one in the query (using `r2` where `r2+1` is meant).**

```python
def build_prefix(M):
    R, C = len(M), len(M[0])
    P = [[0] * (C + 1) for _ in range(R + 1)]
    for r in range(R):
        for c in range(C):
            P[r + 1][c + 1] = M[r][c] + P[r][c + 1] + P[r + 1][c] - P[r][c]
    return P

def rect_sum_exclusive_bug(P, r1, c1, r2, c2):
    return P[r2][c2] - P[r1][c2] - P[r2][c1] + P[r1][c1]           # treats r2,c2 as exclusive

M = [[1, 2], [3, 4]]
P = build_prefix(M)
assert rect_sum_exclusive_bug(P, 0, 0, 1, 1) == 1                  # want 10
```

Returns **1** instead of **10** — it summed the 1×1 rectangle. LeetCode's corners are
**inclusive**; the table's indices are **exclusive counts**. Write `+1` on the far corner or
write the helper to take a half-open range, but pick one convention and put it in the
docstring.

**M3 — adding the overlap instead of subtracting it** (`+ P[r][c]` in the build). On
`[[1,2],[3,4]]` this gives `P[2][2] = 4 + 3 + 4 + 1 = 12` instead of 10, and every query that
spans the origin is inflated.

**M4 — building a prefix *max* table.** There is no inverse for `max`, so no four-term formula
exists. If you need rectangle maxima, either a sparse table (O(R·C·log R·log C) build, O(1)
query) or a different algorithm entirely.

**M5 — rebuilding the table after an update.** If the problem allows `update(row, col, val)`,
the prefix table is the wrong structure (each update is O(R·C)). That is LC 308, and the answer
is a 2-D BIT.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **LC 1314** *Matrix Block Sum* | Clamp the window to the grid, then one `rect_sum` per cell: O(R·C). |
| **LC 1738** *Find Kth Largest XOR Coordinate Value* | Identical recurrence with `^` instead of `+` and **no** subtraction — XOR is its own inverse, so the overlap correction is another `^`. |
| **LC 2132** / **LC 2536** — many range *updates*, one final read | Reverse the roles: build a **difference** array, then prefix-sum it once. |
| counts instead of sums ("how many 1s in this rectangle") | A prefix sum over the indicator. Same table. |
| **prefix over a 3-D grid** | Inclusion–exclusion with 8 terms and alternating signs (`+ − − − + + + −`). The pattern is `(−1)^(number of "lower" corners)`. |
| **LC 308** mutable | 2-D Fenwick tree: O(log R · log C) per update and per prefix query. |
| the matrix is huge and queries are few | Do not build the table. O(Q·area) can beat O(R·C). Say the crossover out loud: build only if `Q · area > R·C`. |

The **2-D difference array**, because it is the trick people miss (trick 20):

```python
def rangeAddQueries(n, queries):
    """LC 2536 — add 1 to every cell of each query rectangle. O(n^2 + Q)."""
    D = [[0] * (n + 1) for _ in range(n + 1)]
    for r1, c1, r2, c2 in queries:
        D[r1][c1] += 1                        # switch the increment ON at the corner…
        D[r1][c2 + 1] -= 1                    # …OFF past the right edge
        D[r2 + 1][c1] -= 1                    # …OFF past the bottom edge
        D[r2 + 1][c2 + 1] += 1                # the corner turned off twice — turn it back on
    out = [[0] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            up = out[r - 1][c] if r else 0
            left = out[r][c - 1] if c else 0
            ul = out[r - 1][c - 1] if r and c else 0
            out[r][c] = D[r][c] + up + left - ul
    return out

assert rangeAddQueries(3, [[1, 1, 2, 2], [0, 0, 1, 1]]) == [[1, 1, 0], [1, 2, 1], [0, 1, 1]]

import random
random.seed(7)
for _ in range(500):
    n = random.randint(1, 5)
    qs = []
    for _ in range(random.randint(1, 4)):
        r1 = random.randrange(n); r2 = random.randrange(r1, n)
        c1 = random.randrange(n); c2 = random.randrange(c1, n)
        qs.append((r1, c1, r2, c2))
    ref = [[0] * n for _ in range(n)]
    for r1, c1, r2, c2 in qs:
        for r in range(r1, r2 + 1):
            for c in range(c1, c2 + 1):
                ref[r][c] += 1
    assert rangeAddQueries(n, qs) == ref
print("2-D difference array ok")
```

The four corner marks are the **same** inclusion–exclusion, read backwards: a prefix sum of the
difference array reconstructs the updates, so the difference array must be the "derivative" of
a rectangle indicator — `+1, −1, −1, +1` at its four corners. **Time O(n² + Q)** — O(1) per
query and one O(n²) sweep — versus O(Q·n²) for the naive version. **Space O(n²)**.

### 8. Practice — no solutions

- **Entry:** 304 Range Sum Query 2D · 1314 Matrix Block Sum · 1685-style prefix warmups
- **Core:** 1738 Find Kth Largest XOR Coordinate Value · 2536 Increment Submatrices by One · 1292 Maximum Side Length of a Square with Sum ≤ Threshold
- **Stretch:** 308 Range Sum Query 2D — Mutable · 1074 Number of Submatrices That Sum to Target · 3070 Count Submatrices with Top-Left Element and Sum Less Than k

---

## Pattern 7 — Cell DP with a fixed scan direction

### 1. Intuition, no code

A huge family of grid problems has this shape: you move through the grid with restricted moves
(usually right and down), and you want the best or the count over all paths.

The DP writes itself once you notice that **the set of paths into a cell partitions by the last
step.** Every path reaching `(r,c)` arrives either from above or from the left; those two sets
are disjoint (they differ in their last move) and together they are all of them. So:

- for a *sum over paths* (counting), `ways[r][c] = ways[r-1][c] + ways[r][c-1]`;
- for a *best over paths*, `best[r][c] = f(cell) ⊕ min(best[r-1][c], best[r][c-1])`.

The only thing left to decide is the **order of iteration**, and there is exactly one rule:
*compute a cell only after every cell it depends on.* With moves {right, down}, dependencies
point up and left, so a row-major scan (top to bottom, left to right) is legal. That is the
whole design.

Once you see that, the space optimisation is free: the recurrence reads `dp[r-1][c]` (the cell
directly above, same column) and `dp[r][c-1]` (the cell to the left, already updated this row).
A single array of length C, overwritten left to right, holds both — `dp[c]` *before* the write
is last row's value and `dp[c-1]` is this row's.

### 2. Recognition — how to spot it in an unseen problem

Legal when:

- the moves are **acyclic** (there is a topological order — right/down, or down/down-left/
  down-right, or any direction set with a consistent monotone coordinate), **and**
- the objective is a **fold over paths** that is associative and depends only on the current
  cell plus the best/count at the predecessor.

Cues: "you can only move right or down", "minimise the sum along the path", "how many unique
paths", "falling path", "triangle".

**Where it looks applicable and is not:**

- **Moves in all four directions.** Then the "grid DP" is not a DP at all — there are cycles,
  and you need BFS/Dijkstra (Patterns 12, 15). LC 1631 and LC 64 look almost identical in the
  statement; the difference is a single sentence about legal moves.
- **LC 174** *Dungeon Game*. Moves are right/down, so this section's *order* is available — but
  the objective ("minimum starting health") is not a fold over prefixes. → Pattern 8.
- **LC 741** *Cherry Pickup*. Right/down only, but two paths interact, so the state is a pair of
  positions. The pattern survives with a bigger state, which is the general escape hatch.
- Anything where the answer depends on the *set* of visited cells rather than the current
  position (LC 79 Word Search) — that is backtracking, not DP.

### 3. Minimal template, derived from the invariant

**Invariant:** when the scan reaches `(r,c)`, `dp[c']` holds the answer for row `r` at columns
`c' < c`, and the answer for row `r−1` at columns `c' ≥ c`.

That single sentence dictates everything:

- The loop must be row-major (`for r: for c:`), or the invariant is unstatable.
- `dp[c]` read *before* writing is `dp[r-1][c]` ✓ and `dp[c-1]` is `dp[r][c-1]` ✓.
- The first row and first column need base cases, because one of their predecessors does not
  exist.

```python
def min_path_sum(grid):
    R, C = len(grid), len(grid[0])
    dp = [0] * C
    for r in range(R):
        for c in range(C):
            if r == 0 and c == 0:
                dp[c] = grid[0][0]                 # no predecessor
            elif r == 0:
                dp[c] = dp[c - 1] + grid[r][c]     # only from the left
            elif c == 0:
                dp[c] = dp[c] + grid[r][c]         # only from above (dp[c] is still row r-1)
            else:
                dp[c] = min(dp[c], dp[c - 1]) + grid[r][c]
    return dp[-1]

assert min_path_sum([[1, 3, 1], [1, 5, 1], [4, 2, 1]]) == 7
```

An alternative to the four cases is to pad with `+inf`, at the cost of one extra column:

```python
INF = float('inf')

def min_path_sum_padded(grid):
    R, C = len(grid), len(grid[0])
    dp = [INF] * (C + 1)                # dp[0] is a virtual column of +inf
    dp[1] = 0                           # entering (0,0) costs nothing extra
    for r in range(R):
        for c in range(C):
            dp[c + 1] = min(dp[c + 1], dp[c]) + grid[r][c]
        dp[0] = INF                     # the virtual column stays +inf for later rows
    return dp[C]

assert min_path_sum_padded([[1, 3, 1], [1, 5, 1], [4, 2, 1]]) == 7
assert min_path_sum_padded([[1, 2, 3], [4, 5, 6]]) == 12
```

Both are correct; the padded one has fewer branches and one more thing to explain. Pick the
explicit one under interview pressure — the branches are self-documenting and the `dp[1] = 0`
seed in the padded version is the kind of line that is hard to defend when questioned.

### 4. Worked example — LC 64 *Minimum Path Sum*

**a. Problem.** Given an `R × C` grid of **non-negative** integers, find a path from top-left to
bottom-right that minimises the sum of the numbers along the path. You can only move **right or
down**. Constraints: `1 <= R, C <= 200`, `0 <= grid[i][j] <= 200`.

**Thought process — what actually goes through your head, in order:**

1. *"Only move right or down."* That is the sentence that decides everything. It means the move
   graph is **acyclic**, which means DP is legal and no priority queue is needed. If the problem
   had said "move in any of four directions", the same grid would be a Dijkstra problem and this
   entire section would be wrong. I check that sentence before anything else.
2. *First idea: greedy — at each step step onto the smaller of right and down.* It is the first
   thing the shape suggests, and the problem's own example kills it. On
   `[[1,3,1],[1,5,1],[4,2,1]]` greedy goes down (1 beats 3), down again (4 beats 5), then along
   the bottom row: `1 + 1 + 4 + 2 + 1 = 9`. The answer is **7**, via `1 → 3 → 1 → 1 → 1`. The
   reason greedy is unsound is structural: a locally cheap step can commit you to an expensive
   region later, and nothing in the problem bounds how expensive. **Killed by the sample input**
   — which is worth checking before anything else, because it is free.
3. *Second idea: recursion with memoisation.* `best(r,c) = grid[r][c] + min(best(r+1,c),
   best(r,c+1))`. This is correct and, once memoised, it is already O(R·C). Under interview
   pressure this is the fastest route to a right answer, and I would write it first.
4. *The moment it becomes the pattern:* every path into `(r,c)` has exactly one last move, from
   above or from the left. That partition is what makes `min` over two predecessors exhaustive
   (every path is covered) and non-overlapping (no path is counted twice). The dependencies
   therefore point up and left, so a row-major scan visits them in a legal order — and since the
   recurrence only ever reaches one row back, a single rolling array of length C suffices. The
   cue: **"restricted monotone moves + best-over-paths" → cell DP, and the scan direction is
   whatever makes the dependencies already computed.**

**b. Brute force.** Enumerate all paths: `C(R+C-2, R-1)` of them. For a 200×200 grid that is
about 10¹¹⁸. **Time O(2^(R+C))**, hopeless. Memoised recursion is already the fix and is
O(R·C) — worth saying, because "the DP" and "the memoised brute force" are the same algorithm
and it is the fastest honest route to it in an interview.

**c. The key observation.** The best path *into* `(r,c)` does not care how it got to the
predecessor. Formally, the cost of a path decomposes as (cost to the predecessor) +
`grid[r][c]`, and `min` distributes over that sum because `grid[r][c]` is a constant with
respect to the choice of prefix. So one number per cell suffices — the optimal-substructure
argument.

**d. Derivation.** Paths into `(r,c)` partition by last move → `dp[r][c] = grid[r][c] +
min(dp[r-1][c], dp[r][c-1])`, with the missing predecessors treated as `+∞` (equivalently, the
base cases above). Dependencies point up and left → row-major scan is legal. Only the previous
row is ever read → one rolling array.

**e. Dry run** on `grid = [[1,3,1],[1,5,1],[4,2,1]]`, watching the rolling `dp`:

| r | c | grid | `dp` before | rule | `dp` after |
|---|---|---|---|---|---|
| 0 | 0 | 1 | `[0,0,0]` | start | `[1,0,0]` |
| 0 | 1 | 3 | `[1,0,0]` | left only: 1+3 | `[1,4,0]` |
| 0 | 2 | 1 | `[1,4,0]` | left only: 4+1 | `[1,4,5]` |
| 1 | 0 | 1 | `[1,4,5]` | above only: 1+1 | `[2,4,5]` |
| 1 | 1 | 5 | `[2,4,5]` | min(above=4, left=2)+5 = 7 | `[2,7,5]` |
| 1 | 2 | 1 | `[2,7,5]` | min(above=5, left=7)+1 = 6 | `[2,7,6]` |
| 2 | 0 | 4 | `[2,7,6]` | above only: 2+4 | `[6,7,6]` |
| 2 | 1 | 2 | `[6,7,6]` | min(above=7, left=6)+2 = 8 | `[6,8,6]` |
| 2 | 2 | 1 | `[6,8,6]` | min(above=6, left=8)+1 = **7** | `[6,8,7]` |

Answer **7**, via `1 → 3 → 1 → 1 → 1`. Notice row 1 column 1: `dp[1]` still held row 0's value
(4) when read, and `dp[0]` already held row 1's value (2). That is the rolling invariant doing
its job — and the reason the loop must go left to right.

**f. Code.**

```python
def minPathSum(grid):
    """LC 64 — O(C) space."""
    R, C = len(grid), len(grid[0])
    dp = [0] * C
    for r in range(R):
        for c in range(C):
            if r == 0 and c == 0:
                dp[c] = grid[0][0]
            elif r == 0:
                dp[c] = dp[c - 1] + grid[r][c]
            elif c == 0:
                dp[c] = dp[c] + grid[r][c]
            else:
                dp[c] = min(dp[c], dp[c - 1]) + grid[r][c]
    return dp[-1]

def minPathSum_memo(grid):
    """The same algorithm, written as the memoised brute force."""
    from functools import lru_cache
    R, C = len(grid), len(grid[0])

    @lru_cache(None)
    def best(r, c):
        if r == R - 1 and c == C - 1:
            return grid[r][c]
        nxt = min((best(r + 1, c) if r + 1 < R else float('inf')),
                  (best(r, c + 1) if c + 1 < C else float('inf')))
        return grid[r][c] + nxt

    return best(0, 0)

assert minPathSum([[1, 3, 1], [1, 5, 1], [4, 2, 1]]) == 7
assert minPathSum([[1, 2, 3], [4, 5, 6]]) == 12
assert minPathSum([[5]]) == 5

import random
random.seed(8)
for _ in range(800):
    R, C = random.randint(1, 6), random.randint(1, 6)
    g = [[random.randint(0, 20) for _ in range(C)] for _ in range(R)]
    assert minPathSum(g) == minPathSum_memo(g), g
print("LC 64 ok")
```

**g. Complexity.** **Time O(R·C)** — one constant-time `min` and one addition per cell, and
every cell is visited once. **Space O(C)** — a single rolling row; the full table would be
O(R·C) and is never needed because the recurrence only reaches one row back. (If the *path*
itself is required, you do need the O(R·C) table, or a re-derivation pass — say so.)

### 5. Correctness / invariant proof

Let `OPT(r,c)` be the minimum cost of a path from `(0,0)` to `(r,c)` under right/down moves.

**Claim:** `OPT(r,c) = grid[r][c] + min(OPT(r-1,c), OPT(r,c-1))` with out-of-range terms `+∞`.

*≥:* any path `p` into `(r,c)` has a last move, from `(r-1,c)` or `(r,c-1)`. Deleting the last
step leaves a valid path into that predecessor with cost `cost(p) − grid[r][c]`, so
`cost(p) ≥ min(OPT(r-1,c), OPT(r,c-1)) + grid[r][c]`. Taking the min over `p` gives ≥.

*≤:* take the argmin predecessor, take an optimal path to it, append the last step. It is a
valid path into `(r,c)` with cost exactly the right-hand side. ∎

**Exhaustiveness and non-overlap.** Every path has exactly one last move, so the two cases
cover all paths and no path is counted in both. For the *counting* variant (LC 62/63) that
non-overlap is what makes addition correct rather than an over-count.

**Rolling-array correctness.** By induction over the scan: when `(r,c)` is computed, `dp[c]`
has been written exactly `r` times (once per previous row) and so equals `OPT(r-1,c)`; `dp[c-1]`
has been written `r+1` times and equals `OPT(r,c-1)`. Both are the values the recurrence
needs. ∎

**Where non-negativity matters:** it does not, for this recurrence. Negative weights are fine
for right/down moves because the move set is acyclic — there is no negative cycle to exploit.
(That is a real difference from Dijkstra, and worth saying if asked.)

### 6. Common mistakes, with counterexamples

**M1 — rolling the array right to left.**

```python
def minPathSum_wrong_direction(grid):
    R, C = len(grid), len(grid[0])
    dp = [0] * C
    for r in range(R):
        for c in range(C - 1, -1, -1):                    # BUG: right to left
            if r == 0 and c == C - 1:
                dp[c] = grid[r][c]
            elif r == 0:
                dp[c] = dp[c + 1] + grid[r][c]
            elif c == C - 1:
                dp[c] = dp[c] + grid[r][c]
            else:
                dp[c] = min(dp[c], dp[c + 1]) + grid[r][c]
    return dp[0]

def minPathSum(grid):
    R, C = len(grid), len(grid[0])
    dp = [0] * C
    for r in range(R):
        for c in range(C):
            if r == 0 and c == 0: dp[c] = grid[0][0]
            elif r == 0: dp[c] = dp[c - 1] + grid[r][c]
            elif c == 0: dp[c] = dp[c] + grid[r][c]
            else: dp[c] = min(dp[c], dp[c - 1]) + grid[r][c]
    return dp[-1]

assert minPathSum_wrong_direction([[1, 3, 1], [1, 5, 1], [4, 2, 1]]) == 9
assert minPathSum([[1, 3, 1], [1, 5, 1], [4, 2, 1]]) == 7
assert minPathSum_wrong_direction([[1, 2], [100, 1]]) == 103
assert minPathSum([[1, 2], [100, 1]]) == 4
```

The right-to-left version silently solves a **different problem**: paths from the *top-right*
corner moving left and down. On `[[1,3,1],[1,5,1],[4,2,1]]` it returns **9** (the path
`1 → 1 → 5 → 1 → 1` read from the other corner) instead of **7**; on `[[1,2],[100,1]]` it
returns **103** (`2 → 100 → 1` ... entering from the top-right) instead of **4**
(`1 → 2 → 1`). The lesson is not "reverse loops are bad" — it is that the loop direction *is*
part of the recurrence, and reversing it without reversing the move set changes the problem.

**M2 — initialising `dp = [0]*C` and forgetting that `dp[c]` for `r == 0, c > 0` is not a
previous row.** Without the `elif r == 0` branch, `min(dp[c], dp[c-1])` reads `dp[c] == 0`,
which is smaller than any real cost:

```python
def minPathSum_no_first_row(grid):
    R, C = len(grid), len(grid[0])
    dp = [0] * C
    for r in range(R):
        for c in range(C):
            if c == 0:
                dp[c] = dp[c] + grid[r][c]
            else:
                dp[c] = min(dp[c], dp[c - 1]) + grid[r][c]   # BUG on row 0
    return dp[-1]

def minPathSum(grid):
    R, C = len(grid), len(grid[0])
    dp = [0] * C
    for r in range(R):
        for c in range(C):
            if r == 0 and c == 0: dp[c] = grid[0][0]
            elif r == 0: dp[c] = dp[c - 1] + grid[r][c]
            elif c == 0: dp[c] = dp[c] + grid[r][c]
            else: dp[c] = min(dp[c], dp[c - 1]) + grid[r][c]
    return dp[-1]

assert minPathSum_no_first_row([[1, 3, 1], [1, 5, 1], [4, 2, 1]]) == 3
assert minPathSum([[1, 3, 1], [1, 5, 1], [4, 2, 1]]) == 7
```

Returns **3** instead of **7** — the path it "found" is `1 → 1 → 1`, teleporting down column
2 without paying for row 0, because the uninitialised zeros in `dp` look like free
predecessors. Either special-case row 0 or seed `dp` with `+inf` and a single `0` at the virtual
entry.

**M3 — using this pattern when moves are 4-directional.** `minPathSum` on a grid where you may
also move up and left is simply a different problem (Dijkstra with non-negative weights). If
the statement does not restrict the moves, do not assume it.

**M4 — `dp = [[0]*C]*R`.** §1.3. Every row is the same list; the DP silently computes garbage.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **LC 62** *Unique Paths* — count, no obstacles | `dp[c] += dp[c-1]`, seed `dp = [1]*C`. Or the closed form `C(R+C−2, R−1)` = `math.comb(R+C-2, R-1)`, O(min(R,C)) — mention it, it is the actual answer. |
| **LC 63** *Unique Paths II* — obstacles | Same, with `dp[c] = 0` at an obstacle. The obstacle rule is "no path passes through", i.e. zero ways. |
| **LC 931** *Minimum Falling Path Sum* — move down-left / down / down-right | The predecessor set is three cells in the previous row. Row-major still works because dependencies still point strictly up. |
| **LC 120** *Triangle* | The same recurrence on a ragged grid. Roll bottom-up to avoid the index gymnastics. |
| **LC 1289** *Minimum Falling Path Sum II* (may not stay in the same column) | Naively O(R·C²). The trick: you only need the **two** smallest values of the previous row, so O(R·C). |
| **LC 741** *Cherry Pickup* / **1463** *Cherry Pickup II* | Two walkers → state is a pair. Synchronise them by step count so the state is `(step, c1, c2)`. |
| path must be **returned**, not just its cost | Keep the O(R·C) table and walk back from the end, choosing the predecessor that realises the min. |
| **negative** values allowed | Fine for right/down (acyclic). Not fine if moves are 4-directional — then there is no shortest path at all if a negative cycle exists. |
| maximise instead of minimise | `max` for `min`; base cases become `−inf`. |

LC 62/63 and LC 931, verified:

```python
import math

def uniquePaths(m, n):
    """LC 62. O(min(m,n)) via the binomial coefficient."""
    return math.comb(m + n - 2, m - 1)

def uniquePathsWithObstacles(grid):
    """LC 63. O(R*C) time, O(C) space."""
    R, C = len(grid), len(grid[0])
    if grid[0][0] == 1:
        return 0
    dp = [0] * C
    dp[0] = 1
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 1:
                dp[c] = 0                       # no path passes through an obstacle
            elif c:
                dp[c] += dp[c - 1]              # dp[c] is row r-1; dp[c-1] is row r
    return dp[-1]

def minFallingPathSum(A):
    """LC 931. Predecessors are the three cells above-left/above/above-right."""
    n = len(A)
    prev = A[0][:]
    for r in range(1, n):
        prev = [A[r][c] + min(prev[max(0, c - 1): min(n, c + 2)]) for c in range(n)]
    return min(prev)

assert uniquePaths(3, 7) == 28 and uniquePaths(3, 2) == 3
assert uniquePathsWithObstacles([[0, 0, 0], [0, 1, 0], [0, 0, 0]]) == 2
assert uniquePathsWithObstacles([[0, 1], [0, 0]]) == 1
assert uniquePathsWithObstacles([[1]]) == 0
assert minFallingPathSum([[2, 1, 3], [6, 5, 4], [7, 8, 9]]) == 13
assert minFallingPathSum([[-19, 57], [-40, -5]]) == -59

import random
random.seed(9)
for _ in range(800):                                     # cross-check both against brute force
    R, C = random.randint(1, 5), random.randint(1, 5)
    g = [[random.choice([0, 0, 0, 1]) for _ in range(C)] for _ in range(R)]
    memo = {}
    def count_paths(r, c):
        if r >= R or c >= C or g[r][c] == 1: return 0
        if (r, c) == (R - 1, C - 1): return 1
        if (r, c) not in memo:
            memo[(r, c)] = count_paths(r + 1, c) + count_paths(r, c + 1)
        return memo[(r, c)]
    assert uniquePathsWithObstacles([row[:] for row in g]) == count_paths(0, 0), g
for _ in range(400):
    n = random.randint(1, 5)
    A = [[random.randint(-9, 9) for _ in range(n)] for _ in range(n)]
    best = [float('inf')]
    def go(r, c, s):
        s += A[r][c]
        if r == n - 1: best[0] = min(best[0], s); return
        for nc in (c - 1, c, c + 1):
            if 0 <= nc < n: go(r + 1, nc, s)
    for c0 in range(n): go(0, c0, 0)
    assert minFallingPathSum(A) == best[0], A
print("LC 62 / 63 / 931 ok")
```

### 8. Practice — no solutions

- **Entry:** 62 Unique Paths · 63 Unique Paths II · 64 Minimum Path Sum · 120 Triangle
- **Core:** 931 Minimum Falling Path Sum · 1289 Minimum Falling Path Sum II · 1594 Maximum Non Negative Product in a Matrix · 799 Champagne Tower
- **Stretch:** 741 Cherry Pickup · 1463 Cherry Pickup II · 1937 Maximum Number of Points with Cost · 2435 Paths in Matrix Whose Sum Is Divisible by K

---

## Pattern 8 — Iterate backwards when the value depends on the future

### 1. Intuition, no code

Pattern 7 works because the answer at a cell is a fold over **prefixes**: "the best cost to get
here". Some problems are not like that. In LC 174 the question is *"what is the minimum health
I must start with"*, and the constraint is that health must stay ≥ 1 at **every** cell along the
path — including cells you have not reached yet.

Try to run it forwards and you immediately want two numbers per cell: the current health and
the minimum health required so far. Neither summarises the other, and neither dominates:

- a path with a **larger current sum** may be worth more later, and
- a path with a **better minimum prefix** may need less starting health,

and you cannot tell which matters until you see the rest of the grid. A forward DP that keeps
one scalar must throw one of them away, and there is always a grid that punishes that choice.
Keeping both makes the state a *set of Pareto-optimal pairs* per cell, which can be large.

Run it **backwards** and the problem collapses to one number. Define

> `need[r][c]` = the minimum health you must have **on entering** `(r,c)` in order to survive
> from `(r,c)` to the exit.

Then `need[r][c]` depends only on `need` of the cells you can move **to**, and one scalar per
cell is enough — because "the minimum health needed for the remaining suffix" is exactly the
quantity the constraint is about. The two competing forward objectives were an artefact of
looking at the wrong end of the path.

**The transferable lesson: when a forward scalar cannot summarise a prefix, ask what a suffix
needs.** Direction of iteration is a design decision, not a formatting one.

### 2. Recognition — how to spot it in an unseen problem

Reach for a backwards DP when:

- the objective is a **constraint over the whole path** ("never drops below", "always stays
  within"), rather than a sum or a count, **and**
- a forward formulation needs ≥ 2 non-dominating numbers per cell.

Cues: "minimum initial X such that …", "health must remain positive at all times", "you must
have at least … before …", "the knight dies if his health drops to 0 or below".

**Where it looks applicable and is not:** LC 64 — the forward scalar *is* sufficient, and
backwards is equally correct but gains nothing. Backwards is not automatically better; it is
better when the *suffix* has a one-number summary and the prefix does not. Also LC 1444 and
similar "cut the grid" DPs go backwards for a different reason (the natural recursion is on the
remaining piece), so do not over-generalise the "health" story.

### 3. Minimal template, derived from the invariant

**Invariant:** `need[r][c]` is the smallest `h ≥ 1` such that starting at `(r,c)` with health
`h` there is a right/down path to the exit along which health is always ≥ 1.

Derive the recurrence directly from that sentence. Entering `(r,c)` with `h`, your health
becomes `h + d[r][c]`, and that must be (a) ≥ 1 immediately, and (b) at least the requirement of
whichever cell you move to next. So

```
    h + d[r][c] >= 1                    and       h + d[r][c] >= need[next]
```

You get to pick `next`, so you take the cheaper one; and you want the smallest `h`:

```
    need[r][c] = max(1, min(need[r+1][c], need[r][c+1]) - d[r][c])
```

The `max(1, …)` enforces "health ≥ 1 on entry" (health must be positive *before* the cell too —
the knight must be alive to walk in). The base case is the exit: after the exit there is no
requirement, so treat `need` past the exit as `1`.

Dependencies point **down and right** → iterate rows from `R−1` to 0 and columns from `C−1`
to 0. Same rolling trick as Pattern 7, mirrored: `need[c]` before the write is row `r+1`, and
`need[c+1]` after its own write is row `r`.

```python
INF = float('inf')

def min_initial_health(d):
    R, C = len(d), len(d[0])
    need = [INF] * (C + 1)               # need[C] is the virtual column past the right edge
    need[C - 1] = 1                      # the virtual cell past the exit requires nothing
    for r in range(R - 1, -1, -1):
        for c in range(C - 1, -1, -1):
            nxt = min(need[c], need[c + 1])     # need[c] is row r+1; need[c+1] is row r
            need[c] = max(1, nxt - d[r][c])
    return need[0]

assert min_initial_health([[-2, -3, 3], [-5, -10, 1], [10, 30, -5]]) == 7
assert min_initial_health([[0]]) == 1
assert min_initial_health([[100]]) == 1
assert min_initial_health([[-100]]) == 101
```

The seed `need[C-1] = 1` deserves a sentence: at the very first cell processed — the exit
`(R−1, C−1)` — the loop computes `min(need[C-1], need[C]) = min(1, INF) = 1`, i.e. "nothing is
required after the exit". Every later read of `need[C-1]` sees a real value, so the seed is
consumed exactly once.

### 4. Worked example — LC 174 *Dungeon Game*

**a. Problem.** A knight starts at the top-left of an `R × C` dungeon and must rescue the
princess at the bottom-right, moving only **right or down**. Each cell adds its (possibly
negative) value to his health. If health drops to **0 or below at any point**, he dies. Return
the **minimum initial health** that guarantees a successful rescue. Constraints:
`1 <= R, C <= 200`, `-1000 <= dungeon[i][j] <= 1000`.

**Thought process — what actually goes through your head, in order:**

1. *"Health must not drop to 0 or below at **any** point."* This is not a sum, it is a
   **constraint on every prefix of the path**. That is a different animal from LC 64, and I say
   that to myself explicitly, because the two problems look identical on the surface (same grid,
   same right/down moves).
2. *First idea: forward DP maximising the running sum.* It is the reflex, and it ignores the
   constraint entirely. On the canonical `[[-2,-3,3],[-5,-10,1],[10,30,-5]]` it returns **1**
   while the answer is **7** — the max-sum path dips to −20 in the middle and would have killed
   the knight long before the payoff. **Killed instantly.**
3. *Second idea: forward DP maximising the minimum prefix.* Better — it at least tracks the
   right quantity. But it fails too, and the failure is more instructive: on
   `[[6,-3,-3],[3,-2,-6]]` it returns **6** where the answer is **1**. At cell `(1,1)` two paths
   arrive with the *same* min-prefix (0) but sums of 1 and 7, and whichever the tie-break keeps,
   the other might have been the one that survives the tail. So the forward state is genuinely
   **two-dimensional** — `(sum, min-prefix)` — and neither coordinate dominates. Keeping both
   means keeping a Pareto set per cell, which can be large. **Killed by non-dominance.**
4. *The unlock — a change of viewpoint, not a cleverer state.* I stop asking "what has this
   prefix achieved?" and ask **"what does the remaining suffix require?"**. `need[r][c] =` the
   minimum health on *entering* `(r,c)` that survives to the exit. That is one number, and it
   composes: `need = max(1, min(need of successors) − cell)`. It works because *extra health is
   never harmful* — the constraint is a lower bound, so requirements are totally ordered even
   though prefix-values were not. Dependencies now point down and right, so the scan runs
   bottom-up and right-to-left. The cue to carry away: **when one forward scalar cannot
   summarise a prefix, ask what a suffix needs.**

**b. Brute force.** Enumerate all `C(R+C−2, R−1)` paths; for each, compute the running sum and
its minimum prefix `m`; the requirement is `max(1, 1 − m)`; take the min over paths.
**Time O(2^(R+C) · (R+C))**, unusable beyond ~10×10. But it is worth writing, because it is
the cross-check the DP will be validated against, and because computing `max(1, 1−m)` per path
makes the objective concrete.

**c. The key observation.** Two, in sequence:

1. **A forward DP cannot use one number.** Formally, the value of a prefix is the pair
   `(sum, min-prefix)`, and neither coordinate dominates the other. Two prefixes with the same
   min-prefix but different sums are genuinely different futures.
2. **A backward DP can.** "How much health do I need on entering this cell" is a *single*
   number that fully characterises the suffix, because the requirement composes:
   `need = max(1, need_next − value)`.

**d. Derivation.** From the invariant in §3: entering with `h` gives `h + d`, which must be ≥ 1
and ≥ the next cell's requirement; minimise `h`; choose the cheaper successor. Iterate bottom-up
right-to-left so successors are already computed.

**e. The concrete failure of the forward DP.** Take

```
    d = [[6, -3, -3],
         [3, -2, -6]]
```

The three right/down paths from `(0,0)` to `(1,2)`:

| path | cells | running sums | min prefix | health needed |
|---|---|---|---|---|
| R,R,D | 6, −3, −3, −6 | 6, 3, 0, −6 | −6 | 7 |
| R,D,R | 6, −3, −2, −6 | 6, 3, 1, −5 | −5 | 6 |
| **D,R,R** | 6, 3, −2, −6 | 6, 9, 7, 1 | **0** (never negative) | **1** |

The answer is **1**. Now run a forward DP that keeps, per cell, the path with the best
min-prefix (breaking ties arbitrarily). At `(1,1)`:

- from `(0,1)`: sum 3 → after `−2`, sum 1, min-prefix 0;
- from `(1,0)`: sum 9 → after `−2`, sum 7, min-prefix 0.

**Both have min-prefix 0**, so the tie-break decides — and if it keeps the first, it keeps
`sum = 1`. Then at `(1,2)` with `−6`: `1 − 6 = −5`, min-prefix `−5`, requirement **6**. The DP
reports 6; the truth is 1. The information it discarded (`sum = 7` vs `sum = 1`) was the
information that mattered.

```python
def forward_best_minprefix(d):
    """A plausible forward DP: at each cell keep the path with the best min-prefix."""
    R, C = len(d), len(d[0])
    dp = [[None] * C for _ in range(R)]
    dp[0][0] = (min(0, d[0][0]), d[0][0])                 # (min prefix, running sum)
    for r in range(R):
        for c in range(C):
            if (r, c) == (0, 0):
                continue
            best = None
            for pr, pc in ((r - 1, c), (r, c - 1)):
                if 0 <= pr and 0 <= pc and dp[pr][pc] is not None:
                    m, s = dp[pr][pc]
                    ns = s + d[r][c]
                    nm = min(m, ns)
                    if best is None or nm > best[0]:
                        best = (nm, ns)
            dp[r][c] = best
    m, _ = dp[R - 1][C - 1]
    return max(1, 1 - m)

def backward_need(d):
    R, C = len(d), len(d[0])
    need = [float('inf')] * (C + 1)
    need[C - 1] = 1
    for r in range(R - 1, -1, -1):
        for c in range(C - 1, -1, -1):
            need[c] = max(1, min(need[c], need[c + 1]) - d[r][c])
    return need[0]

d = [[6, -3, -3], [3, -2, -6]]
assert forward_best_minprefix(d) == 6          # wrong
assert backward_need(d) == 1                   # right
```

A second counterexample found by random search, if you want one where the grid is square:
`[[3,-5,6],[-3,2,-6],[5,-2,-5]]` → the forward DP says **6**, the truth is **3**.

**f. Code.**

```python
def calculateMinimumHP(dungeon):
    """LC 174 — backwards DP, O(C) space."""
    R, C = len(dungeon), len(dungeon[0])
    INF = float('inf')
    need = [INF] * (C + 1)
    need[C - 1] = 1                       # nothing is required after the exit
    for r in range(R - 1, -1, -1):
        for c in range(C - 1, -1, -1):
            nxt = min(need[c], need[c + 1])
            need[c] = max(1, nxt - dungeon[r][c])
    return need[0]

def calculateMinimumHP_bruteforce(d):
    """All paths. Only for cross-checking on tiny grids."""
    import itertools
    R, C = len(d), len(d[0])
    best = float('inf')
    for moves in itertools.product("DR", repeat=R + C - 2):
        r = c = 0
        run = d[0][0]
        low = min(0, run)
        ok = True
        for m in moves:
            if m == "D": r += 1
            else: c += 1
            if r >= R or c >= C:
                ok = False
                break
            run += d[r][c]
            low = min(low, run)
        if ok and r == R - 1 and c == C - 1:
            best = min(best, max(1, 1 - low))
    return best

assert calculateMinimumHP([[-2, -3, 3], [-5, -10, 1], [10, 30, -5]]) == 7
assert calculateMinimumHP([[0]]) == 1
assert calculateMinimumHP([[-3, 5]]) == 4
assert calculateMinimumHP([[6, -3, -3], [3, -2, -6]]) == 1

import random
random.seed(10)
for _ in range(1500):
    R, C = random.randint(1, 4), random.randint(1, 4)
    d = [[random.randint(-6, 6) for _ in range(C)] for _ in range(R)]
    assert calculateMinimumHP(d) == calculateMinimumHP_bruteforce(d), d
print("LC 174 ok")
```

**g. Complexity.** **Time O(R·C)** — one `min`, one subtraction and one `max` per cell.
**Space O(C)** — one rolling row of `C+1` entries; the recurrence reaches at most one row
forward. The brute force is O(2^(R+C)·(R+C)) and is only used as an oracle.

### 5. Correctness / invariant proof

**Claim.** `need[r][c]` = the minimum `h ≥ 1` such that a right/down path from `(r,c)` to
`(R−1,C−1)` exists along which health, starting at `h` before entering `(r,c)`, is ≥ 1 after
every cell.

*Base:* at `(R−1, C−1)` the only requirement is `h + d ≥ 1`, i.e. `h ≥ 1 − d`, combined with
`h ≥ 1`: `need = max(1, 1 − d)`. The code produces exactly this because `min(need[C-1],
need[C]) = min(1, ∞) = 1`. ✓

*Step:* suppose the claim holds for `(r+1,c)` and `(r,c+1)`. Entering `(r,c)` with `h` leaves
health `h + d[r][c]`, and the path survives iff (i) `h ≥ 1` (alive on entry), and (ii)
`h + d[r][c] ≥ 1` (alive after the cell), and (iii) `h + d[r][c] ≥ need[next]` for the chosen
successor. Since `need[next] ≥ 1` always, (ii) is implied by (iii). Minimising over the choice
of successor gives `h ≥ min(need[r+1][c], need[r][c+1]) − d[r][c]`, and combining with (i):
`need[r][c] = max(1, min(...) − d[r][c])`. ✓

*Monotonicity is what makes the greedy successor choice legal:* if you can survive from `(r,c)`
with health `h`, you can survive with any `h' ≥ h` (extra health is never harmful, since the
constraint is a lower bound). So "the minimum requirement" is a complete summary of the suffix
— there is nothing else to remember. ∎

That monotonicity is the property a forward formulation lacks: extra *sum* is not always better
than extra *slack*, because they are traded off differently by different suffixes.

### 6. Common mistakes, with counterexamples

**M1 — forgetting `max(1, …)`.**

```python
def dungeon_no_floor(dungeon):
    R, C = len(dungeon), len(dungeon[0])
    INF = float('inf')
    need = [INF] * (C + 1)
    need[C - 1] = 1
    for r in range(R - 1, -1, -1):
        for c in range(C - 1, -1, -1):
            need[c] = min(need[c], need[c + 1]) - dungeon[r][c]     # BUG: no floor at 1
    return need[0]

def calculateMinimumHP(dungeon):
    R, C = len(dungeon), len(dungeon[0])
    need = [float('inf')] * (C + 1)
    need[C - 1] = 1
    for r in range(R - 1, -1, -1):
        for c in range(C - 1, -1, -1):
            need[c] = max(1, min(need[c], need[c + 1]) - dungeon[r][c])
    return need[0]

assert dungeon_no_floor([[100, -1]]) == -98
assert calculateMinimumHP([[100, -1]]) == 1
```

`[[100, -1]]` → **−98**, correct **1**. A big positive cell drives the requirement negative and
the "surplus" is carried backwards as if it could pay for earlier deficits — it cannot, because
you must be alive when you *reach* that cell. The floor is not cosmetic; it is the statement
"health ≥ 1 at every step" expressed locally.

**M2 — running the DP forwards, maximising the running sum.**

```python
def dungeon_forward_maxsum(d):
    R, C = len(d), len(d[0])
    NEG = float('-inf')
    dp = [[NEG] * C for _ in range(R)]
    dp[0][0] = d[0][0]
    for r in range(R):
        for c in range(C):
            if (r, c) == (0, 0): continue
            best = NEG
            if r: best = max(best, dp[r - 1][c])
            if c: best = max(best, dp[r][c - 1])
            dp[r][c] = best + d[r][c]
    return max(1, 1 - dp[R - 1][C - 1])

def calculateMinimumHP(dungeon):
    R, C = len(dungeon), len(dungeon[0])
    need = [float('inf')] * (C + 1)
    need[C - 1] = 1
    for r in range(R - 1, -1, -1):
        for c in range(C - 1, -1, -1):
            need[c] = max(1, min(need[c], need[c + 1]) - dungeon[r][c])
    return need[0]

assert dungeon_forward_maxsum([[-2, -3, 3], [-5, -10, 1], [10, 30, -5]]) == 1
assert calculateMinimumHP([[-2, -3, 3], [-5, -10, 1], [10, 30, -5]]) == 7
```

On the canonical LC example it returns **1**; the answer is **7**. Maximising the final sum
ignores the constraint entirely — the best-sum path dips to −20 in the middle.

**M3 — running the DP forwards, maximising the minimum prefix.** §e above: `[[6,-3,-3],
[3,-2,-6]]` → **6** instead of **1**.

**M4 — iterating rows backwards but columns forwards.** Then `need[c+1]` still holds row
`r+1`'s value instead of row `r`'s, so "move right" silently becomes "move down-right".

```python
INF = float('inf')

def dungeon_mixed_order(d):
    R, C = len(d), len(d[0])
    need = [INF] * (C + 1)
    need[C - 1] = 1
    for r in range(R - 1, -1, -1):
        for c in range(C):                       # BUG: columns forwards
            need[c] = max(1, min(need[c], need[c + 1]) - d[r][c])
    return need[0]

def dungeon_ok(d):
    R, C = len(d), len(d[0])
    need = [INF] * (C + 1)
    need[C - 1] = 1
    for r in range(R - 1, -1, -1):
        for c in range(C - 1, -1, -1):
            need[c] = max(1, min(need[c], need[c + 1]) - d[r][c])
    return need[0]

assert dungeon_mixed_order([[0, -1]]) == 1        # want 2
assert dungeon_ok([[0, -1]]) == 2
assert dungeon_mixed_order([[1, -3], [-3, 1]]) == 1
assert dungeon_ok([[1, -3], [-3, 1]]) == 3
```

`[[0,-1]]` → **1**, correct **2**: with one row the knight must survive `0` then `−1`, so he
needs 2. The mixed scan reads `need[1]` (still `INF` from initialisation) before column 1 has
been computed, and the requirement never propagates left. The rule is: the scan must reverse
**every** axis that the dependency reverses.

**M5 — treating the exit as "requires 0".** Health must be ≥ 1, not ≥ 0. Seeding with 0 gives
`calculateMinimumHP([[0]]) == 0`, but a knight with 0 health is dead.

### 7. Interview variations

| Twist | What changes |
|---|---|
| 4-directional movement | The dependency graph has cycles → not a DP. Binary search the starting health + BFS feasibility, or Dijkstra on `(cell, health)`. |
| also return the **path** | Keep the O(R·C) table and walk forwards from `(0,0)`, always stepping to the successor whose `need` was the min. |
| health **capped** at some maximum | The suffix summary is no longer a single number (surplus can be wasted). State becomes `(cell, health)` — a real 3-D DP. |
| **LC 931 / 64** style objectives | Forward is fine; do not import this pattern where it is not needed. |
| "minimum initial value so the running sum never drops below 1" in **1-D** (LC 1413) | The same argument in one dimension: `max(1, 1 − min prefix)`. One line, and it is the same insight. |
| **LC 1594** *Maximum Non Negative Product* | Two non-dominating quantities again (max and **min** product, because a negative × negative flips). The fix is to carry **both** per cell — the other escape hatch when reversing does not help. |

LC 1413 in one dimension, to make the shape obvious:

```python
def minStartValue(nums):
    """LC 1413 — the 1-D shadow of Dungeon Game."""
    run = 0
    low = 0
    for v in nums:
        run += v
        low = min(low, run)
    return max(1, 1 - low)

assert minStartValue([-3, 2, -3, 4, 2]) == 5
assert minStartValue([1, 2]) == 1
assert minStartValue([1, -2, -3]) == 5
```

Notice you can compute this **forwards** in 1-D — because there is only one path, so there is
nothing to choose and no need to summarise alternatives. It is the *branching* that forces the
reversal in 2-D.

### 8. Practice — no solutions

- **Entry:** 1413 Minimum Value to Get Positive Step by Step Sum · 64 Minimum Path Sum
- **Core:** 174 Dungeon Game · 1594 Maximum Non Negative Product in a Matrix · 1937 Maximum Number of Points with Cost
- **Stretch:** 1289 Minimum Falling Path Sum II · 2318 Number of Distinct Roll Sequences *(not a grid, same "reverse the state" lesson)* · 1444 Number of Ways of Cutting a Pizza

---

## Pattern 9 — "Largest object ending at this cell"

### 1. Intuition, no code

Pattern 7's DP value was "the best path *to* here". This pattern's DP value is "the largest
**object** whose corner is here" — a square, a rectangle, a run. It is the 2-D version of
Kadane's "best subarray ending at i", and the same reason applies: an object is hard to
enumerate globally but easy to grow locally.

For **maximal square** (LC 221) the value is
`dp[r][c] = the side of the largest all-1 square whose bottom-right corner is (r,c)`.

Why the recurrence is a `min` of three, geometrically: a `k × k` square with bottom-right at
`(r,c)` exists exactly when the cell is a 1 **and** three `(k−1) × (k−1)` squares exist, with
bottom-right corners at `(r−1,c)`, `(r,c−1)` and `(r−1,c−1)`. Picture the `k × k` block minus
its bottom-right cell: it is covered by those three shifted squares, and nothing outside the
block is required. So the largest `k` is `1 +` the smallest of the three neighbours' values.

The `min` is doing real work: taking the `max` or the average would be claiming a square exists
in a region where one of the three sub-squares is too small, i.e. where there is a 0.

```
    k = 3, corner at (r,c):
      # # #        the (k-1)-square at (r-1,c)   covers the top-right 2x3 minus...
      # # #        the (k-1)-square at (r,c-1)   covers the bottom-left 3x2 minus...
      # # X        the (k-1)-square at (r-1,c-1) covers the top-left 2x2
                   and X = (r,c) is checked directly. Together: the whole 3x3.
```

### 2. Recognition — how to spot it in an unseen problem

Legal when:

- the object being maximised is **anchored** (you can index it by one distinguished cell —
  usually its bottom-right corner), **and**
- an object of size `k` anchored at a cell **decomposes** into objects of size `k−1` anchored at
  the neighbours. Squares have this property. **Rectangles do not.**

Cues: "largest square containing only 1s", "count square submatrices with all ones", "largest
plus sign", "maximal … of a fixed shape".

**Where it looks applicable and is not:** **LC 85** *Maximal Rectangle*. A rectangle is not
determined by one number at its corner — a 1×7 and a 7×1 both "end" at the same cell and
neither is a sub-rectangle of the other, so there is no single `dp[r][c]` to maximise. Rectangles
need a different reduction (Pattern 10). This is the cleanest example in the whole file of a
pattern that *almost* transfers: the moment the shape has two free dimensions, the one-number
DP dies.

### 3. Minimal template, derived from the invariant

**Invariant:** `dp[r][c]` = the largest `k` such that the `k × k` block with bottom-right corner
`(r,c)` is entirely 1s (0 if `M[r][c]` is 0).

*Derivation of the recurrence.* Write `S(r,c,k)` for "the k×k block with bottom-right `(r,c)` is
all 1s".

- (⇐) If `M[r][c] == 1` and `S(r−1,c,k−1)`, `S(r,c−1,k−1)`, `S(r−1,c−1,k−1)` all hold, then
  every cell `(i,j)` of the k×k block is covered: if `i<r` and `j<c` it is in the `(r−1,c−1)`
  block; if `i<r`, `j=c` it is in the `(r−1,c)` block; if `i=r`, `j<c` it is in the `(r,c−1)`
  block; and `(r,c)` itself is checked. So `S(r,c,k)`.
- (⇒) Conversely each of those three blocks is a sub-block of the k×k block, so `S(r,c,k)`
  implies all three.

Hence `dp[r][c] = 1 + min(dp[r−1][c], dp[r][c−1], dp[r−1][c−1])` when `M[r][c] == 1`, else 0.
Dependencies point up and left → row-major scan → one rolling row.

```python
def maximal_square_side(M):
    R, C = len(M), len(M[0])
    prev = [0] * (C + 1)                     # padded: index c+1 means column c
    best = 0
    for r in range(R):
        cur = [0] * (C + 1)
        for c in range(C):
            if M[r][c] == '1':
                cur[c + 1] = 1 + min(prev[c + 1], cur[c], prev[c])
                best = max(best, cur[c + 1])
        prev = cur
    return best

assert maximal_square_side([["1", "0", "1", "0", "0"],
                            ["1", "0", "1", "1", "1"],
                            ["1", "1", "1", "1", "1"],
                            ["1", "0", "0", "1", "0"]]) == 2
```

The padding column (`prev[0] = cur[0] = 0`) removes the `c == 0` special case; `prev` is row
`r−1` and `cur` is row `r`, so `prev[c+1]` is "above", `cur[c]` is "left" and `prev[c]` is
"above-left" — read the three off the picture, do not memorise them.

### 4. Worked example — LC 221 *Maximal Square*

**a. Problem.** Given an `R × C` binary matrix filled with `'0'` and `'1'` (characters), find
the largest **square** containing only `'1'`s and return its **area**. Constraints:
`1 <= R, C <= 300`.

**Thought process — what actually goes through your head, in order:**

1. *"Largest **square**"*, and the entries are the characters `'0'` and `'1'`, not ints. I note
   the character thing immediately because `if matrix[r][c]:` is `True` for `'0'` and would
   silently make every cell look filled. And I note "square", singular shape, one free parameter
   — that is very different from "rectangle", which has two.
2. *First idea: 2-D prefix sum + check every square.* For every top-left corner and every side
   `k`, "is this block all 1s?" is one O(1) prefix-sum query. That is O(R·C·min(R,C)) ≈ 2.7·10⁷
   for 300×300 — borderline in Python, and it feels like brute force wearing a hat. **Not
   wrong, just not the idea.**
3. *Second idea: binary search the side length.* Feasibility ("does a square of side `k` exist?")
   is monotone in `k`, so I could binary search and drop a log factor... except the check itself
   is O(R·C) per `k`, giving O(R·C·log min(R,C)) — better, but I am still checking squares
   rather than *building* them.
4. *The unlock — index the object by an anchor.* Instead of "does a square of side k exist
   anywhere", ask "what is the largest square whose **bottom-right corner** is `(r,c)`?" Every
   square has exactly one bottom-right corner, so the maximum over cells is the global answer,
   and now I have one number per cell. Then the recurrence: a `k × k` square at `(r,c)` exists
   iff the cell is a 1 and three `(k−1)`-squares exist at the three neighbours — because those
   three, plus the cell, exactly tile the block. Largest `k` is therefore `1 + min` of the three.
   The cue: **"maximal object of a self-similar shape" → DP indexed by an anchor corner, with
   the shape's decomposition giving the recurrence.** And `min`, not `max`, because every one of
   the three predecessors must be able to veto.

**b. Brute force.** For each cell as the top-left corner, grow `k` while the whole `k × k` block
is 1s. Checking a block of side `k` costs `k²`, and `k` can be up to `min(R,C)`:
**O(R·C·min(R,C)³)** naively, or **O(R·C·min(R,C))** with a prefix sum to test each block in
O(1). For 300×300 the prefix-sum version is 2.7·10⁷ — borderline but survivable; the naive one
is not.

**c. The key observation.** A square is *self-similar*: chopping one row and one column off a
`k × k` square in any of the three corner directions leaves a `(k−1) × (k−1)` square. So the
answer at a cell is determined by its three already-computed neighbours, in O(1).

**d. Derivation.** §3, both directions of the equivalence.

**e. Dry run.** `M` (as a 0/1 picture) and its `dp` table:

```
      M                       dp (side of largest square ending here)
   1 0 1 0 0                 1 0 1 0 0
   1 0 1 1 1                 1 0 1 1 1
   1 1 1 1 1                 1 1 1 2 2
   1 0 0 1 0                 1 0 0 1 0
```

Cell (2,3): `M[2][3] == 1`, neighbours `dp[1][3] = 1` (above), `dp[2][2] = 1` (left),
`dp[1][2] = 1` (above-left) → `1 + min(1,1,1) = 2` ✓ (the 2×2 square at rows 1–2, cols 2–3).
Cell (2,4): `dp[1][4] = 1`, `dp[2][3] = 2`, `dp[1][3] = 1` → `1 + min(1,2,1) = 2` ✓. Cell
(3,3): `M[3][3] == 1`, `dp[2][3] = 2`, `dp[3][2] = 0`, `dp[2][2] = 1` → `1 + min(2,0,1) = 1` —
the zero at `(3,2)` correctly caps it. Maximum is 2, area **4**.

**f. Code.**

```python
def maximalSquare(matrix):
    """LC 221 — O(R*C) time, O(C) space."""
    R, C = len(matrix), len(matrix[0])
    prev = [0] * (C + 1)
    best = 0
    for r in range(R):
        cur = [0] * (C + 1)
        for c in range(C):
            if matrix[r][c] == '1':
                cur[c + 1] = 1 + min(prev[c + 1], cur[c], prev[c])
                if cur[c + 1] > best:
                    best = cur[c + 1]
        prev = cur
    return best * best

def maximalSquare_bruteforce(M):
    R, C = len(M), len(M[0])
    best = 0
    for r in range(R):
        for c in range(C):
            k = 1
            while (r + k <= R and c + k <= C
                   and all(M[i][j] == '1' for i in range(r, r + k) for j in range(c, c + k))):
                best = max(best, k)
                k += 1
    return best * best

assert maximalSquare([["1", "0", "1", "0", "0"],
                      ["1", "0", "1", "1", "1"],
                      ["1", "1", "1", "1", "1"],
                      ["1", "0", "0", "1", "0"]]) == 4
assert maximalSquare([["0", "1"], ["1", "0"]]) == 1
assert maximalSquare([["0"]]) == 0

import random
random.seed(11)
for _ in range(3000):
    R, C = random.randint(1, 6), random.randint(1, 6)
    M = [[random.choice("01") for _ in range(C)] for _ in range(R)]
    assert maximalSquare(M) == maximalSquare_bruteforce(M), M
print("LC 221 ok")
```

**g. Complexity.** **Time O(R·C)** — one `min` of three and one comparison per cell.
**Space O(C)** — two rolling rows of `C+1` entries. The brute force is O(R·C·min(R,C)³).

### 5. Correctness / invariant proof

The equivalence in §3 is the proof of the recurrence; what remains is that the maximum over
cells of `dp[r][c]` is the global answer.

Every all-1 square has a unique bottom-right corner `(r,c)`, and if it has side `k` then
`dp[r][c] ≥ k` by the (⇒) direction. Conversely `dp[r][c] = k` certifies an actual `k × k`
all-1 square by the (⇐) direction. So `max dp` is exactly the largest side. ∎

**Why `min` and not something else.** Take `M = [[1,1],[0,1]]`:

```
    1 1
    0 1
```

At `(1,1)` the three predecessors are `dp[0][1] = 1` (above), `dp[1][0] = 0` (left, because
`M[1][0]` is a 0) and `dp[0][0] = 1` (above-left). With `min`, `dp[1][1] = 1 + 0 = 1` — correct,
the only all-1 squares here are single cells. With `max` it would be `1 + 1 = 2`, asserting a
2×2 all-1 square in a matrix that contains a 0. The `min` is precisely the statement *"the
square is only as large as its weakest corner allows"*, and every one of the three predecessors
has to be able to veto.

### 6. Common mistakes, with counterexamples

**M1 — `max` (or `+1` unconditionally) instead of `min`.**

```python
def maximalSquare_max_bug(matrix):
    R, C = len(matrix), len(matrix[0])
    dp = [[0] * (C + 1) for _ in range(R + 1)]
    best = 0
    for r in range(R):
        for c in range(C):
            if matrix[r][c] == '1':
                dp[r + 1][c + 1] = 1 + max(dp[r][c + 1], dp[r + 1][c], dp[r][c])  # BUG
                best = max(best, dp[r + 1][c + 1])
    return best * best

M = [["1", "1"], ["0", "1"]]
assert maximalSquare_max_bug(M) == 9          # claims a 3x3 square in a 2x2 matrix
```

`[["1","1"],["0","1"]]` → **9**, correct **1**. It does not just over-report — it claims a
**3×3** square inside a 2×2 matrix, because `max` lets each cell inherit the largest neighbour
and then add one, with nothing to cap it. The `min` is what ties the answer to the *weakest*
corner.

**M2 — forgetting the `'1'` is a character, not an int.** `if matrix[r][c]:` is `True` for both
`'0'` and `'1'` (non-empty strings are truthy), so every cell counts as filled:

```python
def maximalSquare_truthy_bug(matrix):
    R, C = len(matrix), len(matrix[0])
    prev = [0] * (C + 1)
    best = 0
    for r in range(R):
        cur = [0] * (C + 1)
        for c in range(C):
            if matrix[r][c]:                              # BUG: '0' is truthy
                cur[c + 1] = 1 + min(prev[c + 1], cur[c], prev[c])
                best = max(best, cur[c + 1])
        prev = cur
    return best * best

assert maximalSquare_truthy_bug([["0", "0"], ["0", "0"]]) == 4     # want 0
```

An all-zero matrix returns **4** instead of **0**. LC gives `matrix[i][j]` as `"0"`/`"1"`
strings; the test must be `== '1'`.

**M3 — returning the side instead of the area.** The problem asks for the **area**. Returning
2 instead of 4 is the single most common wrong submission on LC 221.

**M4 — trying the same DP for rectangles.** `dp[r][c] = ` "largest rectangle ending here" is not
well defined (see §2). On `[[1,1,1],[1,0,0]]` the largest rectangle is 1×3 = 3, but no
single-number recurrence at `(1,0)` can see it. Use Pattern 10.

**M5 — overwriting the rolling row in place without keeping "above-left".** If you use a single
array `dp` and write `dp[c+1]` before reading `dp[c]`… actually you read `dp[c]` (left, current
row) and `dp[c+1]` (above) — but `dp[c]` has already been overwritten with the current row, so
you have lost `dp[r-1][c-1]`. The single-array version needs one saved scalar:

```python
def maximalSquare_one_row(matrix):
    R, C = len(matrix), len(matrix[0])
    dp = [0] * (C + 1)
    best = 0
    for r in range(R):
        upleft = 0                                    # dp[r-1][c-1], saved before overwrite
        for c in range(C):
            keep = dp[c + 1]                          # this is dp[r-1][c] before we clobber it
            dp[c + 1] = 1 + min(dp[c + 1], dp[c], upleft) if matrix[r][c] == '1' else 0
            best = max(best, dp[c + 1])
            upleft = keep
    return best * best

def maximalSquare_two_row(matrix):
    R, C = len(matrix), len(matrix[0])
    prev = [0] * (C + 1)
    best = 0
    for r in range(R):
        cur = [0] * (C + 1)
        for c in range(C):
            if matrix[r][c] == '1':
                cur[c + 1] = 1 + min(prev[c + 1], cur[c], prev[c])
                best = max(best, cur[c + 1])
        prev = cur
    return best * best

import random
random.seed(12)
for _ in range(2000):
    R, C = random.randint(1, 6), random.randint(1, 6)
    M = [[random.choice("01") for _ in range(C)] for _ in range(R)]
    assert maximalSquare_one_row(M) == maximalSquare_two_row(M), M
print("one-row maximal square ok")
```

Two rows is clearer. Know the one-row version exists; write the two-row version.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **LC 1277** *Count Square Submatrices with All Ones* | The same `dp`; the answer is `sum(dp)` — because `dp[r][c] = k` certifies exactly `k` squares ending at that cell (sides 1..k). One-line change, and the "why" is a nice thing to be able to say. |
| **LC 1504** *Count Submatrices With All Ones* (rectangles) | Not squares → per-row histogram + a monotonic stack, or an O(R·C·C) DP. Pattern 10. |
| **LC 764** *Largest Plus Sign* | Four directional run-length tables (up/down/left/right), then `min` of four per cell. Same idea, different shape. |
| **LC 1139** *Largest 1-Bordered Square* | Only the *border* must be 1s → keep horizontal and vertical run-length tables and check the four sides. The `min`-of-three trick does **not** apply, because a bordered square is not self-similar. |
| squares of a **fixed** size k | A 2-D prefix sum answers "is this k×k block all 1s" in O(1) → O(R·C). |
| the largest square with **at most one** 0 | State becomes `dp[r][c][j]`, `j ∈ {0,1}` zeros used. The general escape: add a dimension. |
| maximal square in a matrix of **arbitrary** integers, all equal | Same DP, comparing `M[r][c]` to its three neighbours' values. |

LC 1277 in full, because it is one line and it makes the invariant vivid:

```python
def countSquares(matrix):
    """LC 1277 — dp[r][c] = k means exactly k squares end at (r, c): sides 1..k."""
    R, C = len(matrix), len(matrix[0])
    prev = [0] * (C + 1)
    total = 0
    for r in range(R):
        cur = [0] * (C + 1)
        for c in range(C):
            if matrix[r][c]:
                cur[c + 1] = 1 + min(prev[c + 1], cur[c], prev[c])
                total += cur[c + 1]
        prev = cur
    return total

assert countSquares([[0, 1, 1, 1], [1, 1, 1, 1], [0, 1, 1, 1]]) == 15
assert countSquares([[1, 0, 1], [1, 1, 0], [1, 1, 0]]) == 7

import random
random.seed(13)
for _ in range(1500):                          # brute force: count every all-1 square
    R, C = random.randint(1, 5), random.randint(1, 5)
    M = [[random.randint(0, 1) for _ in range(C)] for _ in range(R)]
    want = sum(1
               for r in range(R) for c in range(C)
               for k in range(1, min(R - r, C - c) + 1)
               if all(M[i][j] for i in range(r, r + k) for j in range(c, c + k)))
    assert countSquares(M) == want, M
print("LC 1277 ok")
```

### 8. Practice — no solutions

- **Entry:** 221 Maximal Square · 1277 Count Square Submatrices with All Ones
- **Core:** 764 Largest Plus Sign · 1139 Largest 1-Bordered Square · 1727 Largest Submatrix With Rearrangements
- **Stretch:** 85 Maximal Rectangle · 1504 Count Submatrices With All Ones · 2201 Count Artifacts That Can Be Extracted

---

## Pattern 10 — Per-row histogram: reduce the grid to a 1-D problem you already solved

### 1. Intuition, no code

Pattern 9 failed on rectangles because a rectangle has two free dimensions. The fix is not a
cleverer 2-D recurrence — it is to **fix one dimension and reuse a 1-D algorithm**.

Fix the bottom row. Any all-1 rectangle whose bottom edge lies on row `r` is exactly a
rectangle in the **histogram** whose bar heights are

> `heights[c] = number of consecutive 1s in column c, ending at row r`.

A bar of height `h` at column `c` says "you can go up `h` rows from `(r,c)` and still be on 1s".
A rectangle with bottom edge on row `r` spanning columns `c1..c2` and height `h` exists exactly
when `min(heights[c1..c2]) ≥ h`. That is *precisely* the largest-rectangle-in-a-histogram
problem, which the monotonic stack solves in O(C).

So the algorithm is: sweep rows, maintain `heights` in O(C) per row (`heights[c] += 1` or reset
to 0), and call the 1-D solver. **O(R·C)** total. The 2-D problem never gets solved; it gets
*converted*.

This is the pattern in its general form: **compose with a solved problem.** The skill being
tested is not inventing the monotonic stack — it is recognising that after fixing the bottom
row you are looking at a histogram.

### 2. Recognition — how to spot it in an unseen problem

Legal when:

- the object you are looking for has a **contiguous vertical extent per column** (so a
  column-height summary is lossless), **and**
- there is a known 1-D algorithm for the "flattened" question.

Cues: "largest rectangle", "count submatrices with all ones", "maximum area of a rectangle
formed by …", "the sides must be parallel to the axes".

**Where it looks applicable and is not:**
- Rectangles with a **non-monotone** predicate — e.g. "the largest rectangle whose sum is ≤ k".
  Heights are meaningless there; you need row-pair compression (Pattern 11) instead.
- **LC 1727** *Largest Submatrix With Rearrangements* looks like the same setup, and it starts
  the same way (per-column heights), but then you may **sort** each row's heights — which is
  legal only because columns can be permuted. Read for that permission.
- Anything where the shape may be rotated or is not axis-aligned.

### 3. Minimal template, derived from the invariant

Two invariants, one per layer.

**Layer 1 (histogram build).** After processing row `r`, `heights[c]` equals the number of
consecutive `'1'`s in column `c` ending at row `r`. That is maintained by
`heights[c] = heights[c] + 1 if row[c] == '1' else 0`, which is the definition read as a
recurrence.

**Layer 2 (largest rectangle in a histogram).** Maintain a stack of bar indices with **strictly
increasing heights**. When a new bar is lower than the stack top, the top bar can no longer
extend right, so its maximal rectangle is finalised now: its width runs from just after the new
stack top to just before the current index.

```python
def largestRectangleArea(heights):
    """Monotonic stack. O(len(heights)) — each index is pushed once and popped once."""
    stack = []                       # indices with strictly increasing heights
    best = 0
    for i, h in enumerate(heights + [0]):        # the sentinel 0 flushes the stack
        while stack and heights[stack[-1]] >= h:
            top = stack.pop()
            left = stack[-1] if stack else -1    # the bar that stopped `top` on the left
            best = max(best, heights[top] * (i - left - 1))
        stack.append(i)
    return best

assert largestRectangleArea([2, 1, 5, 6, 2, 3]) == 10
assert largestRectangleArea([2, 4]) == 4
assert largestRectangleArea([0]) == 0
```

Every choice justified:
- **`+ [0]` sentinel** — without it, bars still on the stack at the end are never finalised.
  Height 0 is below every real bar, so it flushes everything.
- **`>=` not `>`** — with equal heights, popping on `>=` finalises the earlier bar with a width
  that stops short. That is still correct, because the *later* equal bar will be popped with the
  full width. (`>` also works; `>=` pops more often but never loses the maximum.)
- **`i - left - 1`** — the popped bar extends from `left + 1` to `i - 1` inclusive, which is
  `i - left - 1` bars.
- **`left = -1` when the stack is empty** — the bar extends all the way to column 0.

Note the `enumerate(heights + [0])` builds one throwaway list per call; for the LC 85 loop that
is R allocations of C+1 elements, which is fine, but you can hoist it if it matters.

### 4. Worked example — LC 85 *Maximal Rectangle*

**a. Problem.** Given an `R × C` binary matrix of `'0'`/`'1'` characters, find the largest
rectangle containing only `'1'`s and return its **area**. Constraints: `1 <= R, C <= 200`.

**Thought process — what actually goes through your head, in order:**

1. *"Largest **rectangle**."* My first move is to try to reuse LC 221's trick, since the problems
   are adjacent in every list. It fails, and understanding *why* is worth more than the eventual
   solution: a rectangle has two free dimensions, so "the largest rectangle ending at `(r,c)`"
   is not a single number — a 1×7 and a 7×1 both end at the same cell and neither contains the
   other. There is nothing to put in `dp[r][c]`. **Killed by the shape having two degrees of
   freedom.**
2. *Second idea: 2-D prefix sum over all `O(R²C²)` rectangles*, testing "sum equals area" in
   O(1). Correct, and for 200×200 that is 1.6·10⁹ — dead in Python. It also uses none of the
   structure of "all 1s".
3. *Third idea: fix the bottom row.* Every rectangle has exactly one bottom edge, so I can
   partition by it and ask "what is the largest all-1 rectangle whose bottom edge is on row
   `r`?" Now I only need, per column, *how far up the 1s continue* — one number per column.
   That is a **histogram**.
4. *The moment it clicks:* I have seen that histogram question before — LC 84, largest rectangle
   in a histogram, monotonic stack, O(C). So I do not have to invent anything; I have to
   **compose**. The heights update in O(C) per row (`+1` on a 1, reset to 0 on a 0), and the
   1-D solver runs per row. O(R·C) total. The cue, and the transferable habit: **when a 2-D
   object resists, fix one dimension and check whether the residue is a 1-D problem you already
   own.** I then test the 1-D layer separately against its own brute force, because a bug there
   is invisible from the 2-D side.

**b. Brute force.** Enumerate all `O(R²·C²)` rectangles and test each in O(R·C):
**O(R⁴·C⁴)** naively; with a 2-D prefix sum the test is O(1) and it becomes **O(R²·C²)** =
1.6·10⁹ for 200×200. Still too slow, and it does not use the "all 1s" structure at all.

**c. The key observation.** Every rectangle has a **bottom row**. Fixing it turns the 2-D
problem into a 1-D histogram problem, and the histogram itself can be maintained incrementally
in O(C) per row rather than recomputed in O(R·C).

**d. Derivation.** Rectangles partition by bottom row (each has exactly one), so the maximum
over all rectangles is the max over `r` of "the largest rectangle with bottom row `r`", which is
`largestRectangleArea(heights_r)`. Maintain `heights` incrementally. Total O(R·C).

**e. Dry run** on

```
    1 0 1 0 0
    1 0 1 1 1
    1 1 1 1 1
    1 0 0 1 0
```

| row | `heights` after the row | `largestRectangleArea` | why |
|---|---|---|---|
| 0 | `[1,0,1,0,0]` | 1 | tallest single bar is 1 |
| 1 | `[2,0,2,1,1]` | 3 | bars 2..4 at height ≥1 → 1×3; or bar 0 alone → 2 |
| 2 | `[3,1,3,2,2]` | **6** | columns 2..4 at height ≥2 → 2×3 = 6 |
| 3 | `[4,0,0,3,0]` | 4 | bar 0 alone, height 4 |

Answer **6**. Walk the row-2 histogram `[3,1,3,2,2]` through the stack to see the mechanism
(with the sentinel appended, so `i = 5` has `h = 0`):

| i | h | stack before | pops (bar, width, area) | stack after |
|---|---|---|---|---|
| 0 | 3 | `[]` | — | `[0]` |
| 1 | 1 | `[0]` | (h=3, w=1−(−1)−1=1, area 3) | `[1]` |
| 2 | 3 | `[1]` | — | `[1,2]` |
| 3 | 2 | `[1,2]` | (h=3, w=3−1−1=1, area 3) | `[1,3]` |
| 4 | 2 | `[1,3]` | (h=2, w=4−1−1=2, area 4) | `[1,4]` |
| 5 | 0 | `[1,4]` | (h=2, w=5−1−1=3, **area 6**), (h=1, w=5−(−1)−1=5, area 5) | `[5]` |

Maximum 6 ✓ — found at the sentinel flush, which is why the sentinel is not optional.

**f. Code.**

```python
def largestRectangleArea(heights):
    stack = []
    best = 0
    for i, h in enumerate(heights + [0]):
        while stack and heights[stack[-1]] >= h:
            top = stack.pop()
            left = stack[-1] if stack else -1
            best = max(best, heights[top] * (i - left - 1))
        stack.append(i)
    return best

def maximalRectangle(matrix):
    """LC 85 — per-row histogram + monotonic stack."""
    if not matrix or not matrix[0]:
        return 0
    C = len(matrix[0])
    heights = [0] * C
    best = 0
    for row in matrix:
        for c in range(C):
            heights[c] = heights[c] + 1 if row[c] == '1' else 0
        best = max(best, largestRectangleArea(heights))
    return best

def maximalRectangle_bruteforce(M):
    R, C = len(M), len(M[0])
    best = 0
    for r1 in range(R):
        for r2 in range(r1, R):
            for c1 in range(C):
                for c2 in range(c1, C):
                    if all(M[r][c] == '1'
                           for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)):
                        best = max(best, (r2 - r1 + 1) * (c2 - c1 + 1))
    return best

assert largestRectangleArea([2, 1, 5, 6, 2, 3]) == 10
assert maximalRectangle([["1", "0", "1", "0", "0"],
                         ["1", "0", "1", "1", "1"],
                         ["1", "1", "1", "1", "1"],
                         ["1", "0", "0", "1", "0"]]) == 6
assert maximalRectangle([["0"]]) == 0
assert maximalRectangle([["1"]]) == 1

import random
random.seed(14)
for _ in range(1200):
    R, C = random.randint(1, 4), random.randint(1, 4)
    M = [[random.choice("01") for _ in range(C)] for _ in range(R)]
    assert maximalRectangle(M) == maximalRectangle_bruteforce(M), M
for _ in range(4000):                                 # the 1-D layer on its own
    h = [random.randint(0, 6) for _ in range(random.randint(1, 8))]
    want = max(min(h[i:j + 1]) * (j - i + 1) for i in range(len(h)) for j in range(i, len(h)))
    assert largestRectangleArea(h) == want, h
print("LC 85 ok")
```

**g. Complexity.** **Time O(R·C)** — for each of the R rows, updating `heights` is O(C) and the
stack pass is O(C) because each index is pushed exactly once and popped at most once.
**Space O(C)** — the heights array and the stack, each at most C entries. Compare the brute
force: O(R²·C²) even with a prefix sum.

### 5. Correctness / invariant proof

**Layer 1.** By induction, `heights[c]` after row `r` is the length of the maximal run of `'1'`s
in column `c` ending at row `r`: the update adds 1 on a `'1'` (extending the run) and resets to
0 on a `'0'` (no run ends here). ✓

**Layer 1 → 2 bridge.** Claim: an all-1 rectangle with bottom row `r`, columns `c1..c2` and
height `h` exists **iff** `min(heights_r[c1..c2]) ≥ h`. (⇒) Every column of the rectangle has at
least `h` consecutive 1s ending at row `r`. (⇐) If every column in the range has a run of ≥ h
ending at `r`, then rows `r−h+1..r` × columns `c1..c2` are all 1s. ✓ So the maximum-area all-1
rectangle with bottom row `r` equals the maximum-area rectangle under the histogram.

**Layer 2 (the stack).** Invariant: the stack holds indices with strictly increasing heights,
and for each index `j` on the stack, the maximal rectangle of height `heights[j]` extends left
exactly to `(the index below j on the stack) + 1`. When bar `i` arrives with `h < heights[top]`,
`top` cannot extend right past `i−1`, and by the invariant it extends left to `left+1`; so its
maximal rectangle is finalised as `heights[top] * (i - left - 1)`, and no other rectangle of that
height at that bar is missed. Every bar is eventually popped (the sentinel guarantees it), so
every bar's maximal rectangle is considered. Any maximum-area rectangle in the histogram is
bounded above by its shortest bar, and that bar's finalisation considers exactly that width —
so the maximum is found. ∎

The composition is what makes the whole thing airtight: layer 2 is a self-contained, separately
testable function, which is why the code above tests it independently against a brute force.

### 6. Common mistakes, with counterexamples

**M1 — no sentinel.**

```python
def largestRectangleArea(heights):
    stack = []
    best = 0
    for i, h in enumerate(heights + [0]):
        while stack and heights[stack[-1]] >= h:
            top = stack.pop()
            left = stack[-1] if stack else -1
            best = max(best, heights[top] * (i - left - 1))
        stack.append(i)
    return best

def largestRectangleArea_no_sentinel(heights):
    stack = []
    best = 0
    for i, h in enumerate(heights):                  # BUG: nothing flushes the stack
        while stack and heights[stack[-1]] >= h:
            top = stack.pop()
            left = stack[-1] if stack else -1
            best = max(best, heights[top] * (i - left - 1))
        stack.append(i)
    return best

assert largestRectangleArea_no_sentinel([2, 3, 4]) == 0
assert largestRectangleArea([2, 3, 4]) == 6
```

`[2,3,4]` → **0**, correct **6**. An increasing histogram never triggers a pop, so no rectangle
is ever measured. This is the bug that makes LC 84 fail on exactly the inputs people do not
test.

**M2 — resetting `heights` per row instead of accumulating.** Then every rectangle is one row
tall. `[["1"],["1"]]` → 1 instead of 2.

**M3 — `heights[c] += 1` without the reset on `'0'`.** Columns keep growing through gaps:

```python
def largestRectangleArea(heights):
    stack = []
    best = 0
    for i, h in enumerate(heights + [0]):
        while stack and heights[stack[-1]] >= h:
            top = stack.pop()
            left = stack[-1] if stack else -1
            best = max(best, heights[top] * (i - left - 1))
        stack.append(i)
    return best

def maximalRectangle(matrix):
    C = len(matrix[0])
    heights = [0] * C
    best = 0
    for row in matrix:
        for c in range(C):
            heights[c] = heights[c] + 1 if row[c] == '1' else 0
        best = max(best, largestRectangleArea(heights))
    return best

def maximalRectangle_no_reset(matrix):
    C = len(matrix[0])
    heights = [0] * C
    best = 0
    for row in matrix:
        for c in range(C):
            if row[c] == '1':
                heights[c] += 1                       # BUG: no else-reset
        best = max(best, largestRectangleArea(heights))
    return best

M = [["1", "1"], ["0", "0"], ["1", "1"]]
assert maximalRectangle_no_reset(M) == 4
assert maximalRectangle(M) == 2
```

`[["1","1"],["0","0"],["1","1"]]` → **4**, correct **2**. It "welds" the two separated 1-rows
into a 2×2 block that does not exist.

**M4 — width `i - top` instead of `i - left - 1`.** That measures only from the popped bar
rightwards, ignoring the bars to its *left* that are at least as tall.

```python
def largestRectangleArea(heights):
    stack, best = [], 0
    for i, h in enumerate(heights + [0]):
        while stack and heights[stack[-1]] >= h:
            top = stack.pop()
            left = stack[-1] if stack else -1
            best = max(best, heights[top] * (i - left - 1))
        stack.append(i)
    return best

def largestRectangleArea_width_bug(heights):
    stack, best = [], 0
    for i, h in enumerate(heights + [0]):
        while stack and heights[stack[-1]] >= h:
            top = stack.pop()
            best = max(best, heights[top] * (i - top))       # BUG: left edge is `top`
        stack.append(i)
    return best

assert largestRectangleArea_width_bug([2, 2]) == 2
assert largestRectangleArea([2, 2]) == 4
assert largestRectangleArea_width_bug([3, 2]) == 3
assert largestRectangleArea([3, 2]) == 4
```

`[2,2]` → **2**, correct **4**. Note that `[2,1,5,6,2,3]` still gives the right answer with this
bug — another reason to test flat and equal-height histograms, not just the textbook one.

**M5 — using this for a *sum* condition.** "Largest rectangle with sum ≤ k" has no height
summary. Pattern 11.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **LC 84** *Largest Rectangle in Histogram* | The 1-D layer alone. Learn it first; LC 85 is a wrapper. |
| **LC 1504** *Count Submatrices With All Ones* | Same heights, but count instead of max: for each `(r,c)` walk left keeping a running `min` of heights and add it. O(R·C²), which passes; the O(R·C) monotonic-stack version exists and is a good stretch. |
| **LC 1727** *Largest Submatrix With Rearrangements* | Build heights, then **sort each row's heights descending** and take `max(h[i]*(i+1))`. Sorting is legal only because columns may be reordered. |
| **LC 221** squares only | The `min`-of-three DP is simpler — do not use a stack for squares. |
| histogram with **negative** or float heights | The stack argument only needs a total order, so it still works; the "area" formula may not make sense. |
| maximal rectangle of a **given** aspect ratio | Fix the ratio, binary search the size, verify with a 2-D prefix sum. |
| the matrix is **0/1 ints**, not chars | `row[c] == 1`. Read the type from the constraints. |

The O(R·C²) counting variant, verified:

```python
def numSubmat(mat):
    """LC 1504 — for each cell, walk left keeping the running min of heights."""
    R, C = len(mat), len(mat[0])
    heights = [0] * C
    total = 0
    for r in range(R):
        for c in range(C):
            heights[c] = heights[c] + 1 if mat[r][c] else 0
        for c in range(C):
            m = heights[c]
            for c1 in range(c, -1, -1):
                m = min(m, heights[c1])
                if m == 0:
                    break
                total += m               # m rectangles with right edge c, left edge c1
    return total

assert numSubmat([[1, 0, 1], [1, 1, 0], [1, 1, 0]]) == 13
assert numSubmat([[0, 1, 1, 0], [0, 1, 1, 1], [1, 1, 1, 0]]) == 24

import random
random.seed(15)
for _ in range(600):
    R, C = random.randint(1, 4), random.randint(1, 4)
    M = [[random.randint(0, 1) for _ in range(C)] for _ in range(R)]
    want = sum(1
               for r1 in range(R) for r2 in range(r1, R)
               for c1 in range(C) for c2 in range(c1, C)
               if all(M[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)))
    assert numSubmat(M) == want, M
print("LC 1504 ok")
```

**Time O(R·C²)** — for each of the R·C cells, the inner walk is at most C steps.
**Space O(C)**.

### 8. Practice — no solutions

- **Entry:** 84 Largest Rectangle in Histogram · 221 Maximal Square
- **Core:** 85 Maximal Rectangle · 1504 Count Submatrices With All Ones · 1727 Largest Submatrix With Rearrangements
- **Stretch:** 1793 Maximum Score of a Good Subarray · 2818 Apply Operations to Maximize Score · 1856 Maximum Subarray Min-Product

---

## Pattern 11 — Row-pair (or column-pair) compression

### 1. Intuition, no code

Pattern 10 fixed the *bottom row* and got a histogram. This pattern fixes **both** the top and
the bottom row, and gets a plain 1-D array.

Fix rows `r1 ≤ r2`. Collapse the horizontal strip between them into a single array
`col[c] = sum(M[r][c] for r in r1..r2)`. Now every submatrix whose top row is `r1` and bottom
row is `r2` corresponds one-to-one with a **contiguous subarray** of `col`, with the same sum.
The 2-D question has become the 1-D question, and there are `R(R+1)/2` strips.

Two things make this practical:

1. **`col` is maintained incrementally.** Fix `r1`, then let `r2` run downward, adding one row
   into `col` each time: O(C) per strip rather than O(R·C).
2. **The 1-D question is one you know.** "Count subarrays with sum = target" is the prefix-sum
   hash map. "Max subarray sum ≤ k" is prefix sums plus a sorted container. "Max subarray sum"
   is Kadane.

The move to internalise: **a submatrix is a pair (row range, column range). Enumerate one of
them and let a 1-D algorithm handle the other.** Which one you enumerate is a cost decision:
enumerate over the *smaller* dimension.

### 2. Recognition — how to spot it in an unseen problem

Legal when:

- the property of a submatrix depends only on an **aggregate that decomposes by rows** — sum,
  count, XOR — so that collapsing a strip loses nothing, **and**
- `min(R, C)²` × the 1-D cost fits in the budget. With `R, C ≤ 100`–`300` and an O(C) or
  O(C log C) inner solver, it does.

Cues: "number of submatrices that sum to target", "max sum of a rectangle", "submatrix sum
divisible by k", constraints where `R·C ≤ 10⁴` but `R` and `C` are individually small.

**Where it looks applicable and is not:**
- **LC 85** *Maximal Rectangle* — the property is "all 1s", which *does* decompose by rows (the
  strip sum equals its height iff all 1s), so row-pair compression **works**: O(R²·C). But the
  histogram version is O(R·C). Use the better tool; know both.
- Properties that are not row-decomposable, e.g. "the submatrix contains at least one 7" — you
  can encode it as a count, so actually that one does work. A genuine failure: "the submatrix is
  a magic square", which depends on individual cells' arrangement.
- `R` and `C` both large (say 10⁵ × 10⁵ sparse) — `R²` is fatal; you need a completely different
  idea.

### 3. Minimal template, derived from the invariant

**Invariant:** after adding row `r2` into `col`, `col[c] == sum(M[r][c] for r in r1..r2)`.

That is maintained by one `col[c] += M[r2][c]` per column, and it is exactly what makes the
strip's submatrices equal to `col`'s subarrays.

```python
from collections import defaultdict

def count_submatrices_with_sum(M, target):
    R, C = len(M), len(M[0])
    total = 0
    for r1 in range(R):
        col = [0] * C
        for r2 in range(r1, R):
            for c in range(C):                        # extend the strip by one row: O(C)
                col[c] += M[r2][c]
            # ---- 1-D: count subarrays of `col` summing to target -------------
            seen = defaultdict(int)
            seen[0] = 1                               # the empty prefix
            run = 0
            for v in col:
                run += v
                total += seen[run - target]           # prefixes P with run - P == target
                seen[run] += 1
    return total

assert count_submatrices_with_sum([[0, 1, 0], [1, 1, 1], [0, 1, 0]], 0) == 4
```

Note the two-layer structure is deliberate and worth keeping visually separate in an interview:
the outer two loops are *compression*, the inner block is a **1-D algorithm you can name**. If
you cannot name it, you are not ready to write it.

### 4. Worked example — LC 1074 *Number of Submatrices That Sum to Target*

**a. Problem.** Given an `R × C` matrix and an integer `target`, return the number of
**non-empty** submatrices whose sum equals `target`. Two submatrices are different if they
differ in any coordinate (so `(r1,c1,r2,c2)` identifies them). Constraints:
`1 <= R, C <= 100`, `-1000 <= matrix[i][j] <= 1000`, `-10⁸ <= target <= 10⁸`.

**Thought process — what actually goes through your head, in order:**

1. *"Count submatrices summing to target", `R, C ≤ 100`, values can be negative.* The negatives
   matter: they rule out any sliding-window or two-pointer idea, because the sum is not monotone
   in the window. And `R, C ≤ 100` with `R·C ≤ 10⁴` reads like "O(R²·C) is fine, O(R²·C²) is
   not".
2. *First idea: 2-D prefix sum, enumerate all four corners.* O(R²·C²) = 10⁸ in the worst case.
   In C++ that might scrape through; in Python it is minutes. **Killed by the constant, not the
   idea** — and the prefix table it builds is still useful, so I keep it.
3. *Second idea: hash every corner-rectangle sum and look for pairs.* This is me trying to force
   the 1-D "subarray sum equals k" trick directly onto 2-D. It does not work: the difference of
   two corner rectangles is *not* a rectangle unless they share two of their four sides. That
   failed attempt is actually the clue — it tells me the hash trick becomes legal the moment I
   **fix two of the sides**.
4. *The unlock:* fix the left and right columns. Collapse each row of that vertical strip to a
   single number, and now every submatrix with those columns is a contiguous **subarray** of
   that 1-D array with the same sum. "Count subarrays summing to target" is the classic
   prefix-count hash map, O(R) per strip. C²/2 strips × O(R) = O(C²·R). The cue: **when the
   answer ranges over submatrices, enumerate one pair of sides and let a 1-D algorithm handle
   the other pair** — and then, since the cost is `min²·max`, transpose first so the squared
   dimension is the smaller one.

**b. Brute force.** All `O(R²·C²)` submatrices × O(1) each with a 2-D prefix sum:
**O(R²·C²)** = 10⁸ for 100×100, too slow in Python. Without the prefix sum it is O(R³·C³).

**c. The key observation.** Sums decompose by rows: `sum(r1..r2, c1..c2) = Σ_c col[c]` over
`c1..c2` where `col` is the strip sum. So after fixing the row pair, the question "how many
column ranges sum to target" is the classic **subarray-sum-equals-k** problem, solvable in O(C)
with a hash map of prefix counts — instead of O(C²) by enumeration.

That single substitution takes O(R²·C²) down to O(R²·C).

**d. Derivation.** Enumerate `r1`; extend `r2` downward maintaining `col` in O(C); run the
prefix-count algorithm on `col`. Total: `R(R+1)/2` strips × O(C) = O(R²·C).

Pre-computing per-row prefix sums lets you compute the strip in O(1) per column instead of
accumulating, but the accumulation is already O(1) amortised per column per strip, so it buys
nothing. Keep it simple.

**e. Dry run.** `M = [[0,1,0],[1,1,1],[0,1,0]]`, `target = 0`. Answer is 4.

| `r1` | `r2` | `col` | prefix run values (starting 0) | matches found |
|---|---|---|---|---|
| 0 | 0 | `[0,1,0]` | 0, 0, 1, 1 | pairs with equal prefixes: (0,0) at idx0/1 → 1; (1,1) at idx2/3 → 1 → **2** |
| 0 | 1 | `[1,2,1]` | 0, 1, 3, 4 | all distinct → 0 |
| 0 | 2 | `[1,3,1]` | 0, 1, 4, 5 | 0 |
| 1 | 1 | `[1,1,1]` | 0, 1, 2, 3 | 0 |
| 1 | 2 | `[1,2,1]` | 0, 1, 3, 4 | 0 |
| 2 | 2 | `[0,1,0]` | 0, 0, 1, 1 | **2** |
| | | | | **total 4** ✓ |

The four are the single cells `(0,0)`, `(0,2)`, `(2,0)`, `(2,2)`. Row-strip `0..0` finds the
first two: `run` repeats a value, and each repeat means a zero-sum subarray between the two
positions.

**f. Code.**

```python
from collections import defaultdict

def numSubmatrixSumTarget(matrix, target):
    """LC 1074 — column-pair compression + subarray-sum-equals-k."""
    R, C = len(matrix), len(matrix[0])
    # per-row prefix sums so a strip's column sum is one subtraction
    P = [[0] * (C + 1) for _ in range(R)]
    for r in range(R):
        for c in range(C):
            P[r][c + 1] = P[r][c] + matrix[r][c]

    total = 0
    for c1 in range(C):                       # enumerate the COLUMN pair here
        for c2 in range(c1, C):
            seen = defaultdict(int)
            seen[0] = 1
            run = 0
            for r in range(R):
                run += P[r][c2 + 1] - P[r][c1]        # the row-r slice of columns c1..c2
                total += seen[run - target]
                seen[run] += 1
    return total

def numSubmatrixSumTarget_bruteforce(M, t):
    R, C = len(M), len(M[0])
    return sum(1
               for r1 in range(R) for r2 in range(r1, R)
               for c1 in range(C) for c2 in range(c1, C)
               if sum(M[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)) == t)

assert numSubmatrixSumTarget([[0, 1, 0], [1, 1, 1], [0, 1, 0]], 0) == 4
assert numSubmatrixSumTarget([[1, -1], [-1, 1]], 0) == 5
assert numSubmatrixSumTarget([[904]], 0) == 0

import random
random.seed(16)
for _ in range(700):
    R, C = random.randint(1, 4), random.randint(1, 4)
    M = [[random.randint(-2, 2) for _ in range(C)] for _ in range(R)]
    t = random.randint(-2, 2)
    assert numSubmatrixSumTarget(M, t) == numSubmatrixSumTarget_bruteforce(M, t), (M, t)
print("LC 1074 ok")
```

**g. Complexity.** **Time O(C²·R)** — `C(C+1)/2` column pairs, each doing an O(R) pass with O(1)
hash operations; plus O(R·C) to build the row prefixes. Transpose first if `R < C` to get
O(min(R,C)² · max(R,C)). **Space O(R·C)** for the prefix table plus O(R) for the hash map
(at most R+1 distinct running sums).

### 5. Correctness / invariant proof

**Compression is lossless for sums.** For fixed `c1, c2`, define `a_r = Σ_{c1≤c≤c2} M[r][c]`.
Then for any `r1 ≤ r2`, `sum(submatrix) = Σ_{r1≤r≤r2} a_r`. So submatrices with those columns
are in bijection with subarrays of `a`, sum-preserving. ✓

**The 1-D counter is exact.** Let `run_i = a_0 + … + a_{i-1}` (so `run_0 = 0`). A subarray
`a[j..i-1]` sums to `target` iff `run_i − run_j = target` iff `run_j = run_i − target` with
`j < i`. The loop, before inserting `run_i`, counts exactly the number of earlier indices `j`
(including `j = 0`, the empty prefix, which is why `seen[0] = 1` is seeded) with that value. So
each qualifying `(j, i)` pair is counted exactly once. ✓

**No double counting across strips.** Each submatrix has a unique `(c1, c2, r1, r2)`; the outer
loops fix `(c1, c2)` and the inner counter fixes `(r1, r2)` once. ∎

The `seen[0] = 1` seeding is the one line that is always worth stating aloud: it is what makes
subarrays that start at index 0 countable.

### 6. Common mistakes, with counterexamples

**M1 — forgetting `seen[0] = 1`.**

```python
from collections import defaultdict

def numSubmatrixSumTarget(matrix, target):
    R, C = len(matrix), len(matrix[0])
    total = 0
    for c1 in range(C):
        for c2 in range(c1, C):
            seen = defaultdict(int); seen[0] = 1
            run = 0
            for r in range(R):
                run += sum(matrix[r][c] for c in range(c1, c2 + 1))
                total += seen[run - target]
                seen[run] += 1
    return total

def numSubmatrixSumTarget_no_seed(matrix, target):
    R, C = len(matrix), len(matrix[0])
    total = 0
    for c1 in range(C):
        for c2 in range(c1, C):
            seen = defaultdict(int)                    # BUG: missing seen[0] = 1
            run = 0
            for r in range(R):
                run += sum(matrix[r][c] for c in range(c1, c2 + 1))
                total += seen[run - target]
                seen[run] += 1
    return total

M = [[0, 1, 0], [1, 1, 1], [0, 1, 0]]
assert numSubmatrixSumTarget_no_seed(M, 0) == 2
assert numSubmatrixSumTarget(M, 0) == 4
```

`target = 0` on that matrix → **2**, correct **4**. Every submatrix that starts at row 0 is
lost, because its prefix pair is `(run_0 = 0, run_i)` and `run_0` was never inserted.

**M2 — inserting `run` before counting.** Then a zero-length subarray matches whenever
`target == 0`:

```python
from collections import defaultdict

def numSubmatrixSumTarget(matrix, target):
    R, C = len(matrix), len(matrix[0])
    total = 0
    for c1 in range(C):
        for c2 in range(c1, C):
            seen = defaultdict(int); seen[0] = 1
            run = 0
            for r in range(R):
                run += sum(matrix[r][c] for c in range(c1, c2 + 1))
                total += seen[run - target]
                seen[run] += 1
    return total

def numSubmatrix_insert_first(matrix, target):
    R, C = len(matrix), len(matrix[0])
    total = 0
    for c1 in range(C):
        for c2 in range(c1, C):
            seen = defaultdict(int); seen[0] = 1
            run = 0
            for r in range(R):
                run += sum(matrix[r][c] for c in range(c1, c2 + 1))
                seen[run] += 1                         # BUG: insert before count
                total += seen[run - target]
            
    return total

M = [[0, 1, 0], [1, 1, 1], [0, 1, 0]]
assert numSubmatrix_insert_first(M, 0) == 22          # counts empty ranges
assert numSubmatrixSumTarget(M, 0) == 4
```

Returns **22** instead of **4** — every position is paired with itself, so each of the 18
empty ranges is counted as a match. Count first, insert after; the order is what encodes "the
left endpoint is strictly before the right endpoint".

**M3 — enumerating pairs over the larger dimension.** Correct but slower by a factor of
`(max/min)²`. On a 1×10⁴ grid (`R=1, C=10⁴`), pairing over columns is 5·10⁷ strips; pairing
over rows is 1. Always `if R > C: transpose`.

**M4 — using a `set` instead of a `Counter`/`defaultdict(int)`.** Duplicated prefix values must
each contribute. `[[0,0]]` with target 0 has 3 submatrices; a set-based version reports 2.

**M5 — reusing `seen` across strips.** Each `(c1,c2)` is an independent 1-D problem; a shared
map counts submatrices that span different column ranges. Reinitialise inside the loop.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **LC 363** *Max Sum of Rectangle No Larger Than K* | The 1-D question becomes "max subarray sum ≤ k": maintain a **sorted** list of prefix sums and `bisect_left(prefs, run - k)`. O(min²·max·log max). |
| **maximum sum rectangle** (no ≤ k constraint) | The 1-D question is Kadane. O(min²·max), no log. |
| **submatrix sum divisible by k** | The 1-D question is "count subarrays with sum ≡ 0 mod k" → a counter keyed by `run % k`. |
| **LC 1292** *Max side length of a square with sum ≤ threshold* | Squares, not rectangles → 2-D prefix sum + binary search on the side. Different tool. |
| all values are **non-negative** | The 1-D layer can be a sliding window instead of a hash map: O(C) with O(1) space. Watch for this permission — it changes the answer to "which 1-D algorithm". |
| **count** vs **max** | Both work; the 1-D algorithm changes, the compression does not. |
| the matrix is **binary** and you want all-1 submatrices | Compression works (strip sum == height) but the histogram (Pattern 10) is a factor of R faster. |

LC 363, since it is the standard follow-up and the sorted-list detail is where people stall:

```python
from bisect import bisect_left, insort

def maxSumSubmatrix(matrix, k):
    """LC 363 — row-pair compression + 'max subarray sum <= k' via sorted prefixes."""
    R, C = len(matrix), len(matrix[0])
    if R > C:                                   # pair over the SMALLER dimension
        matrix = [list(col) for col in zip(*matrix)]
        R, C = C, R
    best = float('-inf')
    for r1 in range(R):
        colsum = [0] * C
        for r2 in range(r1, R):
            for c in range(C):
                colsum[c] += matrix[r2][c]
            # ---- 1-D: max subarray sum <= k ------------------------------
            prefs = [0]                          # sorted prefix sums seen so far
            run = 0
            for v in colsum:
                run += v
                # want the smallest prefix P with run - P <= k, i.e. P >= run - k
                i = bisect_left(prefs, run - k)
                if i < len(prefs):
                    best = max(best, run - prefs[i])
                insort(prefs, run)
    return best

def maxSumSubmatrix_bruteforce(M, k):
    R, C = len(M), len(M[0])
    best = float('-inf')
    for r1 in range(R):
        for r2 in range(r1, R):
            for c1 in range(C):
                for c2 in range(c1, C):
                    s = sum(M[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1))
                    if s <= k:
                        best = max(best, s)
    return best

assert maxSumSubmatrix([[1, 0, 1], [0, -2, 3]], 2) == 2
assert maxSumSubmatrix([[2, 2, -1]], 3) == 3

import random
random.seed(17)
for _ in range(600):
    R, C = random.randint(1, 4), random.randint(1, 4)
    M = [[random.randint(-4, 4) for _ in range(C)] for _ in range(R)]
    k = random.randint(-4, 4)
    assert maxSumSubmatrix([row[:] for row in M], k) == maxSumSubmatrix_bruteforce(M, k), (M, k)
print("LC 363 ok")
```

**Why `bisect_left(prefs, run - k)`:** we want `max(run − P)` subject to `run − P ≤ k`, i.e.
`P ≥ run − k`. Among prefixes satisfying that, the **smallest** one maximises `run − P`, and
`bisect_left` returns exactly its position. If the index is past the end, no prefix qualifies
for this right endpoint.

**Complexity of LC 363.** **Time O(min(R,C)² · max(R,C) · log max(R,C))** — `min²/2` strips,
each doing `max` insertions into a sorted list. `insort` is O(max) worst case for the memmove
but O(log max) comparisons; in CPython the memmove is C-speed, so it behaves like the log
factor in practice. **Space O(max(R,C))** for the prefix list. (A balanced BST or a
`SortedList` would make it a true O(log) — but `sortedcontainers` is third-party, so `insort`
is the standard-library answer, and saying *why* is the point.)

### 8. Practice — no solutions

- **Entry:** 560 Subarray Sum Equals K *(the 1-D layer — do this first)* · 304 Range Sum Query 2D
- **Core:** 1074 Number of Submatrices That Sum to Target · 363 Max Sum of Rectangle No Larger Than K · 1292 Maximum Side Length of a Square with Sum ≤ Threshold
- **Stretch:** 85 Maximal Rectangle *(compare both reductions)* · 1738 Find Kth Largest XOR Coordinate Value · 3148 Maximum Difference Score in a Grid
---

## Pattern 12 — Multi-source BFS

### 1. Intuition, no code

A BFS from one source labels every cell with its distance from that source. Now suppose you
want, for every cell, the distance to the **nearest** of many sources. The obvious answer —
run one BFS per source and take the min — costs O(S · R · C) for S sources, which is O((R·C)²)
when half the grid is a source.

The trick is a change of viewpoint: **add a virtual super-source connected to every real source
with a zero-cost edge.** BFS from the super-source assigns each cell its distance to the nearest
real source, in one pass. And you do not have to build the virtual node — you just *start the
queue containing all the sources at distance 0*.

Everything BFS guarantees still holds, for the same reason: the queue is still processed in
non-decreasing distance order (it starts with a block of 0s, then a block of 1s, …), so the
first time a cell is dequeued it has its minimum distance.

The second use of the same idea is **simulation of a spread**: rotting oranges, fire, water,
infection. "How many minutes until everything is affected" is "the maximum over cells of the
distance from the nearest source", which is the number of BFS levels. Same algorithm, different
question asked of the same distance field.

### 2. Recognition — how to spot it in an unseen problem

Legal when:

- edges are **unweighted** (or all the same weight), **and**
- you want the **minimum over many sources**, or the number of rounds for a simultaneous spread.

Cues: "distance to the nearest 0", "the nearest gate", "how many minutes until no cell has a
fresh orange", "the shortest distance from any building", "all sources start at the same time".

**Where it looks applicable and is not:**

- **Weighted spread.** If moving into a cell costs a variable amount, BFS is wrong; use
  Dijkstra with all the sources pushed at distance 0 (the multi-source idea survives, the queue
  does not).
- **LC 317** *Shortest Distance from All Buildings* — you want the **sum** of distances to all
  sources, not the min. Multi-source BFS computes the wrong aggregate; you genuinely need one
  BFS per building (and the standard pruning: only start from buildings, accumulate into a
  `total` grid, and require each cell to have been reached by every building).
- Sources that appear over time / a source that must be chosen — that is a different search.

### 3. Minimal template, derived from the invariant

**Invariant:** the queue holds cells in non-decreasing order of their final distance, and every
cell in the queue has already been assigned that final distance.

*Establishing it:* push **all** sources with distance 0 before the first pop. If you push them
lazily (source 2 discovered during BFS from source 1) the order is destroyed.

*Preserving it:* when popping a cell at distance `d`, its unvisited neighbours get `d+1`, which
is ≥ every distance currently in the queue and ≤ `d+1`, so the queue stays sorted. Mark a cell
**when it is enqueued**, never when it is dequeued — otherwise it can enter the queue several
times and the "first pop is final" argument still holds but the work is no longer O(R·C).

```python
from collections import deque
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def multi_source_bfs(R, C, sources, passable):
    """dist[r][c] = number of steps from the nearest source, or -1 if unreachable."""
    dist = [[-1] * C for _ in range(R)]
    q = deque()
    for r, c in sources:                       # ALL sources, before the first pop
        dist[r][c] = 0
        q.append((r, c))
    while q:
        r, c = q.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and dist[nr][nc] < 0 and passable(nr, nc):
                dist[nr][nc] = dist[r][c] + 1  # marked at ENQUEUE time
                q.append((nr, nc))
    return dist

d = multi_source_bfs(3, 3, [(0, 0), (2, 2)], lambda r, c: True)
assert d == [[0, 1, 2], [1, 2, 1], [2, 1, 0]]
```

Two idioms that ride along:

- **Level counting** (`for _ in range(len(q))`) when you want the number of rounds rather than a
  per-cell distance — snapshot the queue length *before* the inner loop, because the loop pushes
  into the same queue.
- **`dist` doubles as `visited`** — `dist[r][c] < 0` is the unvisited test. One array, not two.

### 4. Worked example — LC 542 *01 Matrix*

**a. Problem.** Given an `R × C` binary matrix, return a matrix of the same size where each
entry is the distance from that cell to the nearest `0`, moving 4-directionally. Constraints:
`1 <= R, C <= 10⁴`, `1 <= R·C <= 10⁴`, and there is **at least one 0**.

**Thought process — what actually goes through your head, in order:**

1. *"Distance to the nearest 0", every move costs 1, and `R·C ≤ 10⁴`.* Uniform cost means BFS,
   not Dijkstra. "Nearest" over a **set** of targets is the part that needs thought — a single
   BFS answers "distance from one source", and I have many.
2. *First idea: one BFS per 1-cell, stopping at the first 0.* Correct, and the worst case is a
   grid of all 1s with one 0 in a corner: each of the ~10⁴ searches explores ~10⁴ cells, so 10⁸
   visits. **Killed by the shape of the worst case**, which I construct deliberately rather than
   assuming the average case.
3. *Second idea: Manhattan distance to the nearest 0.* Tempting, because with no walls the graph
   distance *is* the Manhattan distance, and it even passes the samples. I reject it on
   principle: it is correct only by the accident that this particular grid has no impassable
   cells, and the very next problem in this family (Walls and Gates) adds walls and breaks it.
   Also it is O(R·C·Z) with Z zeros, which is not obviously better.
4. *The unlock — invert the query.* Instead of "for this 1, where is the nearest 0", ask "for
   this 0, which cells does it own", and run all the ownership claims **at once**: seed the queue
   with every 0 at distance 0 before the first pop. It is exactly BFS from a virtual super-source
   wired to all the zeros with free edges, and I never have to build that node. The FIFO order
   still processes distances in non-decreasing order, so the first claim on a cell is the closest
   one. The cue: **"minimum over many sources" → put all the sources in the queue.** One pass,
   O(R·C).

**b. Brute force.** For each `1`-cell, BFS until a `0` is found: **O((R·C)²)** worst case
(a grid of all 1s except a single corner 0 — each BFS explores the whole grid). For R·C = 10⁴
that is 10⁸ cell visits. Alternatively, for each 1-cell scan all 0-cells and take the min
Manhattan distance — but that is only correct because 4-directional movement with no obstacles
*is* Manhattan distance; add one wall and it breaks. Say that out loud: **the Manhattan shortcut
is a coincidence of this problem, not a technique.**

**c. The key observation.** All the `0`s are sources of the *same* distance field. Instead of
asking "for this 1, where is the nearest 0", ask "for this 0, which cells does it own" — and
run all the ownership claims at once. The BFS frontier expands from all zeros simultaneously,
and by the FIFO ordering the first claim on a cell is the closest one.

This is the "invert the question" reflex (trick 33) applied to a distance field: reverse the
direction of the query, and many-to-one becomes one-to-many.

**d. Derivation.** Seed the queue with every `0` at distance 0; standard BFS; use `dist` as
`visited`.

**e. Dry run** on `mat = [[0,0,0],[0,1,0],[1,1,1]]`.

Initial queue (row-major over the zeros): `(0,0),(0,1),(0,2),(1,0),(1,2)`, all `dist = 0`.

| pop | new cells assigned | queue after |
|---|---|---|
| (0,0) | — (all neighbours already 0) | `(0,1),(0,2),(1,0),(1,2)` |
| (0,1) | (1,1) ← 1 | `(0,2),(1,0),(1,2),(1,1)` |
| (0,2) | — | `(1,0),(1,2),(1,1)` |
| (1,0) | (2,0) ← 1 | `(1,2),(1,1),(2,0)` |
| (1,2) | (2,2) ← 1 | `(1,1),(2,0),(2,2)` |
| (1,1) | (2,1) ← 2 | `(2,0),(2,2),(2,1)` |
| (2,0) | — | `(2,2),(2,1)` |
| (2,2) | — | `(2,1)` |
| (2,1) | — | `[]` |

Result `[[0,0,0],[0,1,0],[1,2,1]]`. Note (2,1) was reached at distance 2 from (1,1), not
distance 1 — because its 4-neighbours are (1,1) [a 1], (2,0) and (2,2) [both distance 1]. The
FIFO order is what guaranteed that (2,0) and (2,2) got their 1s before (2,1) was considered.

**f. Code.**

```python
from collections import deque

DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def updateMatrix(mat):
    """LC 542 — multi-source BFS from every 0."""
    R, C = len(mat), len(mat[0])
    dist = [[-1] * C for _ in range(R)]
    q = deque()
    for r in range(R):
        for c in range(C):
            if mat[r][c] == 0:
                dist[r][c] = 0
                q.append((r, c))
    while q:
        r, c = q.popleft()
        d = dist[r][c] + 1
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and dist[nr][nc] < 0:
                dist[nr][nc] = d
                q.append((nr, nc))
    return dist

def updateMatrix_bruteforce(mat):
    """One BFS per 1-cell. O((R*C)^2)."""
    R, C = len(mat), len(mat[0])
    out = [[0] * C for _ in range(R)]
    for r in range(R):
        for c in range(C):
            if mat[r][c] == 0:
                continue
            seen = {(r, c)}
            q = deque([(r, c, 0)])
            while q:
                a, b, d = q.popleft()
                if mat[a][b] == 0:
                    out[r][c] = d
                    break
                for dr, dc in DIRS:
                    na, nb = a + dr, b + dc
                    if 0 <= na < R and 0 <= nb < C and (na, nb) not in seen:
                        seen.add((na, nb))
                        q.append((na, nb, d + 1))
    return out

assert updateMatrix([[0, 0, 0], [0, 1, 0], [0, 0, 0]]) == [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
assert updateMatrix([[0, 0, 0], [0, 1, 0], [1, 1, 1]]) == [[0, 0, 0], [0, 1, 0], [1, 2, 1]]

import random
random.seed(20)
for _ in range(800):
    R, C = random.randint(1, 6), random.randint(1, 6)
    m = [[random.randint(0, 1) for _ in range(C)] for _ in range(R)]
    if all(v for row in m for v in row):
        m[0][0] = 0                                   # the problem guarantees a 0 exists
    assert updateMatrix(m) == updateMatrix_bruteforce(m), m
print("LC 542 ok")
```

**g. Complexity.** **Time O(R·C)** — every cell is enqueued at most once (it is marked at
enqueue time and the mark is never cleared), and each dequeue does 4 constant-time neighbour
tests, so the total is at most `4·R·C` edge inspections. **Space O(R·C)** — the `dist` matrix,
plus a queue that holds at most R·C cells.

Contrast: the per-cell BFS is O((R·C)²) — up to R·C searches, each up to O(R·C).

### 5. Correctness / invariant proof

Let `D(v)` be the true distance from `v` to the nearest source.

**Invariant.** At all times the queue contains cells whose assigned `dist` values are
non-decreasing from front to back, and differ by at most 1 between the front and the back.

*Base:* the queue starts with all sources at `dist = 0`. ✓
*Step:* popping a cell with `dist = d` appends cells with `dist = d+1`. Since the front is `d`
and the back is `d` or `d+1`, appending `d+1` keeps the property. ✓

**Claim: when a cell is assigned `dist`, it equals `D`.** Induction on `d`. For `d = 0` the
sources are exactly the cells with `D = 0`. Suppose it holds for all cells assigned `< d+1` and
let `v` be assigned `d+1` when popping `u` with `dist(u) = d = D(u)`. Then `D(v) ≤ D(u)+1 =
d+1`. Suppose `D(v) < d+1`; then `v` has a neighbour `w` with `D(w) = D(v)−1 ≤ d−1`, so `w` was
assigned before the queue reached level `d` (by the invariant, all cells with assigned value
≤ d−1 are popped before any cell with value `d`), and when `w` was popped it would have
assigned `v` a value ≤ `d`, contradicting that `v` was unassigned. Hence `D(v) = d+1`. ∎

**Why "all sources first" matters:** the induction's base case is "the set of cells with
`dist = 0` is exactly the set with `D = 0`". Push the sources lazily and the base case is false.

### 6. Common mistakes, with counterexamples

**M1 — running one BFS per source and letting them overwrite each other.** Correct but
O(S·R·C); the failure is a TLE, not a wrong answer. Say the complexity out loud before writing
it.

**M2 — marking visited at dequeue time instead of enqueue time.**

```python
from collections import deque
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def bfs_mark_on_pop(R, C, sources):
    dist = {}
    q = deque((r, c, 0) for r, c in sources)
    pushes = 0
    while q:
        r, c, d = q.popleft()
        if (r, c) in dist:                        # marked only now
            continue
        dist[(r, c)] = d
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in dist:
                q.append((nr, nc, d + 1))
                pushes += 1
    return dist, pushes

def bfs_mark_on_push(R, C, sources):
    dist = {(r, c): 0 for r, c in sources}
    q = deque(sources)
    pushes = 0
    while q:
        r, c = q.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                q.append((nr, nc))
                pushes += 1
    return dist, pushes

a, pa = bfs_mark_on_pop(30, 30, [(0, 0)])
b, pb = bfs_mark_on_push(30, 30, [(0, 0)])
assert a == b                                     # same answer …
assert (pa, pb) == (1740, 899)                    # … but 1.9x the queue traffic
```

The answers agree — this is a **performance** bug, not a correctness one. On a 30×30 open grid
it already costs 1.9× the pushes (1740 vs 899), and the ratio grows with the branching factor:
swapping in `DIRS8` makes it 3422 vs 899, i.e. 3.8× (and 3.9× on 100×100), because a cell can be
pushed by up to 8 neighbours before any of them pops it. Mark at enqueue.

**M3 — using the Manhattan-distance shortcut when obstacles exist.**

```python
from collections import deque

DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def updateMatrix(mat):
    R, C = len(mat), len(mat[0])
    dist = [[-1] * C for _ in range(R)]
    q = deque()
    for r in range(R):
        for c in range(C):
            if mat[r][c] == 0:
                dist[r][c] = 0
                q.append((r, c))
    while q:
        r, c = q.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and dist[nr][nc] < 0:
                dist[nr][nc] = dist[r][c] + 1
                q.append((nr, nc))
    return dist

def nearest_zero_manhattan(mat):
    R, C = len(mat), len(mat[0])
    zeros = [(r, c) for r in range(R) for c in range(C) if mat[r][c] == 0]
    return [[min(abs(r - zr) + abs(c - zc) for zr, zc in zeros) for c in range(C)]
            for r in range(R)]

m = [[0, 0, 0], [0, 1, 0], [1, 1, 1]]
assert nearest_zero_manhattan(m) == updateMatrix(m)      # no obstacles: it agrees
```

It agrees on LC 542 *because there are no walls* — every cell is passable, so graph distance
equals Manhattan distance. The moment the problem adds a wall (LC 286, LC 1091, LC 317) the
shortcut is wrong, and it will look right on the samples. Do not learn it as a technique.

**M4 — level counting with `len(q)` evaluated inside the loop.**

```python
from collections import deque

DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def levels_wrong(R, C, start):
    q = deque([start]); seen = {start}; d = 0
    while q:
        for _ in range(len(q)):        # `range` is built once per level — this one is FINE
            r, c = q.popleft()
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen:
                    seen.add((nr, nc)); q.append((nr, nc))
        d += 1
    return d

def levels_really_wrong(R, C, start):
    q = deque([start]); seen = {start}; d = 0
    while q:
        i = 0
        while i < len(q):              # BUG: len(q) is re-read as the queue grows
            r, c = q.popleft()
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen:
                    seen.add((nr, nc)); q.append((nr, nc))
            i += 1
        d += 1
    return d

assert levels_wrong(4, 4, (0, 0)) == 7        # 6 steps to the far corner, so 7 levels
assert levels_really_wrong(4, 4, (0, 0)) == 6 # one "level" swallowed part of the next
```

`range(len(q))` is evaluated **once**, so the first version is correct — that is why the idiom
is written that way. The second re-reads `len(q)` on every iteration, so cells pushed *during*
a level are consumed as part of it: on a 4×4 open grid it reports **6** levels instead of
**7**. It always under-counts, and never by a predictable amount, which is the worst kind of
off-by-one.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **LC 994** *Rotting Oranges* | Sources = rotten oranges; answer = number of levels; return −1 if any fresh orange survives. Count `fresh` up front so the check is O(1). |
| **LC 286** *Walls and Gates* | Sources = gates (`0`); walls (`−1`) are impassable; fill `INF` cells in place. |
| **LC 1091** *Shortest Path in Binary Matrix* | One source but **8** directions, and the answer counts *cells*, not steps, so the first level is 1. |
| **LC 130 / 417** | Multi-source flood fill without distances — the sources are the border. → Pattern 13. |
| **LC 317** *Shortest Distance from All Buildings* | **Sum** over sources, not min → one BFS per building into an accumulator grid. Multi-source is the wrong tool. |
| sources appear at different times | Push `(time, r, c)` into a heap, or run BFS in phases. |
| **weighted** cells | Dijkstra seeded with all sources at 0 — the multi-source idea generalises, the FIFO queue does not. |
| the grid is a **torus** | `% R`, `% C` in the neighbour step. Nothing else changes. |

All three of the standard companions, verified:

```python
from collections import deque

DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))
DIRS8 = tuple((dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0))


def orangesRotting(grid):
    """LC 994 — levels of a multi-source BFS."""
    R, C = len(grid), len(grid[0])
    q = deque()
    fresh = 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 2:
                q.append((r, c))
            elif grid[r][c] == 1:
                fresh += 1
    minutes = 0
    while q and fresh:
        for _ in range(len(q)):                   # one whole level per minute
            r, c = q.popleft()
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] == 1:
                    grid[nr][nc] = 2
                    fresh -= 1
                    q.append((nr, nc))
        minutes += 1
    return -1 if fresh else minutes


INF = 2 ** 31 - 1

def wallsAndGates(rooms):
    """LC 286 — sources are the gates; -1 is a wall; fill in place."""
    R, C = len(rooms), len(rooms[0])
    q = deque((r, c) for r in range(R) for c in range(C) if rooms[r][c] == 0)
    while q:
        r, c = q.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and rooms[nr][nc] == INF:
                rooms[nr][nc] = rooms[r][c] + 1
                q.append((nr, nc))
    return rooms


def shortestPathBinaryMatrix(grid):
    """LC 1091 — 8 directions, answer counts cells, visited marked in the grid."""
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return -1
    q = deque([(0, 0)])
    grid[0][0] = 1                                # mark visited in place (destroys the input)
    d = 1
    while q:
        for _ in range(len(q)):
            r, c = q.popleft()
            if r == n - 1 and c == n - 1:
                return d
            for dr, dc in DIRS8:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0:
                    grid[nr][nc] = 1
                    q.append((nr, nc))
        d += 1
    return -1


assert orangesRotting([[2, 1, 1], [1, 1, 0], [0, 1, 1]]) == 4
assert orangesRotting([[2, 1, 1], [0, 1, 1], [1, 0, 1]]) == -1
assert orangesRotting([[0, 2]]) == 0
assert wallsAndGates([[INF, -1, 0, INF], [INF, INF, INF, -1],
                      [INF, -1, INF, -1], [0, -1, INF, INF]]) == \
       [[3, -1, 0, 1], [2, 2, 1, -1], [1, -1, 2, -1], [0, -1, 3, 4]]
assert shortestPathBinaryMatrix([[0, 1], [1, 0]]) == 2
assert shortestPathBinaryMatrix([[0, 0, 0], [1, 1, 0], [1, 1, 0]]) == 4
assert shortestPathBinaryMatrix([[1, 0, 0], [1, 1, 0], [1, 1, 0]]) == -1

import random
random.seed(21)
for _ in range(600):                              # LC 994 against a step-by-step simulator
    R, C = random.randint(1, 4), random.randint(1, 4)
    g = [[random.choice([0, 1, 1, 2]) for _ in range(C)] for _ in range(R)]
    def simulate(g):
        g = [row[:] for row in g]
        t = 0
        while True:
            hits = [(r, c) for r in range(R) for c in range(C) if g[r][c] == 1
                    and any(0 <= r + dr < R and 0 <= c + dc < C and g[r + dr][c + dc] == 2
                            for dr, dc in DIRS)]
            if not hits:
                break
            for r, c in hits:
                g[r][c] = 2
            t += 1
        return -1 if any(v == 1 for row in g for v in row) else t
    assert orangesRotting([row[:] for row in g]) == simulate(g), g
print("LC 994 / 286 / 1091 ok")
```

### 8. Practice — no solutions

- **Entry:** 542 01 Matrix · 994 Rotting Oranges · 1730 Shortest Path to Get Food
- **Core:** 286 Walls and Gates · 1091 Shortest Path in Binary Matrix · 934 Shortest Bridge · 2101 Detonate the Maximum Bombs
- **Stretch:** 317 Shortest Distance from All Buildings · 1926 Nearest Exit from Entrance in Maze · 2258 Escape the Spreading Fire

---

## Pattern 13 — Flood inwards from the border, and invert the question

### 1. Intuition, no code

Some grid questions are stated as a **negative**: "regions that are *not* connected to the
border", "cells that *cannot* escape", "the fire *never* reaches here". Attacking those
directly means, for each region, proving a negative — you must explore the whole region and
confirm that none of its cells touch the border. That is doable, but it needs per-region
bookkeeping (collect the component, check a flag, then go back and rewrite it).

The inversion: **compute the positive complement, then negate.** The cells that *are* connected
to the border are found by one flood fill seeded at the border, with no per-region bookkeeping
at all. Whatever the flood did not reach is the answer.

The second half of the pattern is the same move applied to *direction*. LC 417 asks "from which
cells can water flow to the ocean, going downhill?" — a many-to-few reachability question. Turn
it around: "which cells can the ocean reach, going **uphill**?" That is one flood fill per ocean
from its border, and the answer is the intersection. Reversing the edge direction turns
`R·C` searches into 2.

Both halves are the same underlying idea: **when the question has many sources and one target,
swap them.**

### 2. Recognition — how to spot it in an unseen problem

Legal when:

- the property is *reachability from a distinguished set* (usually the border), and the question
  is about its **complement**; or
- the question is "can each cell reach target T", where T is small and the relation can be
  reversed.

Cues: "surrounded by", "regions that are 4-directionally surrounded", "cannot reach the edge",
"flows to both the Pacific and the Atlantic ocean", "enclosed", "islands that do not touch the
boundary" (LC 1020).

**Where it looks applicable and is not:**
- If the relation is **not reversible in a useful way** — e.g. "can this cell reach a cell with
  value X, moving to strictly larger values" where X-cells are numerous — reversing gains
  nothing.
- If you need *per-region* data (size of the enclosed region, which regions merged), you still
  need component labelling; the border flood only gives you a mask.
- LC 200 *Number of Islands* — no complement, no border. Just components.

### 3. Minimal template, derived from the invariant

**Invariant (LC 130 form):** after the flood, a cell is marked iff there is a 4-connected path
of `'O'`s from it to the border.

Seeded from every border `'O'`, the flood computes exactly that set. The final rewrite is then
mechanical:

```python
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def flood_from_border(board, open_char='O', mark='#'):
    R, C = len(board), len(board[0])
    stack = [(r, c)
             for r in range(R) for c in (0, C - 1) if board[r][c] == open_char]
    stack += [(r, c)
              for c in range(C) for r in (0, R - 1) if board[r][c] == open_char]
    for r, c in stack:
        board[r][c] = mark
    while stack:
        r, c = stack.pop()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and board[nr][nc] == open_char:
                board[nr][nc] = mark
                stack.append((nr, nc))
    return board

b = [["X", "O"], ["O", "X"]]
assert flood_from_border(b) == [["X", "#"], ["#", "X"]]
```

Design notes that are forced, not stylistic:

- **Mark at push time** (the `for r, c in stack: board[r][c] = mark` before the loop, and the
  mark inside): otherwise a cell can be pushed by two neighbours and the stack grows.
- **A `mark` distinct from both input characters** — you need three states (`X`, `O`,
  `O-that-escapes`), and the board only had two. This is the sentinel version of Pattern 4's
  bit-packing; it is safe here precisely because LC 130's alphabet is `{'X','O'}` and `'#'` is
  guaranteed absent. On a matrix of arbitrary integers you would need a separate visited array.
- **Iterative, not recursive.** A 200×200 all-`'O'` board is a 40 000-deep recursion, and
  Python's default limit is 1000. `RecursionError` is a real LC failure mode here.

### 4. Worked example — LC 130 *Surrounded Regions*

**a. Problem.** Given an `R × C` board of `'X'` and `'O'`, capture all regions **4-directionally
surrounded** by `'X'`: flip every `'O'` in such a region to `'X'`. A region is surrounded iff it
does not touch the border. Modify the board **in place**. Constraints: `1 <= R, C <= 200`.

**Thought process — what actually goes through your head, in order:**

1. *"Regions **surrounded** by X"*, defined as "does not touch the border". The property is
   stated as a **negative** — *no* cell of the region reaches the edge — and negatives are
   expensive to verify: I have to look at the whole region before I can conclude anything about
   any of it.
2. *First idea: DFS each `'O'` component, collect its cells in a list, set a `touches_border`
   flag, then go back and flip the list if the flag is false.* This is correct and O(R·C). What
   I dislike is that it is *two-phase per component*: I must store the component, and I must
   remember not to flip while I am still exploring. Both are places where I have made mistakes
   before. **Not rejected for complexity — rejected for bug surface.**
3. *Second idea: flip as I go and undo later.* Strictly worse; now I need a third symbol anyway
   *and* the undo logic. Discarded almost immediately, but it is what makes me realise the third
   symbol is unavoidable, which turns out to be the key to the real solution.
4. *The unlock — compute the complement.* "Surrounded" is exactly "not connected to the border",
   so instead of proving a negative per region, I compute the **positive** — the set of `'O'`s
   reachable from the border — with a single multi-source flood, and then everything the flood
   did not touch is the answer. No components, no flags, no second pass per region. The cue:
   **"the property is 'cannot escape' / 'enclosed' / 'not reachable' → flood the complement and
   negate at the end."** Two more decisions fall out: the flood needs a third symbol (`'#'`)
   because the board only had two, and it must be **iterative**, because a 200×200 all-`'O'`
   board is a 40 000-deep recursion and Python's limit is 1000.

**b. Brute force.** For each unvisited `'O'`, DFS its whole component collecting cells and a
`touches_border` flag; if the flag is false, go back and flip them all. **Time O(R·C)** (each
cell visited once) and **space O(R·C)** for the component lists. Correct and not even slow —
the reason to prefer the inversion is that it removes the per-component storage and the
two-phase logic, which is where the bugs live.

**c. The key observation.** "Surrounded" is the complement of "connected to the border", and
connectivity to the border is a *single* multi-source flood — no components, no flags, no second
pass over each region. It is the same set, computed from the other side.

**d. Derivation.** Flood from every border `'O'`, marking with `'#'`. Then sweep once:
`'#' → 'O'` (it escaped), everything else `→ 'X'` (either it was already `'X'`, or it was an
`'O'` that could not escape).

**e. Dry run** on

```
    X X X X
    X O O X
    X X O X
    X O X X
```

Border `'O'`s: only `(3,1)`. Flood from it — its neighbours are `(2,1) = 'X'`, `(3,0) = 'X'`,
`(3,2) = 'X'` — so the flood covers just `{(3,1)}`, marked `#`:

```
    X X X X
    X O O X
    X X O X
    X # X X
```

Final sweep: `#` → `O`; every other cell → `X`:

```
    X X X X
    X X X X
    X X X X
    X O X X
```

The three interior `'O'`s at `(1,1), (1,2), (2,2)` were captured; the border-touching one
survived. No component was ever enumerated.

**f. Code.**

```python
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def solve(board):
    """LC 130 — in place."""
    if not board or not board[0]:
        return board
    R, C = len(board), len(board[0])
    stack = [(r, c) for r in range(R) for c in (0, C - 1) if board[r][c] == 'O']
    stack += [(r, c) for c in range(C) for r in (0, R - 1) if board[r][c] == 'O']
    for r, c in stack:
        board[r][c] = '#'
    while stack:
        r, c = stack.pop()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and board[nr][nc] == 'O':
                board[nr][nc] = '#'
                stack.append((nr, nc))
    for r in range(R):
        for c in range(C):
            board[r][c] = 'O' if board[r][c] == '#' else 'X'
    return board

def solve_by_components(board):
    """The direct 'prove a negative' version, used as the cross-check."""
    R, C = len(board), len(board[0])
    seen = [[False] * C for _ in range(R)]
    out = [row[:] for row in board]
    for r in range(R):
        for c in range(C):
            if board[r][c] != 'O' or seen[r][c]:
                continue
            comp, stack, touches = [], [(r, c)], False
            seen[r][c] = True
            while stack:
                a, b = stack.pop()
                comp.append((a, b))
                if a in (0, R - 1) or b in (0, C - 1):
                    touches = True
                for dr, dc in DIRS:
                    na, nb = a + dr, b + dc
                    if (0 <= na < R and 0 <= nb < C and board[na][nb] == 'O'
                            and not seen[na][nb]):
                        seen[na][nb] = True
                        stack.append((na, nb))
            if not touches:
                for a, b in comp:
                    out[a][b] = 'X'
    return out

board = [["X", "X", "X", "X"], ["X", "O", "O", "X"],
         ["X", "X", "O", "X"], ["X", "O", "X", "X"]]
assert solve([row[:] for row in board]) == \
       [["X", "X", "X", "X"], ["X", "X", "X", "X"],
        ["X", "X", "X", "X"], ["X", "O", "X", "X"]]
assert solve([["X"]]) == [["X"]]
assert solve([["O"]]) == [["O"]]

import random
random.seed(22)
for _ in range(2000):
    R, C = random.randint(1, 6), random.randint(1, 6)
    b = [[random.choice("OX") for _ in range(C)] for _ in range(R)]
    assert solve([row[:] for row in b]) == solve_by_components(b), b
print("LC 130 ok")
```

**g. Complexity.** **Time O(R·C)** — the border seeding is O(R + C), the flood visits each cell
at most once (it is repainted on the first visit and the `== 'O'` test then fails), and the
final sweep is one pass. **Space O(R·C)** worst case for the stack (an all-`'O'` board pushes
every cell), and O(1) auxiliary beyond that because the marking lives in the board.

### 5. Correctness / invariant proof

**Claim 1.** After the flood, `board[r][c] == '#'` iff the original cell was `'O'` **and** there
is a path of original `'O'`s from `(r,c)` to a border cell.

(⇒) Every `'#'` was written either at seeding (a border `'O'`) or when expanding from a cell
already `'#'` — so by induction there is an `'O'`-path back to a border `'O'`. (⇐) Suppose an
`'O'`-path `v₀ (border) … vₖ = (r,c)` exists. `v₀` is seeded. Inductively, if `vᵢ` is marked it
is pushed exactly once, and when popped it marks every `'O'` neighbour, including `vᵢ₊₁` — unless
`vᵢ₊₁` was already marked, which is the same conclusion. So `vₖ` is marked. ✓

**Claim 2.** The final sweep is correct. `'#'` cells are exactly the escaping `'O'`s → `'O'` ✓.
Every other cell is either an original `'X'` (stays `'X'` ✓) or an `'O'` with no border path,
i.e. a surrounded one, which must become `'X'` ✓. ∎

**LC 417's version** needs one more line of argument. Water flows from `(r,c)` to a neighbour
`n` iff `height[n] ≤ height[(r,c)]`. Reachability of the ocean from `(r,c)` in that relation is
the same as reachability of `(r,c)` from the ocean in the **reverse** relation
`height[n] ≥ height[current]`. Reachability in a reversed graph from a set S is exactly "the set
of vertices that can reach S in the original", which is a standard graph fact, and it is why one
flood per ocean suffices.

### 6. Common mistakes, with counterexamples

**M1 — flipping `'O' → 'X'` during the flood instead of marking.** Then you cannot tell an
originally-`'X'` cell from a captured one, and the final restore is impossible. There must be a
**third** symbol.

**M2 — only seeding the four corners, or seeding `range(1, R-1)`.** Every border cell is a seed,
including all four edges in full:

```python
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def solve(board):
    R, C = len(board), len(board[0])
    stack = [(r, c) for r in range(R) for c in (0, C - 1) if board[r][c] == 'O']
    stack += [(r, c) for c in range(C) for r in (0, R - 1) if board[r][c] == 'O']
    for r, c in stack:
        board[r][c] = '#'
    while stack:
        r, c = stack.pop()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and board[nr][nc] == 'O':
                board[nr][nc] = '#'
                stack.append((nr, nc))
    for r in range(R):
        for c in range(C):
            board[r][c] = 'O' if board[r][c] == '#' else 'X'
    return board

def solve_corners_only(board):
    R, C = len(board), len(board[0])
    stack = [(r, c) for r, c in [(0, 0), (0, C - 1), (R - 1, 0), (R - 1, C - 1)]
             if board[r][c] == 'O']
    for r, c in stack:
        board[r][c] = '#'
    while stack:
        r, c = stack.pop()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and board[nr][nc] == 'O':
                board[nr][nc] = '#'; stack.append((nr, nc))
    for r in range(R):
        for c in range(C):
            board[r][c] = 'O' if board[r][c] == '#' else 'X'
    return board

b = [["X", "O", "X"], ["X", "X", "X"], ["X", "X", "X"]]
assert solve_corners_only([row[:] for row in b]) == \
       [["X", "X", "X"], ["X", "X", "X"], ["X", "X", "X"]]
assert solve([row[:] for row in b]) == \
       [["X", "O", "X"], ["X", "X", "X"], ["X", "X", "X"]]
```

`[["X","O","X"],["X","X","X"],["X","X","X"]]` → the corner-only version captures the `'O'` at
`(0,1)`, giving an all-`'X'` board; the correct answer keeps it, because it is **on** the border.

**M3 — recursive DFS on a large board.**

```python
import sys

DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def solve(board):
    R, C = len(board), len(board[0])
    stack = [(r, c) for r in range(R) for c in (0, C - 1) if board[r][c] == 'O']
    stack += [(r, c) for c in range(C) for r in (0, R - 1) if board[r][c] == 'O']
    for r, c in stack:
        board[r][c] = '#'
    while stack:
        r, c = stack.pop()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and board[nr][nc] == 'O':
                board[nr][nc] = '#'
                stack.append((nr, nc))
    for r in range(R):
        for c in range(C):
            board[r][c] = 'O' if board[r][c] == '#' else 'X'
    return board

def solve_recursive(board):
    R, C = len(board), len(board[0])
    def dfs(r, c):
        if not (0 <= r < R and 0 <= c < C) or board[r][c] != 'O':
            return
        board[r][c] = '#'
        for dr, dc in DIRS:
            dfs(r + dr, c + dc)
    for r in range(R):
        dfs(r, 0); dfs(r, C - 1)
    for c in range(C):
        dfs(0, c); dfs(R - 1, c)
    for r in range(R):
        for c in range(C):
            board[r][c] = 'O' if board[r][c] == '#' else 'X'
    return board

big = [['O'] * 200 for _ in range(200)]           # LC 130's maximum size, all connected
try:
    solve_recursive([row[:] for row in big])
    blew_up = False
except RecursionError:
    blew_up = True
assert blew_up, "expected RecursionError at the default limit"
assert solve([row[:] for row in big]) == big      # the iterative version is fine
print("recursion limit demonstrated:", sys.getrecursionlimit())
```

A 200×200 all-`'O'` board — a legal LC 130 input — raises `RecursionError` at Python's default
limit of 1000 frames. The iterative flood handles it. (`sys.setrecursionlimit(10**6)` "fixes"
it and then risks a C-stack segfault instead; the iterative version is the answer.)

**M4 — for LC 417, running a flood *per cell* downhill.** Correct, O((R·C)²): for a 200×200 grid
that is 1.6·10⁹ cell visits. The reversal makes it O(R·C).

**M5 — for LC 417, using `>` instead of `>=` in the reversed flood.** Water flows to *equal or
lower*, so the reverse relation is *equal or higher*. Using strict `>` loses every plateau:

```python
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def pacificAtlantic(heights):
    R, C = len(heights), len(heights[0])
    def flood(starts, strict):
        seen = set(starts)
        stack = list(starts)
        while stack:
            r, c = stack.pop()
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen:
                    ok = (heights[nr][nc] > heights[r][c] if strict
                          else heights[nr][nc] >= heights[r][c])
                    if ok:
                        seen.add((nr, nc)); stack.append((nr, nc))
        return seen
    def run(strict):
        pac = flood([(r, 0) for r in range(R)] + [(0, c) for c in range(C)], strict)
        atl = flood([(r, C - 1) for r in range(R)] + [(R - 1, c) for c in range(C)], strict)
        return sorted([r, c] for r, c in pac & atl)
    return run(False), run(True)

flat = [[1, 1], [1, 1]]
ok, strict = pacificAtlantic(flat)
assert ok == [[0, 0], [0, 1], [1, 0], [1, 1]]      # every cell of a plateau reaches both oceans
assert strict == [[0, 1], [1, 0]]                  # strict '>' keeps only the two corner cells
```

On the flat grid `[[1,1],[1,1]]` every cell touches both oceans (it is one plateau at sea
level), so the answer is all four cells. The strict version returns only
`[[0,1],[1,0]]` — the two cells that happen to sit on both a Pacific and an Atlantic border —
because no cell can ever step onto an equal-height neighbour. Plateaus are common in these
grids; `>=` is the whole point.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **LC 1020** *Number of Enclaves* | Same border flood; count the surviving 1s instead of flipping. |
| **LC 1254** *Number of Closed Islands* | Border flood removes open islands; then count components among what is left. |
| **LC 417** *Pacific Atlantic* | Two floods (one per ocean), uphill, intersect. |
| **LC 934** *Shortest Bridge* | Flood one island to identify it, then multi-source BFS outward from it. A composition of Patterns 12 and 13. |
| **LC 1905** *Count Sub Islands* | Not a border question — check each island of grid2 against grid1. Do not force the inversion. |
| a *diagonal* connectivity rule | `DIRS8`. The argument is unchanged. |
| the board is huge / streamed | Union-find with a virtual "border" node: union every border `'O'` with it, then any `'O'` whose root is the border node escapes. Same inversion, different machinery. |

LC 417 in its final form:

```python
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def pacificAtlantic(heights):
    """LC 417 — reverse the flow: flood UPHILL from each ocean, intersect."""
    if not heights or not heights[0]:
        return []
    R, C = len(heights), len(heights[0])

    def flood(starts):
        seen = set(starts)
        stack = list(starts)
        while stack:
            r, c = stack.pop()
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if (0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen
                        and heights[nr][nc] >= heights[r][c]):     # uphill or level
                    seen.add((nr, nc))
                    stack.append((nr, nc))
        return seen

    pacific = flood([(r, 0) for r in range(R)] + [(0, c) for c in range(C)])
    atlantic = flood([(r, C - 1) for r in range(R)] + [(R - 1, c) for c in range(C)])
    return sorted([r, c] for r, c in pacific & atlantic)


def pacificAtlantic_bruteforce(h):
    """One downhill flood per cell. O((R*C)^2)."""
    R, C = len(h), len(h[0])
    def reaches(r, c):
        seen, stack, p, a = {(r, c)}, [(r, c)], False, False
        while stack:
            x, y = stack.pop()
            if x == 0 or y == 0: p = True
            if x == R - 1 or y == C - 1: a = True
            for dr, dc in DIRS:
                nx, ny = x + dr, y + dc
                if (0 <= nx < R and 0 <= ny < C and (nx, ny) not in seen
                        and h[nx][ny] <= h[x][y]):
                    seen.add((nx, ny)); stack.append((nx, ny))
        return p and a
    return sorted([r, c] for r in range(R) for c in range(C) if reaches(r, c))


assert pacificAtlantic([[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1],
                        [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]]) == \
       [[0, 4], [1, 3], [1, 4], [2, 2], [3, 0], [3, 1], [4, 0]]
assert pacificAtlantic([[1]]) == [[0, 0]]

import random
random.seed(23)
for _ in range(600):
    R, C = random.randint(1, 5), random.randint(1, 5)
    h = [[random.randint(0, 4) for _ in range(C)] for _ in range(R)]
    assert pacificAtlantic(h) == pacificAtlantic_bruteforce(h), h
print("LC 417 ok")
```

**Time O(R·C)** — two floods, each visiting every cell at most once with 4 constant-time
neighbour tests. **Space O(R·C)** for the two `seen` sets. The brute force is O((R·C)²).

### 8. Practice — no solutions

- **Entry:** 200 Number of Islands *(the plain component version, first)* · 1020 Number of Enclaves
- **Core:** 130 Surrounded Regions · 417 Pacific Atlantic Water Flow · 1254 Number of Closed Islands
- **Stretch:** 934 Shortest Bridge · 1905 Count Sub Islands · 827 Making A Large Island · 2658 Maximum Number of Fish in a Grid

---

## Pattern 14 — Add a dimension to the visited set

### 1. Intuition, no code

BFS on a grid assumes the *only* thing that matters about "where you are" is `(r, c)`. Marking a
cell visited is a claim: *"any later arrival here is no better than this one."*

That claim breaks the moment you carry a **resource**: remaining obstacle-eliminations, a set of
collected keys, a facing direction, a step counter modulo `k`. Arriving at `(r,c)` with 3
eliminations left is genuinely better than arriving with 0, and a plain `visited` set throws the
better one away if the worse one got there first.

The fix is not to abandon BFS. It is to notice that the *state* was never the cell — it is
`(cell, resource)`. Make the visited set a set of those, and BFS is correct again, on a graph
with `R·C·K` nodes instead of `R·C`.

Then one optimisation, which is where the real thinking is: if the resource is **monotone** —
more of it is never worse — you do not need to remember every `(cell, k)` pair. You only need
the **best k seen at each cell**, because a later arrival with `k' ≤ k_best` can do nothing the
earlier arrival could not. That collapses the visited structure back to `R·C` entries while
keeping correctness.

### 2. Recognition — how to spot it in an unseen problem

Reach for it when the statement adds a **budget or a mode** to an otherwise ordinary grid
search:

- "you may eliminate at most `k` obstacles" (LC 1293),
- "collect all the keys; a lock needs its key" (LC 864),
- "you may not turn more than `k` times" / "you keep going until you hit a wall" (direction as
  state),
- "you may make at most `k` moves of type A",
- "the grid changes with a period of `k` steps" (time modulo `k` as state).

Cues: any *number* in the statement that limits an action, plus "shortest".

**Where it looks applicable and is not:**
- If the resource can be **spent and regained arbitrarily**, the state space may be unbounded —
  check that the resource only decreases, or that it is bounded and small.
- If the extra dimension is huge (`k` up to 10⁹), do not add it. Look for the structural
  short-circuit instead — LC 1293's `k >= R+C-3` bound is exactly that.
- If the edges have **varying weights**, this is Dijkstra-on-an-augmented-graph, not BFS →
  Pattern 15. The dimension trick is orthogonal to which search you run.

### 3. Minimal template, derived from the invariant

**Invariant (general form):** `visited` contains a state iff it has already been enqueued, and
BFS pops states in non-decreasing step count — so the first time a *goal* state is popped, its
step count is minimal.

The state is whatever you must know to decide the legal moves. Write that down first, in words,
before any code.

```python
from collections import deque
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def bfs_with_budget(grid, k):
    """Shortest path length with at most k obstacle removals; -1 if impossible."""
    R, C = len(grid), len(grid[0])
    start = (0, 0, k)
    seen = {start}                      # states, not cells
    q = deque([start])
    steps = 0
    while q:
        for _ in range(len(q)):
            r, c, rem = q.popleft()
            if (r, c) == (R - 1, C - 1):
                return steps
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C:
                    nrem = rem - grid[nr][nc]
                    if nrem >= 0 and (nr, nc, nrem) not in seen:
                        seen.add((nr, nc, nrem))
                        q.append((nr, nc, nrem))
        steps += 1
    return -1

assert bfs_with_budget([[0, 0, 0], [1, 1, 0], [0, 0, 0], [0, 1, 1], [0, 0, 0]], 1) == 6
assert bfs_with_budget([[0, 1, 1], [1, 1, 1], [1, 0, 0]], 1) == -1
```

**The monotone collapse.** If `rem` only decreases along a path and "more `rem` is never worse",
replace the set of states by `best[r][c] = the largest rem with which this cell has been
reached`, and only enqueue when you strictly improve it:

```python
from collections import deque
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def bfs_with_budget_collapsed(grid, k):
    R, C = len(grid), len(grid[0])
    best = [[-1] * C for _ in range(R)]
    best[0][0] = k
    q = deque([(0, 0, k)])
    steps = 0
    while q:
        for _ in range(len(q)):
            r, c, rem = q.popleft()
            if (r, c) == (R - 1, C - 1):
                return steps
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C:
                    nrem = rem - grid[nr][nc]
                    if nrem > best[nr][nc]:            # strictly better budget only
                        best[nr][nc] = nrem
                        q.append((nr, nc, nrem))
        steps += 1
    return -1

assert bfs_with_budget_collapsed([[0, 0, 0], [1, 1, 0], [0, 0, 0], [0, 1, 1], [0, 0, 0]], 1) == 6
assert bfs_with_budget_collapsed([[0, 1, 1], [1, 1, 1], [1, 0, 0]], 1) == -1
```

Note `nrem > best[nr][nc]` also subsumes the `nrem >= 0` check when `best` is initialised to
`-1`: a negative budget can never beat `-1`. That is not a trick to be cute; it is one fewer
condition to get wrong.

### 4. Worked example — LC 1293 *Shortest Path in a Grid with Obstacles Elimination*

**a. Problem.** An `R × C` grid of `0` (empty) and `1` (obstacle). Starting at `(0,0)`, moving
4-directionally, reach `(R−1, C−1)` in the fewest steps, and you may **remove at most `k`
obstacles**. Return the number of steps, or `−1`. Constraints: `1 <= R, C <= 40`,
`1 <= k <= R·C`, `grid[0][0] == grid[R-1][C-1] == 0`.

**Thought process — what actually goes through your head, in order:**

1. *"Shortest path" + "you may remove at most k obstacles."* Uniform step cost says BFS. The
   `k` is the interesting word: it is a **budget**, and `1 <= k <= R·C` means it can be as large
   as 1600.
2. *First idea: plain BFS, `visited` by cell, spend an elimination whenever a cell is blocked.*
   Wrong, and instructively so. On `[[0,1,0,1],[0,0,1,0]]` with `k = 1` it returns **−1** where
   the answer is **4**: `(0,1)` is popped first, spends the only elimination, and marks `(1,1)`
   visited *with an empty budget*; when the budget-intact path arrives at `(1,1)` a moment later
   it is refused entry. **Killed because the visited mark asserted something false** — marking a
   cell claims "any later arrival here is no better", and that is simply not true when arrivals
   differ in budget.
3. *Second idea: drop `visited` entirely and let BFS re-enter cells.* Correct in principle and
   catastrophic in practice — without any dominance test the queue explodes exponentially. The
   fix is not "no visited", it is **the right visited**.
4. *The unlock:* the state was never the cell — it is `(cell, remaining budget)`. Make `visited`
   a set of *those* and BFS is correct again, on a graph with `R·C·(k+1)` nodes. Then one more
   observation shrinks it: **budget is monotone** — arriving with more is never worse, provably
   (replay the same moves; every deduction is identical) — so per cell I only need the *best*
   budget ever seen, and the state space collapses back to `R·C`. Finally, the large-`k` case is
   handled structurally rather than by search: a monotone staircase has `R+C−3` interior cells,
   so `k ≥ R+C−3` means the answer is exactly `R+C−2`. The cue: **a number in the statement that
   limits an action → add it to the state; then ask whether it is monotone, and collapse if it
   is.**

**b. Brute force.** Enumerate all paths with backtracking, tracking removals used. Exponential
in `R·C` — a 40×40 grid has astronomically many simple paths. Even memoising on `(r, c, k)`
turns it into the DP/BFS below, so the honest statement is: the brute force is exponential and
the state space is only `R·C·(k+1) ≤ 40·40·1601 ≈ 2.6·10⁶`.

**c. The key observation.** Two, and both matter.

1. **The cell alone is not the state.** A visited-by-cell BFS returns wrong answers, because the
   first arrival may have burned all its budget. The state is `(r, c, k_remaining)`.
2. **The budget is monotone.** If you can finish from `(r,c)` with budget `b`, you can finish
   with any `b' ≥ b` — extra budget is never a liability. So per cell, only the maximum budget
   ever seen matters, and the state space collapses from `R·C·(k+1)` to `R·C`.

**d. Derivation.** BFS over states; visited = `best[r][c]` = max remaining budget seen; enqueue
only on strict improvement; the answer is the level at which a goal state is popped.

Plus the short-circuit: the shortest possible path is a monotone staircase of `R+C−2` steps
visiting `R+C−1` cells, of which the endpoints are guaranteed empty, so at most `R+C−3` can be
obstacles. If `k ≥ R+C−3`, the answer is exactly `R+C−2` and no search is needed.

**e. Dry run** on `grid = [[0,0,0],[1,1,0],[0,0,0],[0,1,1],[0,0,0]]`, `k = 1` (R=5, C=3).
Short-circuit check: `R+C−3 = 5`, `k = 1 < 5`, so we search.

| level | states popped | new states enqueued (`r,c,rem`) |
|---|---|---|
| 0 | (0,0,1) | (0,1,1), (1,0,0) — (1,0,0) spent the budget on the obstacle at (1,0) |
| 1 | (0,1,1), (1,0,0) | (0,2,1), (1,1,0), (2,0,0) |
| 2 | (0,2,1), (1,1,0), (2,0,0) | (1,2,1), (2,1,0), (3,0,0) |
| 3 | (1,2,1), (2,1,0), (3,0,0) | (2,2,1), (4,0,0) |
| 4 | (2,2,1), (4,0,0) | (3,2,0), (2,1,1), (4,1,0) |
| 5 | (3,2,0), (2,1,1), (4,1,0) | (4,2,0), (3,1,0), (2,0,1) |
| 6 | (4,2,0) → **goal** | answer **6** |

Watch cell (2,2). During level 3 the state `(1,2,1)` is popped first and claims it with
`rem = 1`. A moment later, still in level 3, `(2,1,0)` also reaches `(2,2)` — but with `rem = 0`,
which is **not** strictly better than the 1 already recorded, so it is dropped. The surviving
path is the one that kept its budget, and that is exactly the state the plain cell-visited BFS
would have thrown away.

Note also `(2,1,1)` appearing at level 4: cell (2,1) was already reached at level 2 with
`rem = 0`, and is re-enqueued later with `rem = 1`. Re-entering a cell is *normal* here — the
`best` array bounds how often it can happen (at most once per distinct budget value).

**f. Code.**

```python
from collections import deque

DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def shortestPath(grid, k):
    """LC 1293 — BFS over (r, c, remaining k), visited collapsed to the best k per cell."""
    R, C = len(grid), len(grid[0])
    if k >= R + C - 3:                     # a monotone staircase has <= R+C-3 inner cells
        return R + C - 2
    best = [[-1] * C for _ in range(R)]    # best[r][c] = max remaining budget seen here
    best[0][0] = k
    q = deque([(0, 0, k)])
    steps = 0
    while q:
        for _ in range(len(q)):
            r, c, rem = q.popleft()
            if r == R - 1 and c == C - 1:
                return steps
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C:
                    nrem = rem - grid[nr][nc]
                    if nrem > best[nr][nc]:
                        best[nr][nc] = nrem
                        q.append((nr, nc, nrem))
        steps += 1
    return -1

def shortestPath_full_state(grid, k):
    """The uncollapsed reference: visited is the full set of (r, c, rem) states."""
    R, C = len(grid), len(grid[0])
    seen = {(0, 0, k)}
    q = deque([(0, 0, k, 0)])
    while q:
        r, c, rem, d = q.popleft()
        if (r, c) == (R - 1, C - 1):
            return d
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                nrem = rem - grid[nr][nc]
                if nrem >= 0 and (nr, nc, nrem) not in seen:
                    seen.add((nr, nc, nrem))
                    q.append((nr, nc, nrem, d + 1))
    return -1

assert shortestPath([[0, 0, 0], [1, 1, 0], [0, 0, 0], [0, 1, 1], [0, 0, 0]], 1) == 6
assert shortestPath([[0, 1, 1], [1, 1, 1], [1, 0, 0]], 1) == -1
assert shortestPath([[0]], 1) == 0

import random
random.seed(24)
for _ in range(2000):
    R, C = random.randint(1, 5), random.randint(1, 5)
    g = [[random.choice([0, 0, 1]) for _ in range(C)] for _ in range(R)]
    g[0][0] = 0
    g[R - 1][C - 1] = 0
    k = random.randint(0, 3)
    assert shortestPath([row[:] for row in g], k) == shortestPath_full_state(g, k), (g, k)
print("LC 1293 ok")
```

**g. Complexity.** With the collapse: **time O(R·C)** — each cell is enqueued only when its best
budget strictly improves, and a budget can improve at most `k+1` times, so a tight bound is
O(R·C·min(k, R+C)); in practice the monotone frontier makes it near-linear, and the
short-circuit removes the large-`k` case entirely. **Space O(R·C)** for `best` and the queue.
Without the collapse: **time and space O(R·C·k)** — one node per `(cell, budget)`, which for
40×40 and `k = 1600` is 2.6·10⁶ states — still fine, but 1600× more memory than needed.

### 5. Correctness / invariant proof

**Correctness of the state-space BFS.** The augmented graph has vertices `(r, c, rem)` and unit
edges. BFS on a unit-weight graph pops vertices in non-decreasing distance from the source, so
the first pop of any vertex with `(r,c) = goal` gives the minimum number of steps. Every legal
walk in the grid corresponds to exactly one walk in the augmented graph, and vice versa (the
`rem` coordinate is a deterministic function of the walk). ∎

**Correctness of the collapse.** Define the *domination* relation: state `(r, c, a)` dominates
`(r, c, b)` if `a ≥ b`. Claim: if `(r,c,a)` is reachable in `d` steps and `a ≥ b`, then any goal
path from `(r,c,b)` of length `ℓ` has a counterpart from `(r,c,a)` of length `ℓ`. Proof: replay
the same moves; at each step the remaining budget from `a` is at least that from `b`
(the deductions are identical), and it never goes negative because the `b`-run's did not. ✓

Hence, when a state arrives with `nrem ≤ best[nr][nc]`, the already-recorded state dominates it
**and** was recorded at a step count ≤ the current one (BFS order), so discarding the new state
cannot lose an optimal solution. ∎

The domination argument is the *whole* justification, and it is exactly what fails for
non-monotone extra dimensions (e.g. "you must end facing north"): there, no state dominates
another and you must keep them all.

### 6. Common mistakes, with counterexamples

**M1 — visited by cell only.**

```python
from collections import deque
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

from collections import deque

DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def shortestPath(grid, k):
    R, C = len(grid), len(grid[0])
    if k >= R + C - 3:
        return R + C - 2
    best = [[-1] * C for _ in range(R)]
    best[0][0] = k
    q = deque([(0, 0, k)])
    steps = 0
    while q:
        for _ in range(len(q)):
            r, c, rem = q.popleft()
            if r == R - 1 and c == C - 1:
                return steps
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C:
                    nrem = rem - grid[nr][nc]
                    if nrem > best[nr][nc]:
                        best[nr][nc] = nrem
                        q.append((nr, nc, nrem))
        steps += 1
    return -1

def shortestPath_cell_visited(grid, k):
    R, C = len(grid), len(grid[0])
    seen = {(0, 0)}                                  # BUG: budget is not part of the state
    q = deque([(0, 0, k, 0)])
    while q:
        r, c, rem, d = q.popleft()
        if (r, c) == (R - 1, C - 1):
            return d
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen:
                nrem = rem - grid[nr][nc]
                if nrem >= 0:
                    seen.add((nr, nc))
                    q.append((nr, nc, nrem, d + 1))
    return -1

sample = [[0, 0, 0], [1, 1, 0], [0, 0, 0], [0, 1, 1], [0, 0, 0]]
assert shortestPath_cell_visited(sample, 1) == 6    # the LC sample does NOT expose the bug
assert shortestPath(sample, 1) == 6

g = [[0, 1, 0, 1],
     [0, 0, 1, 0]]
assert shortestPath_cell_visited(g, 1) == -1        # wrong
assert shortestPath(g, 1) == 4                      # right: down, right, remove (1,2), right
```

On `[[0,1,0,1],[0,0,1,0]]` with `k = 1` it returns **−1**; the answer is **4**. Trace it:
`(0,0)` expands to `(0,1)` — an obstacle, so the budget is spent — and to `(1,0)` with the budget
intact. `(0,1)` is popped first and marks `(1,1)` visited *with zero budget left*. When `(1,0)`
is popped a moment later, `(1,1)` is already in `seen`, so the budget-intact arrival is refused,
and the only remaining obstacle `(1,2)` can never be removed.

Note the LC 1293 **sample** grid does not expose this — the budget-spending path happens to be
optimal there. That is the usual shape of this bug: it passes the examples.

**M2 — collapsing on the *minimum* budget, or on `>=` instead of `>`.** Using
`if nrem >= best[nr][nc]` re-enqueues equal states forever-ish (it is still finite, but the
queue blows up); using `<` inverts the domination and returns wrong answers. The comparison
direction *is* the domination direction — derive it, do not guess.

**M3 — applying the short-circuit with the wrong bound.**

```python
from collections import deque

DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def shortestPath(grid, k):
    R, C = len(grid), len(grid[0])
    if k >= R + C - 3:
        return R + C - 2
    best = [[-1] * C for _ in range(R)]
    best[0][0] = k
    q = deque([(0, 0, k)])
    steps = 0
    while q:
        for _ in range(len(q)):
            r, c, rem = q.popleft()
            if r == R - 1 and c == C - 1:
                return steps
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C:
                    nrem = rem - grid[nr][nc]
                    if nrem > best[nr][nc]:
                        best[nr][nc] = nrem
                        q.append((nr, nc, nrem))
        steps += 1
    return -1

def shortcut_bound_off_by_one(grid, k):
    R, C = len(grid), len(grid[0])
    if k >= R + C - 2:                    # too weak: never fires when it should
        return R + C - 2
    return None

def shortcut_bound_too_strong(grid, k):
    R, C = len(grid), len(grid[0])
    if k >= R + C - 4:                    # BUG: fires one obstacle too early
        return R + C - 2
    return None

# R = C = 3, so the correct bound is R+C-3 = 3 and the too-strong one is R+C-4 = 2.
# Every cell except the two corners is an obstacle, so any path needs 3 removals.
g = [[0, 1, 1], [1, 1, 1], [1, 1, 0]]
assert shortcut_bound_too_strong(g, 2) == 4
assert shortestPath([row[:] for row in g], 2) == -1      # k = 2 is not enough
assert shortestPath([row[:] for row in g], 3) == 4       # k = 3 is
```

With `k = 2` on `[[0,1,1],[1,1,1],[1,1,0]]` the too-strong short-circuit claims **4**; the true
answer is **−1**, because every path from `(0,0)` to `(2,2)` passes through at least 3 obstacles.
With `k = 3` the answer really is 4. The correct bound counts the `R+C−1` cells on a monotone
staircase minus the two endpoints, which the constraints guarantee are empty: `R+C−3`.

**M4 — forgetting that `k` can exceed what is useful.** `k` up to `R·C` makes the naive state
space `R·C·(R·C+1)`. The collapse and the short-circuit both exist to stop that.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **LC 864** *Shortest Path to Get All Keys* | The resource is a **set** → a bitmask of collected keys. State `(r, c, mask)`, `≤ 6` keys so `mask < 64`. No collapse (set inclusion is a partial order, and BFS on the full state space is only 64× bigger). |
| **LC 1091 / 505** with a turn limit | Add `direction` and `turns_used` to the state. |
| the grid **changes with period p** | Add `t % p` to the state; the graph is `R·C·p` nodes. |
| you may **teleport** at most once | Add a boolean to the state and add teleport edges. |
| **weighted** moves + a budget | Dijkstra over `(r, c, budget)`; the heap key is the cost, the budget is part of the node. → Pattern 15. |
| you must **collect** items in order | The state is `(r, c, next_item_index)`; a chain of BFS runs also works and is often clearer. |
| the resource can be **replenished** | Check boundedness first. If the budget can only go up to `K`, the state space is still `R·C·K`. |

LC 864, the bitmask instance of the same pattern:

```python
from collections import deque

DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def shortestPathAllKeys(grid):
    """LC 864 — state is (r, c, keys bitmask)."""
    R, C = len(grid), len(grid[0])
    start = None
    all_keys = 0
    for r in range(R):
        for c in range(C):
            ch = grid[r][c]
            if ch == '@':
                start = (r, c)
            elif ch.islower():
                all_keys |= 1 << (ord(ch) - ord('a'))
    q = deque([(start[0], start[1], 0)])
    seen = {(start[0], start[1], 0)}
    steps = 0
    while q:
        for _ in range(len(q)):
            r, c, keys = q.popleft()
            if keys == all_keys:
                return steps
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if not (0 <= nr < R and 0 <= nc < C):
                    continue
                ch = grid[nr][nc]
                if ch == '#':
                    continue
                nk = keys
                if ch.islower():
                    nk |= 1 << (ord(ch) - ord('a'))
                elif ch.isupper() and not (keys >> (ord(ch) - ord('A'))) & 1:
                    continue                       # locked, and we lack the key
                if (nr, nc, nk) not in seen:
                    seen.add((nr, nc, nk))
                    q.append((nr, nc, nk))
        steps += 1
    return -1

assert shortestPathAllKeys(["@.a..", "###.#", "b.A.B"]) == 8
assert shortestPathAllKeys(["@..aA", "..B#.", "....b"]) == 6
assert shortestPathAllKeys(["@Aa"]) == -1
print("LC 864 ok")
```

**Time O(R·C·2^K)** where K ≤ 6 is the number of keys — one BFS node per `(cell, key set)`.
**Space** the same. Note there is **no** collapse here: a bigger key set is always at least as
good, so in principle you could keep only maximal key sets per cell, but key sets are only
partially ordered and the full state space is at most 64·R·C anyway.

### 8. Practice — no solutions

- **Entry:** 1091 Shortest Path in Binary Matrix · 1926 Nearest Exit from Entrance in Maze
- **Core:** 1293 Shortest Path in a Grid with Obstacles Elimination · 864 Shortest Path to Get All Keys · 909 Snakes and Ladders
- **Stretch:** 1263 Minimum Moves to Move a Box to Their Target Location · 2258 Escape the Spreading Fire · 847 Shortest Path Visiting All Nodes

---

## Pattern 15 — Weighted grids: bottleneck costs, binary search, and 0-1 BFS

### 1. Intuition, no code

BFS is correct only when every edge costs the same. Once cells carry weights, three different
tools apply, and choosing between them is the skill:

**(a) The cost is a sum, weights ≥ 0 → Dijkstra.** Nothing grid-specific; the neighbour function
replaces the adjacency list.

**(b) The cost is a *bottleneck* — the maximum edge on the path, and you minimise it → Dijkstra
with a modified relaxation.** Replace `dist[u] + w` with `max(dist[u], w)`. Everything about
Dijkstra's proof survives, because the argument only needs the relaxation to be **monotone
non-decreasing** in the path (extending a path never decreases its cost). `max` has that
property just as `+` does with non-negative weights. This is LC 1631 (minimise the maximum
height difference) and LC 778 (minimise the maximum elevation).

**(c) Binary search the answer + a reachability test.** "Is there a path where every edge is
≤ X?" is monotone in X: if it is possible at X it is possible at X+1. So binary search X and
test with a plain flood fill. Slower by a log factor than (b), but the feasibility test is a
BFS you cannot get wrong, and the monotonicity argument is easy to state. Under interview
pressure this is often the better answer.

**(d) Every edge costs 0 or 1 → 0-1 BFS.** A deque: push cost-0 neighbours on the **front**,
cost-1 on the **back**. The deque stays sorted with at most two distinct values, which is
exactly what a priority queue would maintain — but in O(1) per operation instead of O(log n).

### 2. Recognition — how to spot it in an unseen problem

| The statement says | Use |
|---|---|
| "minimise the sum of the values along the path", values ≥ 0 | Dijkstra (a) |
| "minimise the **maximum** difference / the effort / the elevation" | bottleneck Dijkstra (b) or binary search (c) |
| "the minimum time such that you can swim from … to …" | (b) or (c) |
| "each cell has an arrow; changing an arrow costs 1" | 0-1 BFS (d) |
| "all moves cost 1" | plain BFS → Pattern 12 |
| "you roll until you hit a wall" | the *edge* is a whole roll — Dijkstra on contracted edges |

Cues for the bottleneck form: the words "effort", "minimise the maximum", "the path's cost is
the largest …", "capacity", "the weakest link".

**Where it looks applicable and is not:**
- **Negative weights.** Dijkstra is invalid. On a grid with 4-directional movement and a
  negative cycle there is no shortest path at all; with negative weights but no negative cycle
  you need Bellman–Ford. Grid problems rarely do this — but check.
- **LC 64** *Minimum Path Sum* — right/down only, so the graph is a DAG and DP is O(R·C).
  Dijkstra would also be correct and is a log factor slower. Do not reach for the heavy tool.
- **LC 1091** — all edges cost 1, so Dijkstra degenerates to BFS with extra logs.

### 3. Minimal template, derived from the invariant

**Dijkstra's invariant, in the form that shows why `max` works:** when a node is popped, its
recorded cost is final. The proof needs exactly one property of the relaxation `⊕`:

> extending a path never decreases its cost: `cost ⊕ w ≥ cost` for every edge weight `w`.

`+` with `w ≥ 0` has it. `max` has it unconditionally. So both are valid Dijkstra relaxations.

```python
import heapq
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def bottleneck_dijkstra(heights):
    """Minimise the maximum |height difference| along a path from (0,0) to (R-1,C-1)."""
    R, C = len(heights), len(heights[0])
    best = [[float('inf')] * C for _ in range(R)]
    best[0][0] = 0
    pq = [(0, 0, 0)]                                  # (cost so far, r, c)
    while pq:
        e, r, c = heapq.heappop(pq)
        if (r, c) == (R - 1, C - 1):
            return e                                  # first pop of the goal is final
        if e > best[r][c]:
            continue                                  # a stale heap entry
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                ne = max(e, abs(heights[nr][nc] - heights[r][c]))     # MAX, not +
                if ne < best[nr][nc]:
                    best[nr][nc] = ne
                    heapq.heappush(pq, (ne, nr, nc))
    return 0

assert bottleneck_dijkstra([[1, 2, 2], [3, 8, 2], [5, 3, 5]]) == 2
assert bottleneck_dijkstra([[1, 2, 3], [3, 8, 4], [5, 3, 5]]) == 1
```

Three lines that are always the same and always worth stating:
- **`if e > best[r][c]: continue`** — `heapq` has no decrease-key, so you push duplicates and
  skip the stale ones. Without it the algorithm is still correct but does redundant expansions.
- **the early return on popping the goal** — legal exactly because the first pop is final.
- **`best` initialised to `inf`, source to the identity of the relaxation** (0 for both `+` and
  `max` here, since a zero-edge path has cost 0).

### 4. Worked example — LC 1631 *Path With Minimum Effort*

**a. Problem.** An `R × C` grid of heights. You start at `(0,0)` and want to reach
`(R−1,C−1)`, moving 4-directionally. A route's **effort** is the **maximum absolute difference
in heights between two consecutive cells** on it. Return the minimum effort. Constraints:
`1 <= R, C <= 100`, `1 <= heights[i][j] <= 10⁶`.

**Thought process — what actually goes through your head, in order:**

1. *"A route's effort is the **maximum** absolute difference between consecutive cells."* I read
   that twice. The path cost is not a sum — it is a **max**. Everything I know about shortest
   paths assumes additive costs, so my first job is to work out how much of that machinery
   survives. Also: moves are 4-directional, so this is *not* a DP; the move graph has cycles.
2. *First idea: DP like LC 64.* Dead on arrival — with four directions there is no topological
   order, and `dp[r][c]` would depend on cells that depend on it. **Killed by cycles.** (This is
   the exact sentence that separates LC 64 from LC 1631, and it is one line of the statement.)
3. *Second idea: Dijkstra with the effort as an additive cost* — i.e. sum the height differences.
   That is a different objective and it gives different answers: on `[[1,2,2],[3,8,2],[5,3,5]]`
   summing gives **4** (route `1→2→2→2→5`, whose worst single step is 3) while the true minimum
   *maximum* is **2** (route `1→3→5→3→5`, total climb 8). **Killed by optimising the wrong
   functional.**
4. *Two unlocks, and I would mention both.* (a) **Feasibility is monotone in a threshold**: if a
   route exists with every step ≤ X, one exists for every X′ ≥ X. So binary search X and verify
   with a plain flood fill — a solution I can write and defend without thinking hard.
   (b) **Dijkstra does not actually require addition.** Its greedy argument needs only that
   extending a path never *decreases* its cost, and `max(a, w) ≥ a` holds unconditionally — even
   more easily than `a + w ≥ a`, which needs `w ≥ 0`. So replacing the relaxation with
   `max(dist, edge)` is legal and gives O(R·C·log(R·C)). The cue: **"minimise the maximum along
   a path" → bottleneck Dijkstra, or binary search the bottleneck.**

**b. Brute force.** Enumerate all simple paths and take the min of their maxima. Exponential.
Alternative brute force: try every candidate effort value `X` from 0 upward, testing
reachability with a flood fill — **O(R·C·max_height)** = 10⁴ · 10⁶ = 10¹⁰. Correct, far too
slow — but it is the honest first idea, and it *contains* the right one.

**c. The key observation.** Two independent routes out:

1. **Feasibility is monotone in `X`.** If a path exists with all steps ≤ X, the same path works
   for any X′ ≥ X. So the set of feasible X is an up-set, and you can **binary search** it
   instead of scanning: O(log(max height)) flood fills.
2. **The cost function is a bottleneck, and bottlenecks are Dijkstra-compatible.** Extending a
   path never lowers its max, which is the only property Dijkstra's greedy argument needs.

**d. Derivation.**

*Route (c1):* binary search `X` over `[0, max−min]`; `feasible(X)` = "is `(R−1,C−1)` reachable
from `(0,0)` using only steps with `|Δh| ≤ X`", a plain flood fill in O(R·C). Total
**O(R·C·log(max height))**.

*Route (c2):* Dijkstra with `ne = max(e, |Δh|)`. Total **O(R·C·log(R·C))**.

Both are worth knowing. (c1) is easier to defend; (c2) is faster and shows you understand what
Dijkstra actually requires.

**e. Dry run** of the Dijkstra version on `[[1,2,2],[3,8,2],[5,3,5]]` (answer 2):

| pop `(e, r, c)` | relaxations that improve `best` | heap after (sorted) |
|---|---|---|
| (0,0,0) h=1 | (0,1): max(0,\|2−1\|)=1 · (1,0): max(0,\|3−1\|)=2 | (1,0,1), (2,1,0) |
| (1,0,1) h=2 | (0,2): max(1,0)=1 · (1,1): max(1,6)=6 | (1,0,2), (2,1,0), (6,1,1) |
| (1,0,2) h=2 | (1,2): max(1,0)=1 | (1,1,2), (2,1,0), (6,1,1) |
| (1,1,2) h=2 | (2,2): max(1,3)=3 · (1,1): max(1,6)=6 (no improvement) | (2,1,0), (3,2,2), (6,1,1) |
| (2,1,0) h=3 | (2,0): max(2,2)=2 · (1,1): max(2,5)=5 → improves 6→5 | (2,2,0), (3,2,2), (5,1,1), … |
| (2,2,0) h=5 | (2,1): max(2,2)=2 | (2,2,1), (3,2,2), (5,1,1) |
| (2,2,1) h=3 | (2,2): max(2,2)=2 → improves 3→2 | (2,2,2), (3,2,2), (5,1,1) |
| (2,2,2) | **goal popped with e = 2** → answer **2** | |

The path realised is `1 → 3 → 5 → 3 → 5` down the left column and along the bottom: differences
2, 2, 2, 2 — maximum 2. The direct route through the `8` would have cost 6.

**f. Code.**

```python
import heapq
from collections import deque

DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def minimumEffortPath(heights):
    """LC 1631 — Dijkstra with a max-relaxation."""
    R, C = len(heights), len(heights[0])
    best = [[float('inf')] * C for _ in range(R)]
    best[0][0] = 0
    pq = [(0, 0, 0)]
    while pq:
        e, r, c = heapq.heappop(pq)
        if r == R - 1 and c == C - 1:
            return e
        if e > best[r][c]:
            continue
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                ne = max(e, abs(heights[nr][nc] - heights[r][c]))
                if ne < best[nr][nc]:
                    best[nr][nc] = ne
                    heapq.heappush(pq, (ne, nr, nc))
    return 0


def minimumEffortPath_binary_search(heights):
    """LC 1631 — binary search the effort, verify with a flood fill."""
    R, C = len(heights), len(heights[0])

    def feasible(limit):
        seen = [[False] * C for _ in range(R)]
        seen[0][0] = True
        stack = [(0, 0)]
        while stack:
            r, c = stack.pop()
            if r == R - 1 and c == C - 1:
                return True
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if (0 <= nr < R and 0 <= nc < C and not seen[nr][nc]
                        and abs(heights[nr][nc] - heights[r][c]) <= limit):
                    seen[nr][nc] = True
                    stack.append((nr, nc))
        return False

    lo, hi = 0, max(max(row) for row in heights) - min(min(row) for row in heights)
    while lo < hi:                      # smallest feasible limit: the classic lower-bound form
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def minimumEffortPath_bruteforce(h):
    """All simple paths. Tiny grids only."""
    R, C = len(h), len(h[0])
    best = [float('inf')]
    def go(r, c, e, seen):
        if (r, c) == (R - 1, C - 1):
            best[0] = min(best[0], e)
            return
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen:
                go(nr, nc, max(e, abs(h[nr][nc] - h[r][c])), seen | {(nr, nc)})
    go(0, 0, 0, {(0, 0)})
    return best[0]


assert minimumEffortPath([[1, 2, 2], [3, 8, 2], [5, 3, 5]]) == 2
assert minimumEffortPath([[1, 2, 3], [3, 8, 4], [5, 3, 5]]) == 1
assert minimumEffortPath([[1, 2, 1, 1, 1], [1, 2, 1, 2, 1], [1, 2, 1, 2, 1],
                          [1, 2, 1, 2, 1], [1, 1, 1, 2, 1]]) == 0

import random
random.seed(25)
for _ in range(400):
    R, C = random.randint(1, 3), random.randint(1, 3)
    h = [[random.randint(0, 6) for _ in range(C)] for _ in range(R)]
    a = minimumEffortPath(h)
    b = minimumEffortPath_binary_search(h)
    c = minimumEffortPath_bruteforce(h)
    assert a == b == c, (h, a, b, c)
print("LC 1631 ok")
```

**g. Complexity.**

- **Dijkstra: time O(R·C·log(R·C))** — at most 4·R·C pushes (one per improving relaxation, and
  each cell's `best` strictly decreases each time), each `heappush`/`heappop` costing
  O(log(number of heap entries)) = O(log(R·C)). **Space O(R·C)** for `best` and the heap.
- **Binary search: time O(R·C·log(max−min))** — `log(10⁶) ≈ 20` flood fills, each O(R·C).
  **Space O(R·C)**. For `R = C = 100` that is 2·10⁵ cell visits versus Dijkstra's ~10⁴·13 —
  comparable in practice, and the flood fill has a much smaller constant than a heap.

### 5. Correctness / invariant proof

**Dijkstra's invariant:** when a node `u` is popped with key `e`, `e` is the optimal cost to
`u`.

*Proof sketch, stated for a general relaxation `⊕`.* Suppose not; let `u` be the first
counterexample, and let `P` be a strictly better path to `u`. Let `x` be the first node on `P`
not yet finalised, and `y` its predecessor on `P` (finalised, so `best[y]` is optimal, and `y`'s
relaxation already pushed `x` with key `best[y] ⊕ w(y,x)`). Then
`key(x) ≤ best[y] ⊕ w(y,x) ≤ cost(P) < e`, so `x` would have been popped before `u` —
contradiction. The step `best[y] ⊕ w ≤ cost(P)` needs **monotonicity**: extending the prefix of
`P` from `x` to `u` cannot *decrease* the cost. ∎

For `⊕ = +` with `w ≥ 0`: `a + w ≥ a` ✓. For `⊕ = max`: `max(a, w) ≥ a` ✓ with no condition on
`w`. **That is the entire reason the bottleneck version works**, and it is a two-line answer to
"why can you use Dijkstra here?".

**Binary search correctness** needs monotonicity of `feasible`: if a path exists with all steps
≤ X then the same path witnesses X+1. So `feasible` is a step function `False…False True…True`,
and the standard "smallest true" binary search (`while lo < hi: … if feasible(mid): hi = mid
else: lo = mid+1`) converges to its threshold. The upper bound `max − min` is feasible because
every step's difference is at most that. ∎

### 6. Common mistakes, with counterexamples

**M1 — summing instead of taking the max.**

```python
import heapq
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def effort_by_sum(heights):
    R, C = len(heights), len(heights[0])
    best = [[float('inf')] * C for _ in range(R)]
    best[0][0] = 0
    pq = [(0, 0, 0)]
    while pq:
        e, r, c = heapq.heappop(pq)
        if (r, c) == (R - 1, C - 1):
            return e
        if e > best[r][c]:
            continue
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                ne = e + abs(heights[nr][nc] - heights[r][c])       # BUG: sum, not max
                if ne < best[nr][nc]:
                    best[nr][nc] = ne
                    heapq.heappush(pq, (ne, nr, nc))
    return 0

def minimumEffortPath(heights):
    R, C = len(heights), len(heights[0])
    best = [[float('inf')] * C for _ in range(R)]
    best[0][0] = 0
    pq = [(0, 0, 0)]
    while pq:
        e, r, c = heapq.heappop(pq)
        if (r, c) == (R - 1, C - 1):
            return e
        if e > best[r][c]:
            continue
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                ne = max(e, abs(heights[nr][nc] - heights[r][c]))
                if ne < best[nr][nc]:
                    best[nr][nc] = ne
                    heapq.heappush(pq, (ne, nr, nc))
    return 0

h = [[1, 2, 2], [3, 8, 2], [5, 3, 5]]
assert effort_by_sum(h) == 4
assert minimumEffortPath(h) == 2
```

`[[1,2,2],[3,8,2],[5,3,5]]` → **4**, correct **2**. The sum-minimising route is
`1→2→2→2→5` (total climb 1+0+0+3 = 4) whose *worst* step is 3; the effort-minimising route is
`1→3→5→3→5` (total climb 8) whose worst step is 2. Minimising the total and minimising the
maximum are different objectives, and the winner under one is usually not the winner under the
other.

**M2 — dropping the stale-entry check.** `if e > best[r][c]: continue` is not optional for
performance: without it, a cell whose `best` improved three times is expanded three times, and
in adversarial grids the heap grows superlinearly. It is never a correctness bug (the `ne <
best` guard still prevents wrong answers) — say which kind of bug it is.

**M3 — binary searching with `lo = mid` on the true side.**

```python
def bs_infinite_loop_shape(feasible, lo, hi):
    """The shape that hangs: mid rounds down, so lo = mid makes no progress."""
    steps = 0
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid
        else:
            lo = mid                      # BUG: should be mid + 1
        steps += 1
        if steps > 50:
            return "HUNG"
    return lo

assert bs_infinite_loop_shape(lambda x: x >= 3, 0, 10) == "HUNG"
def fixed(feasible, lo, hi):
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(mid): hi = mid
        else: lo = mid + 1
    return lo
assert fixed(lambda x: x >= 3, 0, 10) == 3
```

With `lo=2, hi=3`, `mid = 2`, `feasible(2)` false → `lo = 2` again: infinite loop. Because
`mid` rounds **down**, the false branch must be `mid + 1`.

**M4 — using 0-1 BFS when weights are not in {0,1}.** The deque invariant is "at most two
distinct keys are present"; with a weight of 2 the deque is no longer sorted and the first pop
is not final. Use a heap.

**M5 — treating a `(cost, r, c)` heap entry as if `heapq` compared only the cost.** It compares
tuples lexicographically, so ties fall through to `r` then `c` — harmless here (ints compare
fine) but a `TypeError` the moment an unorderable object is in the third slot. Put a tiebreaker
in yourself if the payload is not comparable.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **LC 778** *Swim in Rising Water* | Identical bottleneck Dijkstra with `max(t, grid[nr][nc])`. Or binary search + flood fill. Or union-find, adding cells in increasing height until start and end connect. |
| **LC 1368** *Minimum Cost to Make at Least One Valid Path* | Edge weights are 0 (follow the arrow) or 1 (change it) → **0-1 BFS**, O(R·C). |
| **LC 505** *The Maze II* | The mover rolls until a wall, so an "edge" is a whole roll and its weight is the number of cells rolled. Dijkstra over roll-endpoints. |
| **LC 407** *Trapping Rain Water II* | A heap over the boundary, expanding inwards — a bottleneck argument again, but the quantity is the water level. |
| **LC 1102** *Path With Maximum Minimum Value* | Maximise the minimum — the mirror bottleneck. Max-heap (negate) with `min(e, value)`. |
| negative weights | Bellman–Ford / SPFA. Say why Dijkstra fails: `a + w ≥ a` is false. |
| you may use at most `k` "free" edges | Combine with Pattern 14: Dijkstra over `(r, c, free_used)`. |

Both companions, verified:

```python
import heapq
from collections import deque

DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def swimInWater(grid):
    """LC 778 — bottleneck Dijkstra: cost of a path is the max cell value on it."""
    n = len(grid)
    best = [[float('inf')] * n for _ in range(n)]
    best[0][0] = grid[0][0]
    pq = [(grid[0][0], 0, 0)]
    while pq:
        t, r, c = heapq.heappop(pq)
        if r == n - 1 and c == n - 1:
            return t
        if t > best[r][c]:
            continue
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n:
                nt = max(t, grid[nr][nc])
                if nt < best[nr][nc]:
                    best[nr][nc] = nt
                    heapq.heappush(pq, (nt, nr, nc))
    return -1


def minCost(grid):
    """LC 1368 — every edge costs 0 (arrow already points there) or 1. 0-1 BFS."""
    R, C = len(grid), len(grid[0])
    ARROW = {1: (0, 1), 2: (0, -1), 3: (1, 0), 4: (-1, 0)}
    INF = float('inf')
    dist = [[INF] * C for _ in range(R)]
    dist[0][0] = 0
    dq = deque([(0, 0)])
    while dq:
        r, c = dq.popleft()
        for k, (dr, dc) in ARROW.items():
            nr, nc = r + dr, c + dc
            if not (0 <= nr < R and 0 <= nc < C):
                continue
            w = 0 if grid[r][c] == k else 1
            if dist[r][c] + w < dist[nr][nc]:
                dist[nr][nc] = dist[r][c] + w
                (dq.appendleft if w == 0 else dq.append)((nr, nc))   # front for 0, back for 1
    return dist[R - 1][C - 1]


def minCost_dijkstra(grid):
    R, C = len(grid), len(grid[0])
    ARROW = {1: (0, 1), 2: (0, -1), 3: (1, 0), 4: (-1, 0)}
    INF = float('inf')
    dist = [[INF] * C for _ in range(R)]
    dist[0][0] = 0
    pq = [(0, 0, 0)]
    while pq:
        d, r, c = heapq.heappop(pq)
        if d > dist[r][c]:
            continue
        for k, (dr, dc) in ARROW.items():
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                w = 0 if grid[r][c] == k else 1
                if d + w < dist[nr][nc]:
                    dist[nr][nc] = d + w
                    heapq.heappush(pq, (d + w, nr, nc))
    return dist[R - 1][C - 1]


assert swimInWater([[0, 2], [1, 3]]) == 3
assert swimInWater([[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16],
                    [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]]) == 16
assert minCost([[1, 1, 1, 1], [2, 2, 2, 2], [1, 1, 1, 1], [2, 2, 2, 2]]) == 3
assert minCost([[1, 1, 3], [3, 2, 2], [1, 1, 4]]) == 0
assert minCost([[1, 2], [4, 3]]) == 1

import random
random.seed(26)
for _ in range(300):                                     # 0-1 BFS against Dijkstra
    R, C = random.randint(1, 5), random.randint(1, 5)
    g = [[random.randint(1, 4) for _ in range(C)] for _ in range(R)]
    assert minCost(g) == minCost_dijkstra(g), g
for _ in range(300):                                     # LC 778 against binary search
    n = random.randint(1, 5)
    vals = list(range(n * n)); random.shuffle(vals)
    g = [vals[r * n:(r + 1) * n] for r in range(n)]
    def ok(t):
        if g[0][0] > t: return False
        seen, st = {(0, 0)}, [(0, 0)]
        while st:
            r, c = st.pop()
            if (r, c) == (n - 1, n - 1): return True
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen and g[nr][nc] <= t:
                    seen.add((nr, nc)); st.append((nr, nc))
        return False
    assert swimInWater(g) == next(t for t in range(n * n) if ok(t)), g
print("LC 778 / 1368 ok")
```

**LC 1368 complexity: time O(R·C)** — 0-1 BFS visits each cell a bounded number of times and
every deque operation is O(1), versus Dijkstra's O(R·C·log(R·C)). **Space O(R·C)**.

And LC 505, where the interesting part is that an *edge* is a whole roll:

```python
import heapq

DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def shortestDistance(maze, start, destination):
    """LC 505 — Dijkstra where one edge = rolling until a wall."""
    R, C = len(maze), len(maze[0])
    dist = {}
    pq = [(0, start[0], start[1])]
    while pq:
        d, r, c = heapq.heappop(pq)
        if (r, c) in dist:                       # already finalised
            continue
        dist[(r, c)] = d
        if [r, c] == destination:
            return d
        for dr, dc in DIRS:
            nr, nc, steps = r, c, 0
            while 0 <= nr + dr < R and 0 <= nc + dc < C and maze[nr + dr][nc + dc] == 0:
                nr += dr; nc += dc; steps += 1
            if (nr, nc) not in dist:
                heapq.heappush(pq, (d + steps, nr, nc))
    return -1

maze = [[0, 0, 1, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 1, 0],
        [1, 1, 0, 1, 1], [0, 0, 0, 0, 0]]
assert shortestDistance(maze, [0, 4], [4, 4]) == 12
assert shortestDistance(maze, [0, 4], [3, 2]) == -1
print("LC 505 ok")
```

**Time O(R·C·max(R,C)·log(R·C))** — each of the R·C stop-cells is finalised once, each expansion
rolls up to `max(R,C)` cells in four directions, and each push costs a log. **Space O(R·C)**.

### 8. Practice — no solutions

- **Entry:** 1091 Shortest Path in Binary Matrix · 1926 Nearest Exit from Entrance in Maze
- **Core:** 1631 Path With Minimum Effort · 778 Swim in Rising Water · 1368 Minimum Cost to Make at Least One Valid Path · 505 The Maze II
- **Stretch:** 407 Trapping Rain Water II · 1102 Path With Maximum Minimum Value · 2258 Escape the Spreading Fire · 787 Cheapest Flights Within K Stops *(the same "extra dimension + weights" combination, off-grid)*

---

## Pattern 16 — Diagonals: index by `r + c` and `r − c`

### 1. Intuition, no code

Rows are indexed by `r`. Columns are indexed by `c`. **Diagonals are indexed by the sum and the
difference.**

- Cells on the same **"/"** diagonal (up-right) all have the same `r + c`. Moving up-right is
  `r−1, c+1`, which leaves the sum unchanged.
- Cells on the same **"\\"** diagonal (down-right) all have the same `r − c`. Moving down-right
  is `r+1, c+1`, which leaves the difference unchanged.

That is the whole pattern, and it converts a class of "walk along the diagonal with four
boundary cases" problems into "bucket by a key". There are `R + C − 1` diagonals in each family;
`r + c` ranges over `0 .. R+C−2` (already a valid list index) and `r − c` ranges over
`−(C−1) .. R−1` (add `C−1` to make it one).

Two uses:

- **Traversal.** Group the cells by their key, then emit group by group. Alternating direction
  is a `reversed()` on alternate groups — not a state machine.
- **Constraints.** "No two queens on a diagonal" is "no two cells share an `r+c`, and no two
  share an `r−c`". Two sets, O(1) membership. Same for "the diagonal is constant" checks
  (LC 766 Toeplitz).

### 2. Recognition — how to spot it in an unseen problem

Cues: "diagonal order", "anti-diagonal", "the diagonal from top-left to bottom-right", "no two
in the same diagonal", "Toeplitz", "the sum of the diagonals", "bottom-left to top-right".

Legal whenever the relation you care about is *"same diagonal"* or *"move along a diagonal"* —
which is exactly the two linear invariants above.

**Where it looks applicable and is not:** LC 54 *Spiral Matrix* is a boundary walk, not a
diagonal one (Pattern 2). And "the largest square of 1s" (LC 221) has diagonals in the picture
but the recurrence is not diagonal-indexed. The test: **does the answer group cells by `r ± c`?**
If not, the trick has nothing to offer.

### 3. Minimal template, derived from the invariant

**Invariant:** `r + c` is constant on a "/" diagonal; `r − c` is constant on a "\\" diagonal.

For a traversal, bucket in row-major order, then note the order *within* a bucket: appending in
increasing `r` means the bucket is stored bottom-left → top-right for "/" diagonals (since
larger `r` with fixed `r+c` means smaller `c`). Wait — larger `r` means *smaller* `c`, so
increasing `r` order is top-right → bottom-left. Reversing a bucket therefore gives
bottom-left → top-right. Derive it once, on paper, for your problem's required direction; do
not memorise which one needs the `reversed`.

```python
def group_by_diagonals(M):
    R, C = len(M), len(M[0])
    up_right = [[] for _ in range(R + C - 1)]     # key r + c
    down_right = [[] for _ in range(R + C - 1)]   # key r - c + (C - 1)
    for r in range(R):
        for c in range(C):
            up_right[r + c].append(M[r][c])
            down_right[r - c + C - 1].append(M[r][c])
    return up_right, down_right

M = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
up_right, down_right = group_by_diagonals(M)
assert up_right   == [[1], [2, 4], [3, 5, 7], [6, 8], [9]]   # each list in increasing r
assert down_right == [[3], [2, 6], [1, 5, 9], [4, 8], [7]]   # index 0 is the top-right corner
assert down_right[3 - 1] == [1, 5, 9]                        # r - c == 0 sits at index C - 1
assert len(up_right) == len(down_right) == 3 + 3 - 1         # R + C - 1 diagonals per family
```

### 4. Worked example — LC 498 *Diagonal Traverse*

**a. Problem.** Given an `R × C` matrix, return all elements in **diagonal order**: start at
`(0,0)` going up-right; when you hit an edge, move one cell and reverse direction; alternate
forever. Constraints: `1 <= R, C <= 10⁴`, `1 <= R·C <= 10⁴`.

**Thought process — what actually goes through your head, in order:**

1. *"Diagonal order", and the walk reverses at the edges.* There is nothing to optimise — the
   output has R·C elements — so this is purely a "can you write it without an off-by-one"
   problem. That reframing matters: I should pick the formulation with the **fewest cases**, not
   the fastest one.
2. *First idea: simulate the walk.* Position, direction flag, and at each step decide whether to
   turn. It is O(1) space and it is the intended solution. The trap is the **corner**: at
   `(0, C−1)` going up-right, *both* "I am on the top row" and "I am on the right column" are
   true, and only one of the two responses is correct (move down). Get the priority backwards and
   on `[[1,2],[3,4]]` the walk steps clean off the grid and raises `IndexError` — while
   surviving on a 1×n and, by luck, on 3×2 and 3×4. **Not rejected, but flagged as the thing I
   will get wrong.**
3. *Second idea: four-boundary bookkeeping, like the spiral.* I try it briefly and abandon it —
   the traversal is not a ring decomposition, so the boundaries do not shrink monotonically and
   the case analysis gets worse, not better.
4. *The unlock:* what is actually constant along one of these diagonals? Moving up-right is
   `(r−1, c+1)`, which leaves `r + c` unchanged. So the traversal is nothing more than *"visit
   the cells in increasing `r + c`, alternating the direction within each group"* — i.e. a
   **bucket sort by `r + c`**, with `reversed()` on alternate buckets. Six lines, zero boundary
   cases, and I only have to check the direction of *one* bucket by hand (`d = 1` emits `2` then
   `4`, i.e. increasing `r`, i.e. not reversed) to fix the parity. The cue: **anything about
   diagonals → the invariants `r + c` and `r − c`.** The cost is O(R·C) extra space instead of
   O(1); I say that trade out loud and let the interviewer pick.

**b. Brute force / obvious approach.** Simulate: keep `(r, c)` and an `up` flag; on each step,
if going up-right, then if `c == C−1` go down (`r += 1`), elif `r == 0` go right (`c += 1`),
else `r -= 1; c += 1`; mirror for the other direction. **O(R·C) time, O(1) extra space** — this
is genuinely fine and is the "intended" solution. Its problem is not complexity, it is that the
**order of the two boundary checks matters** and getting it backwards is a silent bug at the
corners (see M1).

**c. The key observation.** The traversal visits diagonal `0`, then diagonal `1`, …, in order of
`r + c`, and within a diagonal the direction alternates with the parity of `r + c`. So the
"walk" is really "sort by `r+c`, then by `±r`".

**d. Derivation.** Bucket by `r + c` appending in increasing `r`. For even `d` the traversal goes
**up-right**, i.e. decreasing `r`, so emit the bucket reversed. For odd `d` it goes down-left,
i.e. increasing `r`, so emit as stored.

**e. Dry run** on `[[1,2,3],[4,5,6],[7,8,9]]`:

| `d = r+c` | cells (increasing `r`) | parity | emitted |
|---|---|---|---|
| 0 | `[1]` | even → reversed | `1` |
| 1 | `[2, 4]` | odd → as is | `2, 4` |
| 2 | `[3, 5, 7]` | even → reversed | `7, 5, 3` |
| 3 | `[6, 8]` | odd → as is | `6, 8` |
| 4 | `[9]` | even → reversed | `9` |

Output `[1,2,4,7,5,3,6,8,9]` ✓ — the LeetCode sample.

**f. Code.**

```python
def findDiagonalOrder(mat):
    """LC 498 — bucket by r + c, reverse the even buckets."""
    if not mat or not mat[0]:
        return []
    R, C = len(mat), len(mat[0])
    buckets = [[] for _ in range(R + C - 1)]
    for r in range(R):
        for c in range(C):
            buckets[r + c].append(mat[r][c])
    out = []
    for d, b in enumerate(buckets):
        out.extend(reversed(b) if d % 2 == 0 else b)
    return out


def findDiagonalOrder_simulation(mat):
    """The O(1)-space walk, kept as the cross-check."""
    R, C = len(mat), len(mat[0])
    out = []
    r = c = 0
    up = True
    for _ in range(R * C):
        out.append(mat[r][c])
        if up:
            if c == C - 1:                 # hit the right edge FIRST (corner case (0, C-1))
                r += 1; up = False
            elif r == 0:
                c += 1; up = False
            else:
                r -= 1; c += 1
        else:
            if r == R - 1:                 # hit the bottom edge FIRST
                c += 1; up = True
            elif c == 0:
                r += 1; up = True
            else:
                r += 1; c -= 1
    return out


assert findDiagonalOrder([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 2, 4, 7, 5, 3, 6, 8, 9]
assert findDiagonalOrder([[1, 2], [3, 4]]) == [1, 2, 3, 4]
assert findDiagonalOrder([[7]]) == [7]

for R in range(1, 9):
    for C in range(1, 9):
        M = [[r * C + c for c in range(C)] for r in range(R)]
        assert findDiagonalOrder(M) == findDiagonalOrder_simulation(M), (R, C)
print("LC 498 ok")
```

**g. Complexity.** **Time O(R·C)** — one bucket append per cell and one emit per cell.
**Space O(R·C)** for the buckets (plus the output, which is Θ(R·C) anyway). The simulation is
O(R·C) time and **O(1)** auxiliary space — mention the trade: buckets are easier to get right,
the walk is cheaper. On LC's constraints (`R·C ≤ 10⁴`) neither matters.

### 5. Correctness / invariant proof

**Claim.** The required order is exactly: sort cells by `r + c` ascending; within equal `r + c`,
by `r` **descending** if `r+c` is even and **ascending** if odd.

*Proof.* The walk begins at `(0,0)` with `r+c = 0`. Each up-right step `(r,c) → (r−1,c+1)`
preserves `r+c`; each down-left step preserves it too. The only steps that change `r+c` are the
two "turn" steps, `r += 1` and `c += 1`, each of which increases `r+c` by exactly 1. So the walk
visits diagonals in order `0, 1, 2, …, R+C−2` and never returns to one. Within diagonal `d`, the
walk traverses contiguously in one direction: up-right (decreasing `r`) when it entered going
up, down-left (increasing `r`) otherwise. Direction alternates with each diagonal and starts
"up" at `d = 0`, so it is up-right exactly when `d` is even. Finally, every cell of diagonal `d`
is visited, because the walk enters at one end of the diagonal (the boundary cell) and leaves
only when it reaches the other boundary. ∎

That last sentence is the one the boundary-case simulation has to implement correctly and the
bucket version gets for free.

### 6. Common mistakes, with counterexamples

**M1 — checking the boundaries in the wrong order in the simulation.**

```python
def findDiagonalOrder_wrong_priority(mat):
    R, C = len(mat), len(mat[0])
    out = []
    r = c = 0
    up = True
    for _ in range(R * C):
        out.append(mat[r][c])
        if up:
            if r == 0:                     # BUG: checks the top edge before the right edge
                c += 1; up = False
            elif c == C - 1:
                r += 1; up = False
            else:
                r -= 1; c += 1
        else:
            if c == 0:
                r += 1; up = True
            elif r == R - 1:
                c += 1; up = True
            else:
                r += 1; c -= 1
    return out

def findDiagonalOrder(mat):
    R, C = len(mat), len(mat[0])
    buckets = [[] for _ in range(R + C - 1)]
    for r in range(R):
        for c in range(C):
            buckets[r + c].append(mat[r][c])
    out = []
    for d, b in enumerate(buckets):
        out.extend(reversed(b) if d % 2 == 0 else b)
    return out

M = [[1, 2], [3, 4]]
try:
    findDiagonalOrder_wrong_priority(M)
    raise AssertionError("expected the walk to step off the grid")
except IndexError:
    pass
assert findDiagonalOrder(M) == [1, 2, 3, 4]
# it crashes on almost every shape with R > 1 …
for R, C in [(2, 1), (2, 2), (2, 3), (3, 1), (3, 3), (4, 4)]:
    G = [[r * C + c for c in range(C)] for r in range(R)]
    try:
        findDiagonalOrder_wrong_priority(G)
        raise AssertionError((R, C))
    except IndexError:
        pass
# … but is silently fine on a single row, and on 3x2 and 3x4 by luck
for R, C in [(1, 4), (3, 2), (3, 4)]:
    G = [[r * C + c for c in range(C)] for r in range(R)]
    assert findDiagonalOrder_wrong_priority(G) == findDiagonalOrder(G)
```

On `[[1,2],[3,4]]` it raises **`IndexError`**. Trace it: at `(0,1)` **both** conditions hold
(`r == 0` *and* `c == C−1`), and the corner must be resolved by moving **down**. Checking
`r == 0` first moves right instead, and two steps later the walk is at `(2,0)` on a 2-row
matrix. It survives on a single row and, by luck, on 3×2 and 3×4 — so a passing local test
proves nothing. The bucket version cannot express this bug at all, which is the argument for
preferring it when you are not being asked for O(1) space.

**M2 — reversing the odd buckets instead of the even ones.**

```python
def findDiagonalOrder(mat):
    R, C = len(mat), len(mat[0])
    buckets = [[] for _ in range(R + C - 1)]
    for r in range(R):
        for c in range(C):
            buckets[r + c].append(mat[r][c])
    out = []
    for d, b in enumerate(buckets):
        out.extend(reversed(b) if d % 2 == 0 else b)
    return out

def findDiagonalOrder_flipped(mat):
    R, C = len(mat), len(mat[0])
    buckets = [[] for _ in range(R + C - 1)]
    for r in range(R):
        for c in range(C):
            buckets[r + c].append(mat[r][c])
    out = []
    for d, b in enumerate(buckets):
        out.extend(b if d % 2 == 0 else reversed(b))     # BUG: parity flipped
    return out

M = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
assert findDiagonalOrder_flipped(M) == [1, 4, 2, 3, 5, 7, 8, 6, 9]
assert findDiagonalOrder(M) == [1, 2, 4, 7, 5, 3, 6, 8, 9]
```

Gives `[1,4,2,3,5,7,8,6,9]` instead of `[1,2,4,7,5,3,6,8,9]`. The fix is not to memorise the
parity; it is to check `d = 1` by hand: the traversal goes `2` then `4`, i.e. increasing `r`,
i.e. the stored order — so odd buckets are **not** reversed.

**M3 — using `r − c` as a list index without the shift.** `buckets[r - c]` for `r < c` is a
**negative** index, and Python happily wraps it to the end of the list. No exception, and — worse
— no collision either, so the buckets look plausible while being in the wrong *order*:

```python
R, C = 3, 3
M = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]

bad = [[] for _ in range(R + C - 1)]
for r in range(R):
    for c in range(C):
        bad[r - c].append(M[r][c])                    # negative indices wrap silently

good = [[] for _ in range(R + C - 1)]
for r in range(R):
    for c in range(C):
        good[r - c + C - 1].append(M[r][c])           # shifted: index 0 is the top-right

assert bad  == [[1, 5, 9], [4, 8], [7], [3], [2, 6]]  # keys 0, 1, 2, -2, -1 — scrambled
assert good == [[3], [2, 6], [1, 5, 9], [4, 8], [7]]  # keys -2, -1, 0, 1, 2 — in order
assert sorted(map(sorted, bad)) == sorted(map(sorted, good))   # same groups, wrong order

# and with a differently sized bucket list the wrap actually MERGES two diagonals:
R, C = 2, 3
merged = [[] for _ in range(max(R, C))]
for r in range(R):
    for c in range(C):
        merged[r - c].append((r, c))
assert merged[1] == [(0, 2), (1, 0)]      # r-c = -2 and r-c = +1, in one bucket
```

The groups are right but the **order** is `0, 1, 2, −2, −1` instead of `−2, −1, 0, 1, 2`, so any
traversal that walks the buckets in index order emits the diagonals in the wrong order. With a
bucket list of a different length the wrap silently merges unrelated diagonals, as the second
block shows. Add `C − 1`, or use a `defaultdict(list)` and iterate `sorted(keys)`.

**M4 — assuming there are `min(R,C)` diagonals.** There are `R + C − 1`. A 2×5 matrix has 6 "/"
diagonals, not 2.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **LC 1424** *Diagonal Traverse II* (jagged list of lists) | Same buckets keyed by `r + c`; every diagonal goes bottom-left → top-right, so **every** bucket is reversed. Sizes vary, so use a `defaultdict(list)` and iterate `d` from 0 to `max(key)`. |
| **LC 1329** *Sort the Matrix Diagonally* | Bucket by `r − c`, sort each bucket, write back in the same order. |
| **LC 766** *Toeplitz Matrix* | "Every `r − c` diagonal is constant" — one pass comparing `M[r][c] == M[r-1][c-1]`, or a dict keyed by `r − c`. |
| **LC 1572** *Matrix Diagonal Sum* | The two special diagonals `r == c` and `r + c == n − 1`; subtract the centre once if `n` is odd. |
| **LC 2711** *Difference of Number of Distinct Values on Diagonals* | Prefix/suffix distinct counts **along** each `r − c` diagonal. |
| **N-Queens (LC 51 / 52)** | `r + c` and `r − c` as conflict keys in two sets — the diagonal test becomes O(1). → file **17** for the backtracking frame. |
| bishops / diagonal moves on a chessboard | Movement preserves one of the two keys; reachability is "same colour" = `(r + c) % 2`. |

LC 1424 and the N-Queens diagonal marking, both verified:

```python
from collections import defaultdict

def findDiagonalOrder2(nums):
    """LC 1424 — jagged rows; every diagonal runs bottom-left to top-right."""
    buckets = defaultdict(list)
    for r, row in enumerate(nums):
        for c, v in enumerate(row):
            buckets[r + c].append(v)                 # appended in increasing r
    out = []
    for d in range(max(buckets) + 1):
        out.extend(reversed(buckets[d]))             # so reverse for decreasing r
    return out


def solveNQueens(n):
    """LC 51 — the only grid content here is the two diagonal keys."""
    res = []
    cols, diag, anti = set(), set(), set()           # diag: r - c   anti: r + c
    placed = []
    def place(r):
        if r == n:
            res.append(['.' * c + 'Q' + '.' * (n - c - 1) for c in placed])
            return
        for c in range(n):
            if c in cols or (r - c) in diag or (r + c) in anti:
                continue
            cols.add(c); diag.add(r - c); anti.add(r + c); placed.append(c)
            place(r + 1)
            placed.pop(); anti.discard(r + c); diag.discard(r - c); cols.discard(c)
    place(0)
    return res


assert findDiagonalOrder2([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 4, 2, 7, 5, 3, 8, 6, 9]
assert findDiagonalOrder2([[1, 2, 3, 4, 5], [6, 7], [8], [9, 10, 11], [12, 13, 14, 15, 16]]) == \
       [1, 6, 2, 8, 7, 3, 9, 4, 12, 10, 5, 13, 11, 14, 15, 16]

assert [len(solveNQueens(n)) for n in range(1, 9)] == [1, 0, 0, 2, 10, 4, 40, 92]
assert solveNQueens(4) == [[".Q..", "...Q", "Q...", "..Q."],
                           ["..Q.", "Q...", "...Q", ".Q.."]]

import random
random.seed(27)
for _ in range(400):                                  # LC 1424 against an explicit sort
    nums = [[random.randint(0, 9) for _ in range(random.randint(1, 4))]
            for _ in range(random.randint(1, 5))]
    want = [v for _, _, v in sorted((r + c, -r, v)
                                    for r, row in enumerate(nums)
                                    for c, v in enumerate(row))]
    assert findDiagonalOrder2(nums) == want, nums
print("LC 1424 / 51 ok")
```

**LC 1424 complexity: time O(N)** where N is the total number of elements — one append and one
emit each, and `max(buckets)` is O(number of diagonals). **Space O(N)**.
**N-Queens: time O(n!)**-ish with the pruning; the diagonal sets make each placement test O(1)
instead of O(n).

### 8. Practice — no solutions

- **Entry:** 1572 Matrix Diagonal Sum · 766 Toeplitz Matrix · 2643 Row With Maximum Ones
- **Core:** 498 Diagonal Traverse · 1424 Diagonal Traverse II · 1329 Sort the Matrix Diagonally
- **Stretch:** 51 N-Queens · 2711 Difference of Number of Distinct Values on Diagonals · 3000 Maximum Area of Longest Diagonal Rectangle

---

# Part 3 — When to convert a grid into a graph, and when not to

A grid **is** a graph: nodes are cells, edges are the neighbour relation. The question is
whether to *materialise* it — build an adjacency list, or a `DSU` over flattened indices, or an
edge list — or to keep it implicit and compute neighbours on the fly.

**Keep it implicit (the default).** For BFS, DFS, Dijkstra, flood fill and multi-source BFS, the
neighbour function `(r+dr, c+dc) for dr, dc in DIRS` is cheaper than any adjacency list you
could build: it is O(1) per neighbour, allocates nothing, and there is no build phase. Building
an adjacency list for a 300×300 grid means 90 000 lists and ~360 000 tuples, for zero
algorithmic benefit. **If your algorithm only ever asks "what are my neighbours?", do not build
a graph.**

**Materialise when one of these is true:**

| Situation | Why the implicit form fails | What to build |
|---|---|---|
| **Adjacency is not the neighbour relation.** Portals/teleports (LC 1197-style), wormholes, "you may jump to any cell with the same value" (LC 1345). | Neighbours are not `(±1, 0)` and `(0, ±1)`. | An explicit adjacency map, usually `defaultdict(list)`, keyed by the flattened index or by value. |
| **You need union-find** — incremental connectivity (LC 305 *Number of Islands II*), reverse-time deletion (LC 803 *Bricks Falling When Hit*), or "connect components by flipping one cell" (LC 827). | DSU needs integer node ids and an edge list. | `DSU(R*C)`, `union(r*C+c, nr*C+nc)` (trick 6). |
| **You need a minimum spanning tree / Kruskal**, e.g. LC 778 solved by adding cells in increasing height until the corners connect. | Kruskal sorts edges. | An edge list of `(weight, u, v)` with flattened `u`, `v`. |
| **You contract nodes.** LC 505: the "nodes" are the cells where a rolling ball can stop, not all cells. LC 1298-style problems where a region collapses to a single node. | The implicit neighbour function does not know about contraction. | Nodes = stop-cells; edges computed by rolling. |
| **The graph is queried many times with different sources**, and the neighbour computation is expensive (e.g. involves a scan). | Recomputation dominates. | Precompute adjacency once. |
| **You need graph algorithms with no grid shortcut** — SCCs, topological sort on a derived DAG, matching (LC 1349 *Maximum Students Taking Exam* is bipartite-matching-shaped, though bitmask DP is the usual answer). | The algorithms are written against adjacency structures. | Whatever that algorithm needs. |

**A worked contrast: LC 200 *Number of Islands* two ways.** Both are O(R·C); the DSU version
exists only because it *extends* to LC 305 (islands added one at a time), where DFS would mean
re-running the whole scan per query.

```python
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))

class DSU:
    def __init__(self, n):
        self.p = list(range(n))
        self.rank = [0] * n
        self.count = n
    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]        # path halving
            x = self.p[x]
        return x
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.p[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        self.count -= 1
        return True


def numIslands_dfs(grid):
    """The default. No graph is built."""
    R, C = len(grid), len(grid[0])
    seen = [[False] * C for _ in range(R)]
    n = 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] != '1' or seen[r][c]:
                continue
            n += 1
            stack = [(r, c)]
            seen[r][c] = True
            while stack:
                a, b = stack.pop()
                for dr, dc in DIRS:
                    na, nb = a + dr, b + dc
                    if (0 <= na < R and 0 <= nb < C and grid[na][nb] == '1'
                            and not seen[na][nb]):
                        seen[na][nb] = True
                        stack.append((na, nb))
    return n


def numIslands_dsu(grid):
    """Flatten (r, c) -> r*C + c so DSU can index it. Only worth it if you need DSU."""
    R, C = len(grid), len(grid[0])
    dsu = DSU(R * C)
    water = sum(1 for row in grid for v in row if v == '0')
    for r in range(R):
        for c in range(C):
            if grid[r][c] != '1':
                continue
            for dr, dc in ((0, 1), (1, 0)):          # right + down covers every edge once
                nr, nc = r + dr, c + dc
                if nr < R and nc < C and grid[nr][nc] == '1':
                    dsu.union(r * C + c, nr * C + nc)
    return dsu.count - water


g = [["1", "1", "0", "0", "0"], ["1", "1", "0", "0", "0"],
     ["0", "0", "1", "0", "0"], ["0", "0", "0", "1", "1"]]
assert numIslands_dfs(g) == numIslands_dsu(g) == 3

import random
random.seed(28)
for _ in range(2000):
    R, C = random.randint(1, 6), random.randint(1, 6)
    grid = [[random.choice("01") for _ in range(C)] for _ in range(R)]
    assert numIslands_dfs(grid) == numIslands_dsu(grid), grid
print("LC 200 both ways ok")
```

Note `for dr, dc in ((0,1),(1,0))` in the DSU version: each undirected edge only needs to be
unioned once, and right+down covers every horizontal and vertical adjacency exactly once. That
halves the union calls, and `nr < R and nc < C` suffices as the bounds test because `nr, nc` are
never negative here — one of the few places where dropping the `0 <=` half is *provably* safe,
and it is worth being able to say why.

**The honest summary.** Ninety percent of grid problems want the implicit form. The signal for
materialising is almost always one of: *union-find*, *non-local edges*, or *node contraction*.
If you cannot name which one applies, do not build the graph.

---

# End of file

## Pattern → signal summary

| # | Pattern | Signal in the statement | Core move | Cost |
|---|---|---|---|---|
| 1 | Compose reflections | "rotate 90°", "in place" | transpose, then reverse each row | O(n²) time, O(1) space |
| 2 | Four-boundary walk | "spiral", "layer by layer" | shrink `top/bot/left/right`, guard legs 3 and 4 | O(R·C) time, O(1) space |
| 3 | Grid as its own marker array | "O(1) extra space" on a row/column task | row 0 and col 0 hold the flags; one scalar for the shared cell | O(R·C) time, O(1) space |
| 4 | Two states in one cell | "simultaneous update", "in place" | bit 0 = old, bit 1 = new; read `&1`, write `\|=2`, sweep `>>=1` | O(R·C) time, O(1) space |
| 5 | Staircase search | "sorted rows **and** columns" | start top-right; `>` drops a column, `<` drops a row | O(R + C) time |
| 6 | 2-D prefix sums | "sum of a submatrix", many queries | inclusion–exclusion on a padded table | O(R·C) build, O(1) query |
| 7 | Cell DP, fixed scan | "only right or down", "min path / how many paths" | `dp[c] = f(dp[c], dp[c-1])`, row-major | O(R·C) time, O(C) space |
| 8 | Backwards DP | "minimum initial X so the path survives" | `need = max(1, min(next) − cell)`, scan bottom-up right-to-left | O(R·C) time, O(C) space |
| 9 | Object ending at a cell | "largest square of 1s" | `1 + min(up, left, up-left)` | O(R·C) time, O(C) space |
| 10 | Per-row histogram | "largest rectangle of 1s" | column heights + monotonic stack | O(R·C) time, O(C) space |
| 11 | Row-pair compression | "submatrices summing to target", "max rectangle ≤ k" | fix two rows, collapse to 1-D, run the 1-D algorithm | O(min²·max·[log]) |
| 12 | Multi-source BFS | "distance to the nearest X", "minutes until all…" | seed the queue with every source at distance 0 | O(R·C) time |
| 13 | Border flood + invert | "surrounded", "cannot escape", "flows to both oceans" | flood from the border; the complement is the answer | O(R·C) time |
| 14 | Extra dimension in `visited` | "at most k removals", "collect the keys" | state = `(r, c, resource)`; collapse if monotone | O(R·C·k), often O(R·C) |
| 15 | Weighted grids | "minimise the maximum", "effort", "0/1 cost" | `max`-relaxation Dijkstra · binary search + flood · 0-1 BFS | O(R·C·log(R·C)) / O(R·C·log V) / O(R·C) |
| 16 | Diagonal indexing | "diagonal order", "no two on a diagonal" | bucket by `r + c` and `r − c` | O(R·C) time |

## The five mistakes most likely to cost points

1. **`[[0]*C]*R`.** All R rows are the same list. `bad = [[0]*3]*2; bad[0][0] = 1` gives
   `[[1,0,0],[1,0,0]]`. Every 2-D allocation is a comprehension: `[[0]*C for _ in range(R)]`.
2. **A half-written bounds test.** Python does not raise on negative indices — `grid[-1][c]` is
   the *last row*. Omitting `0 <=` turns a corner cell into a silently wrong answer:
   `neighbour_sum_broken(grid, 0, 0)` returns 16 instead of 6 on `[[1,2,3],[4,5,6],[7,8,9]]`.
   Write `0 <= nr < R and 0 <= nc < C` as one expression, once.
3. **Marking BFS cells visited at *pop* time instead of *push* time.** Same answer, 3.8× the
   queue traffic on a 30×30 grid, and a TLE on a big one. Also, in a state-augmented search,
   marking by *cell* instead of by *state* is a wrong answer, not a slow one: LC 1293 returns
   −1 where the answer is 6.
4. **Missing the two degenerate-case guards in the spiral.** Without `if top <= bot` and
   `if left <= right`, a 3×5 matrix re-emits its middle row (17 values for 15 cells) and a 5×3
   re-emits its middle column. A 3×3 and a 2×4 both pass without them — so the test that finds
   this bug is the one you did not write.
5. **Choosing the wrong scan direction, or the wrong end of the path.** A forward DP that keeps
   one number cannot solve LC 174 (`[[6,-3,-3],[3,-2,-6]]` → 6 instead of 1); a right-to-left
   roll silently solves a different problem (`[[1,2],[100,1]]` → 103 instead of 4). Before
   writing the loop, say out loud which cells the recurrence reads, and make the scan visit
   them first.

Runner-up, and the most common cause of a *slow* rather than wrong solution: **reaching for
Dijkstra when every edge costs 1** (BFS), or **for a heap when every edge costs 0 or 1**
(0-1 BFS with a deque).

## Related files

Cost model, `bytearray` vs `set` measurements, and why `[[0]*C]*R` is O(1) instead of O(R·C)
memory → **01**.
BFS / DFS / Dijkstra / union-find as algorithms, with their proofs → **20**, **21**, **22**.
This file only covers what changes when the graph is a grid.
Backtracking on grids — LC 79 *Word Search*, LC 51 *N-Queens*, LC 37 *Sudoku Solver* → **17**;
Pattern 16 supplies their diagonal and box conflict keys.
Monotonic stacks in one dimension (LC 84, and why the sentinel is required) → **11**.
1-D prefix sums and the subarray-sum-equals-k hash map that Pattern 11 composes with → **07**
(and the hash-map counting idiom itself → **04**).
Fenwick / segment trees for the *mutable* version of Pattern 6 (LC 308) → **28**.
Bitmask state, used by Pattern 14's key sets and by any `R·C ≤ 25` "visited set as an int"
encoding → **26**.
Binary search on the answer, the monotone-predicate form used in Pattern 15 → **08**.
DP formulation and the "which dimension is the state" question behind Patterns 7–11 → **23**;
the state-augmented and bitmask variants that Pattern 14 leans on → **24**.
Heaps, and why `heapq` has no decrease-key (Pattern 15's stale-entry check) → **09**.
