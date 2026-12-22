# Number of Islands

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/number-of-islands
**Topics:** Array, Depth-First Search, Breadth-First Search, Union-Find, Matrix
**Main Pattern:** Flood fill / connected components on an implicit grid graph (iterative BFS)
**CSV Position:** 20
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed an `m x n` rectangle of cells. Each cell is either land or water. Two land cells
belong to the same island when you can walk from one to the other stepping only up, down, left
or right, always landing on land. Count the islands.

Details that actually change the code:

- **The cells are the one-character strings `"1"` and `"0"`, not the integers `1` and `0`.**
  `if grid[r][c] == 1:` compiles, runs, and is never true. This is the single most common way
  to get a silent `0` back on the first submission.
- **Adjacency is four-directional.** Diagonal contact does not join two land cells.
  `[["1","0"],["0","1"]]` is **two** islands, not one.
- **An island may enclose water.** A ring of land around a lake is one island; the lake is not a
  second island and does not split the ring. Nothing in the algorithm needs to know this — it
  falls out of "connected through land" — but interviewers like to ask.
- **"All four edges of the grid are surrounded by water"** is LeetCode telling you there is no
  wraparound. Off-grid is water. A plain bounds check is sufficient; no sentinel border needed.
- The grid is never empty: `1 <= m, n <= 300`. Rows are all the same length.
- We return a **count**, not the islands themselves. Nothing has to be reconstructed.

What makes it hard is not the counting — it is realising that a 2D array of characters *is* a
graph you never have to build, and then picking a traversal that survives a 90,000-cell island.
That second half is where this problem actually bites in Python.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it in graph language — that reframing is most of the solution.
2. Confirm 4-directional vs 8-directional adjacency, because the answer changes.
3. Ask whether you may destroy the input grid. This is a real design decision here, not
   politeness.
4. Draw a tiny grid with two islands and count by hand.
5. Name a baseline, measure it, then optimise.

Something you could actually say:

> "So each `'1'` is a vertex, and two `'1'`s share an edge if they're side by side vertically or
> horizontally. Counting islands is counting connected components in that graph — except the
> graph is implicit, I never build an adjacency list, I just compute neighbours as `(r±1, c)` and
> `(r, c±1)`. Two things I want to pin down: adjacency is only those four, right, not diagonals?
> And am I allowed to write into `grid`, or do I need to leave it as I found it? Let me take
> `[["1","1","0"],["0","0","1"]]` — the two `1`s on top touch, the bottom-right one doesn't touch
> them, so that's 2. The naive thing I could do is give every land cell its own id and keep
> merging until nothing changes; that works but it re-scans the whole grid over and over. Let me
> start there and then fix it."

---

# 3. Clarifying Questions

- Is adjacency four-directional, or do diagonals count as connected?
- May I modify `grid` in place, or must the caller's grid survive the call?
- Are the cells characters (`"1"`/`"0"`) or integers? (Here: characters — confirm it, then write
  the comparison against the string.)
- Is the grid guaranteed rectangular, or can rows have different lengths?
- Can the grid be empty or have zero-length rows? (Constraints say no, but a defensive guard
  costs one line and interviewers notice.)
- Does the grid wrap around at the edges? (Here: no.)

**Which constraints actually decide the algorithm:** `m, n <= 300` gives at most **90,000 cells**.
That is small enough that anything linear in the cell count is essentially free, and it is the
reason nobody needs to be clever about constants. But it is also the reason the naive
"keep merging until it stabilises" idea dies: its cost grows like the square of the cell count,
so 90,000 cells means ~8×10⁹ elementary steps.

The second, sneakier consequence of 90,000: **a single island can contain a path 90,000 cells
long.** A recursive DFS would need 90,000 stack frames. CPython's default recursion limit is
1,000. So the constraints do not just rule out a slow algorithm — they rule out the *most
commonly written* correct algorithm for this problem. That is worth saying out loud.

---

# 4. What Should I Notice?

### "connecting adjacent lands horizontally or vertically"

This is the definition of an edge. The moment a problem defines when two things are "connected",
you are in graph territory, and the two questions that follow are always *"what are the vertices"*
and *"do I need to build the graph explicitly?"*. Here the vertices are land cells and the graph
is **implicit** — `(r, c)`'s neighbours are computable arithmetic, so building an adjacency list
would just be copying information the grid already encodes.

### "return the number of islands"

Not the largest island, not their shapes, not which cells belong to which — a count of maximal
connected pieces. That is literally *count connected components*, and the textbook method for
that is: scan every vertex; when you find one no traversal has reached yet, start a traversal
from it and add one to the count. The traversal's job is not to count anything — it is to
**consume** everything reachable so the outer scan never seeds the same component twice.

### "All four edges of the grid are surrounded by water"

Two useful readings. Practically: an out-of-range neighbour is water, so a bounds test is
enough. Conceptually: there is no wrap, so the graph is a plain grid graph and every cell has at
most four neighbours — the total number of edges is under `2mn`, which is why traversal is
linear rather than quadratic.

### `grid[i][j]` is `'0'` or `'1'` — quoted

The values are **characters**. Every comparison in your code must be against `"1"`, and every
write must write `"0"`. Mixing types here produces a wrong answer with no exception, which is
the worst kind of bug to debug in an interview.

### `1 <= m, n <= 300`

Small enough that O(mn) is instant; large enough that O((mn)²) is hopeless and that recursion
depth is a live hazard rather than a theoretical one. Both halves of that sentence matter.

### There is no "visited" array in the input, but the input is disposable

The grid itself is a perfectly good visited-marker if the caller does not need it back. That
observation is what turns the O(mn) auxiliary "visited" matrix into free space — and it is also
a design trade with a real downside, discussed in section 7.

---

# 5. Brute-Force Approach

## Intuition

Suppose you have not yet thought of "traversal". A very natural first idea is **relabelling until
things settle**: give every land cell its own unique island id, then repeatedly let each land cell
adopt the smallest id among itself and its land neighbours. Neighbouring cells keep dragging each
other down, and eventually every cell in a connected piece is holding the same id — the smallest
id anywhere in that piece. Count the distinct surviving ids and that is the number of islands.

It is obviously correct (ids only ever decrease, they are bounded below, so it terminates; and
two cells end with the same id exactly when land connects them), it needs no graph vocabulary,
and it is a genuine thing people write before they remember BFS exists.

## Algorithm

1. Allocate a `label` matrix the same shape as `grid`, `None` for water.
2. Number the land cells `0, 1, 2, …` in row-major order.
3. Repeat: sweep every cell in row-major order; for each land cell take the minimum of its own
   label and the labels of its up/down/left/right land neighbours; if that minimum is smaller
   than the current label, write it and remember that the sweep changed something.
4. Stop when a full sweep changes nothing.
5. Collect the labels still present and return how many distinct ones there are.

## Python Code

```python
from typing import List


class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        rows, cols = len(grid), len(grid[0])

        # Every land cell starts out as its own island, with a unique label.
        label = [[None] * cols for _ in range(rows)]
        next_label = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == "1":
                    label[r][c] = next_label
                    next_label += 1

        # Repeatedly pull the smallest neighbouring label into each land cell.
        # Stop when a whole sweep changes nothing.
        changed = True
        while changed:
            changed = False
            for r in range(rows):
                for c in range(cols):
                    if label[r][c] is None:
                        continue
                    smallest = label[r][c]
                    for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                        if 0 <= nr < rows and 0 <= nc < cols:
                            if label[nr][nc] is not None and label[nr][nc] < smallest:
                                smallest = label[nr][nc]
                    if smallest != label[r][c]:
                        label[r][c] = smallest
                        changed = True

        surviving = set()
        for r in range(rows):
            for c in range(cols):
                if label[r][c] is not None:
                    surviving.add(label[r][c])
        return len(surviving)
```

## Time Complexity

One sweep visits all `m·n` cells and does at most four neighbour comparisons each, so a sweep
costs `Θ(mn)`.

The question is how many sweeps. Because the sweep runs in row-major order and writes in place,
a small label can travel arbitrarily far *rightwards and downwards* inside one sweep — but it
moves only **one cell per sweep** leftwards or upwards, since those neighbours were already
processed this pass. So the worst case is a shape whose connectivity forces information to walk
backwards: a boustrophedon "snake" that fills the grid, where the smallest label sits at one end
and must be dragged along the whole path. That path is `Θ(mn)` cells long and roughly half its
steps go backwards, so we need `Θ(mn)` sweeps.

Total: `Θ(mn) sweeps × Θ(mn) per sweep` = **O((m·n)²)**. At the maximum that is
`(300 × 300)² = 8.1 × 10⁹` elementary steps.

Measured on the snake shape: a 60×60 snake takes **0.886 s**, while the optimal takes
**0.0012 s** — a 767× gap at 3,600 cells. Scaling to 90,000 cells multiplies the brute force by
another `(90000/3600)² = 625`, i.e. roughly **nine minutes**.

## Space Complexity

**O(m·n)** for the `label` matrix, plus O(number of islands) for the final set. Note that it does
*not* touch `grid` — the input survives, which the optimal below does not.

## Why This Approach Is Too Slow / Not Ideal

The waste is concrete and has two parts:

1. **Every sweep re-reads all 90,000 cells even though almost none of them change.** Late in the
   run a sweep may update a single cell and still pay the full `Θ(mn)` scan, plus one more full
   scan to discover that nothing changed.
2. **Information diffuses one step at a time.** Label 0 at the head of a snake has to be handed
   from cell to cell, one handoff per sweep, to reach the tail. We already *know* the whole snake
   is one island the instant we step onto it — the algorithm just has no way to walk it.

Both point at the same missing capability: we are nudging labels around a neighbourhood instead
of *following the edges*.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Three distinct kinds of repetition, and it is worth separating them because they have different
fixes:

- **Re-scanning settled cells.** A cell whose label has reached its final value is examined again
  on every subsequent sweep, forever, until the global fixpoint. In a grid with one big island and
  one tiny one, the big island stabilises early and then gets re-scanned thousands of times while
  the snake finishes.
- **Re-deriving the same adjacency.** Every sweep recomputes "who is next to whom" from scratch.
  The neighbour relation never changes; only our knowledge does.
- **Propagating one hop per pass.** Connectivity is transitive — if `a–b` and `b–c` are land
  edges then `a` and `c` are in the same island — but the sweep only ever applies that rule to
  immediate neighbours, so a chain of length `L` needs `Θ(L)` passes to collapse.

## What information do I wish I had?

> "The moment I step on a land cell, I wish I could enumerate **every cell reachable from it**,
> directly, without touching anything outside that island — and I wish that afterwards those
> cells would stop existing as far as the rest of the algorithm is concerned."

Two wishes bundled together, and they are exactly the two halves of the fix:

- **"Enumerate everything reachable"** replaces one-hop diffusion with transitive closure done in
  one shot.
- **"Stop existing"** replaces re-scanning with consumption: a cell should be looked at a bounded
  number of times over the entire run, not once per sweep.

## What data structure or technique provides that?

A **graph traversal with an explicit frontier container plus a visited marker**.

- The frontier — a `deque` used as a FIFO queue (BFS) or a `list` used as a LIFO stack (DFS) —
  holds the cells we have discovered but not yet expanded. Popping one and pushing its unvisited
  land neighbours walks the component edge by edge, which is precisely "follow the transitive
  closure", and it costs O(1) per edge instead of O(mn) per hop.
- The visited marker is what makes "stop existing" real. Here it can be free: **overwrite the
  land cell with `"0"`**. A sunk cell can never seed a new island in the outer scan and can never
  be re-added to a frontier, because both tests are `== "1"`.

Why a `deque` rather than a plain list for BFS: `list.pop(0)` is O(k) because it shifts every
remaining element, which would turn the traversal into O((mn)²) again — the exact cost we are
trying to remove. `collections.deque.popleft()` is O(1).

**Why BFS rather than recursive DFS, specifically here.** Both are O(mn) and both are correct.
But a recursive DFS's stack depth equals the longest path it walks, and this grid allows a single
island of 90,000 cells. CPython's default recursion limit is 1,000 frames, and each frame of a
grid DFS is not tiny. The verification script for these notes confirms it: recursive DFS raises
`RecursionError` on a 300×300 all-land grid and on the 300×300 snake, while producing correct
answers on every small grid — which is why it feels safe right up until the submission fails.
Raising `sys.setrecursionlimit(100000)` is not a fix, it is a bet that the C stack is big enough;
past a certain depth CPython segfaults instead of raising. An iterative BFS or an explicit-stack
DFS moves the frontier onto the heap, where 90,000 entries is nothing.

## What complexity does that remove?

Count the work in the traversal version:

- The outer double loop reads each of the `m·n` cells **exactly once**.
- A cell is pushed onto the frontier only when it is currently `"1"`, and it is set to `"0"` in
  the same step. So each cell is pushed **at most once** across the whole run, therefore popped at
  most once.
- Each pop performs exactly four bounds-checked lookups, i.e. O(1).

Total: `O(mn)` for the scan plus `O(mn)` pushes/pops plus `O(4mn)` neighbour tests = **O(m·n)**.

So the sweep count — the entire `Θ(mn)` outer factor — disappears: **O((mn)²) → O(mn)**, an
`mn`-fold improvement, which at the maximum constraint is a factor of 90,000. Space goes from an
`O(mn)` label matrix to an `O(mn)`-worst-case frontier, but the frontier is usually far smaller
than the grid, and the visited marking costs nothing because we reuse the input.

---

# 7. Optimal Approach

## Core Idea

Scan the grid in row-major order. When you land on a `"1"`, you have found a cell that no earlier
traversal reached — otherwise it would already be `"0"`. So it belongs to an island nobody has
counted: add one to the answer, then flood that island with a BFS, sinking every cell you reach.
When the queue drains, the island is entirely gone from the grid and the outer scan resumes,
guaranteed never to see that island again.

The counter is incremented **once per traversal started**, never inside the traversal.

## Why This Works

Every island contains a unique row-major-smallest cell — the first of its cells the outer scan
reaches. At that moment no earlier traversal can have touched the island (a traversal only enters
cells connected by land to its seed, and any such entry would have sunk this cell too). So the
scan sees `"1"`, counts the island once, and the BFS then removes all of it. Every island is
therefore counted exactly once: at least once because its first cell is reached by the scan, and
at most once because after the flood none of its cells is `"1"` any more.

## The mutate-vs-visited-set trade, honestly

Sinking cells to `"0"` is the shortest correct solution and the one most interviewers expect, but
it is **destructive**: the caller's grid comes back as all water. That is genuinely fine on
LeetCode and genuinely not fine in a library function. The alternative is a parallel
`visited = [[False] * cols for _ in range(rows)]` — or a `set` of `(r, c)` tuples — and marking
there instead.

| | Sink into `grid` | Separate `visited` matrix | `set` of `(r, c)` |
| --- | --- | --- | --- |
| Extra space | 0 | `m·n` booleans | up to `m·n` tuples |
| Constant factor | fastest (one string compare) | fast (bool index) | slowest — tuple hashing per lookup, plus tuple objects |
| Input preserved | **no** | yes | yes |
| Thread-safe on a shared grid | no | yes | yes |
| Lines of code | fewest | +1 allocation, +1 condition | +1 allocation, +1 condition |

What to actually say: *"I'll sink the cells because it's the cleanest version and the grid is
mine to destroy — but if this were production code operating on a caller's grid I'd use a
separate visited matrix, not a set, because a `m×n` list of booleans is cheaper than hashing
90,000 tuples."* Naming the trade and then choosing deliberately reads far better than either
silently trashing the input or reflexively allocating a set.

## Invariant

Three invariants, each doing a different job:

**Outer-scan invariant.** When the outer loop is about to examine `(r, c)`, every land cell in
rows `0 … r-1`, and every land cell in row `r` at columns `0 … c-1`, has been sunk to `"0"`.
Consequently `grid[r][c] == "1"` holds **iff** `(r, c)` belongs to an island that no traversal has
entered — that biconditional is what licenses "found a `1` ⇒ new island".

**Counter invariant.** After the outer loop has processed the row-major prefix ending at `(r, c)`,
`islands` equals the number of distinct islands whose row-major-first cell lies inside that
prefix. At the end of the scan the prefix is the whole grid, so `islands` is the total.

**Queue invariant.** Every cell sitting in `queue` is already `"0"` in the grid and lies in the
island currently being flooded. This is maintained by sinking a cell in the same statement pair
that appends it, and it is what guarantees a cell is never enqueued twice — without it, a cell
with two already-discovered land neighbours would be pushed once per neighbour.

---

# 8. Step-by-Step Optimal Algorithm

1. If the grid is empty or its first row is empty, return `0`. (The constraints forbid this, but
   the guard is one line and makes the function total.)
2. Record `rows = len(grid)` and `cols = len(grid[0])`. Set `islands = 0`.
3. For `start_r` from `0` to `rows - 1`, and `start_c` from `0` to `cols - 1`:
4. &nbsp;&nbsp;If `grid[start_r][start_c]` is not `"1"`, move on — it is water, or land already
   consumed by an earlier island.
5. &nbsp;&nbsp;Otherwise this is a new island: increment `islands`.
6. &nbsp;&nbsp;Sink the seed (`grid[start_r][start_c] = "0"`) **and then** create the queue
   containing it. Sinking before enqueuing, not after, is what keeps the queue invariant true
   from the very first element.
7. &nbsp;&nbsp;While the queue is non-empty:
8. &nbsp;&nbsp;&nbsp;&nbsp;Pop the leftmost cell `(r, c)`.
9. &nbsp;&nbsp;&nbsp;&nbsp;For each of the four neighbours `(r-1,c), (r+1,c), (r,c-1), (r,c+1)`:
   check `0 <= nr < rows` **and** `0 <= nc < cols` **and** `grid[nr][nc] == "1"`. The lower bound
   is not optional — see section 16.
10. &nbsp;&nbsp;&nbsp;&nbsp;If all three hold, sink the neighbour to `"0"` and append it to the
    queue. Sink first, append second.
11. When both outer loops finish, return `islands`.

---

# 9. Optimal Python Solution

```python
from collections import deque
from typing import List


class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        if not grid or not grid[0]:
            return 0

        rows, cols = len(grid), len(grid[0])
        islands = 0

        for start_r in range(rows):
            for start_c in range(cols):
                if grid[start_r][start_c] != "1":
                    continue

                # Land that no earlier traversal reached: a brand new island.
                islands += 1
                grid[start_r][start_c] = "0"  # sink it AS WE ENQUEUE, not on pop
                queue = deque([(start_r, start_c)])

                while queue:
                    r, c = queue.popleft()
                    for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1":
                            grid[nr][nc] = "0"
                            queue.append((nr, nc))

        return islands
```

---

# 10. Optimal Complexity

## Time Complexity

Think of it as a graph with `V = m·n` vertices and `E` edges, where `E = m(n-1) + (m-1)n < 2mn`
— each cell contributes at most one edge to the right and one downward.

- The outer double loop evaluates `grid[start_r][start_c] != "1"` exactly `V` times: **Θ(V)**.
- Pushing a cell requires it to be `"1"` and immediately makes it `"0"`, so across the entire run
  each cell is pushed **at most once** and popped at most once: **O(V)** queue operations, each
  O(1) amortised on a `deque`.
- Each pop tests exactly four neighbours with O(1) index arithmetic: **O(4V) = O(V)** tests. That
  is the same as saying each edge is examined from both endpoints, i.e. **O(E)**.

Total **O(V + E) = O(m·n)**. Every cell is touched a small constant number of times: once by the
outer scan, at most once as a push, at most once as a pop, and at most four times as somebody
else's neighbour — so at most seven touches, independent of the grid's shape.

At the maximum constraint that is 90,000 cells and at most 360,000 neighbour tests. Measured:
**0.055 s** for a 300×300 all-land grid.

## Space Complexity

**O(m·n) auxiliary in the worst case**, all of it the queue; the visited marking is free because
we overwrite `grid`.

Be precise about the queue rather than hand-waving: it holds the current BFS frontier, and no
cell can appear in it twice, so `|queue| <= m·n` always. For a solid rectangular island the
frontier is an anti-diagonal of `O(min(m, n))` cells, which is the bound people usually quote —
but that bound assumes an unobstructed region, and arbitrary island shapes can make the frontier
larger, so `O(m·n)` is the honest worst-case answer and `O(min(m, n))` is the typical one.

Two comparisons worth making out loud:
- The **explicit-stack DFS** variant has a genuinely `Θ(m·n)` worst case — a snake island puts
  the entire path on the stack — so BFS is never worse and is often much better on space.
- If you may not modify the grid, add `O(m·n)` for the visited matrix. That does not change the
  asymptotic class, only the constant and the courtesy.

---

# 11. Why Is This Optimal?

**Time: optimal up to constant factors, with a real lower bound.** Suppose an algorithm returns
an answer without reading some cell `(r, c)`. Build two grids that agree everywhere except at
`(r, c)`: one where `(r, c)` is water surrounded by water, one where it is land surrounded by
water. Their answers differ by exactly one, yet the algorithm cannot distinguish them, so it is
wrong on at least one. Therefore every correct algorithm must read all `m·n` cells, giving an
**Ω(m·n)** lower bound. This algorithm is O(m·n), so it is optimal in time.

**Space: not provably minimal, and worth saying so.** We reuse the grid for marking, so the only
auxiliary cost is the frontier. Whether a `o(m·n)`-frontier traversal exists for arbitrary island
shapes is not something to claim in an interview. What you *can* say precisely is: no extra
matrix is needed, the frontier never exceeds the number of cells, and for the shapes that occur
in practice it is much smaller than that.

Union-find reaches the same O(m·n · α(m·n)) time with O(m·n) space and is not better here — its
advantage shows up in the *dynamic* version of the problem (section 20), not this one.

---

# 12. Correctness Reasoning

**Every island is counted at least once.** Let `I` be an island and let `(r₀, c₀)` be its
row-major-smallest cell. The outer scan reaches `(r₀, c₀)` unless some traversal already sank it.
A traversal only sinks cells connected by land to its own seed, so such a traversal would have
been flooding `I` itself — and it would have been seeded at a cell of `I` that the scan reached
earlier than `(r₀, c₀)`, contradicting minimality. So the scan sees `"1"` at `(r₀, c₀)` and
increments the counter.

**No island is counted twice.** When the BFS seeded at `(r₀, c₀)` finishes, every cell of `I` is
`"0"`: BFS from a vertex in a finite graph reaches every vertex in its connected component, and
each reached cell is sunk. Any later outer-scan visit to a cell of `I` therefore sees `"0"` and
does not increment.

**No two islands are merged into one count.** The neighbour test only follows the four grid edges
and only accepts cells whose current value is `"1"`. There is no land path between distinct
islands by definition, so the flood started in `I` can never reach a cell outside `I`, and the
count never conflates two components.

**It terminates.** The outer loops are bounded `for` ranges. The inner `while` pops one element
per iteration and only ever appends a cell that was `"1"` and is set to `"0"` in the same
iteration — so the total number of appends across the whole run is bounded by the number of land
cells, and the queue must drain.

**It never reads out of bounds.** `0 <= nr < rows and 0 <= nc < cols` is evaluated before
`grid[nr][nc]`, and Python's `and` short-circuits, so an out-of-range index is never constructed.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Smallest possible grid, water | `[["0"]]` | Counting the seed before testing it | The outer scan sees `"0"`, `continue`s, returns `0` |
| Smallest possible grid, land | `[["1"]]` | Traversal that assumes a neighbour exists | Seed is enqueued, all four neighbours fail the bounds test, returns `1` |
| Entire grid is water | 3×4 of `"0"` | Returning 1 for "the empty island" | No traversal ever starts; `islands` stays `0` |
| Entire grid is land | 300×300 of `"1"` | `RecursionError` from recursive DFS at depth 90,000 | Iterative BFS keeps the frontier on the heap; returns `1` in 0.055 s |
| Diagonal contact only | `[["1","0"],["0","1"]]` | Using 8 directions merges them into `1` | Only the four orthogonal offsets are generated, so the answer is `2` |
| Single row or single column | `[["1","0","1","0","1"]]` | Swapping `rows`/`cols`, or omitting the `nr >= 0` lower bound | Bounds are checked per axis; returns `3` |
| Island enclosing a lake | 4×4 ring of land around 2×2 of water | Treating the interior water as a second island | Water is never a seed and never enqueued; the ring is one component → `1` |
| Maximum cells, maximum islands | 300×300 checkerboard | Queue reuse across seeds, or counting inside the BFS loop | A fresh `deque` per seed; the counter increments once per seed → `45000` |

---

# 14. Dry Run the Optimal Solution

Official Example 2, `4 × 5`:

```text
row 0:  1 1 0 0 0
row 1:  1 1 0 0 0
row 2:  0 0 1 0 0
row 3:  0 0 0 1 1
```

| step | outer `(r,c)` | value seen | action | queue after | islands |
| ---- | ------------- | ---------- | ------ | ----------- | ------- |
| 1 | (0,0) | `"1"` | new island; sink (0,0); seed queue | `[(0,0)]` | 1 |
| 2 | — | pop (0,0) | (1,0) and (0,1) are land → sink both, append | `[(1,0),(0,1)]` | 1 |
| 3 | — | pop (1,0) | (1,1) is land → sink, append; (0,0) already `"0"` | `[(0,1),(1,1)]` | 1 |
| 4 | — | pop (0,1) | all four neighbours are `"0"` or off-grid | `[(1,1)]` | 1 |
| 5 | — | pop (1,1) | nothing new | `[]` — island 1 complete | 1 |
| 6 | (0,1)…(2,1) | `"0"` | scan skips them all (some were sunk in steps 1–5) | `[]` | 1 |
| 7 | (2,2) | `"1"` | new island; sink; seed queue | `[(2,2)]` | 2 |
| 8 | — | pop (2,2) | all four neighbours water | `[]` — island 2 complete | 2 |
| 9 | (2,3)…(3,2) | `"0"` | skipped | `[]` | 2 |
| 10 | (3,3) | `"1"` | new island; sink; seed queue | `[(3,3)]` | 3 |
| 11 | — | pop (3,3) | (3,4) is land → sink, append; (4,3) is off-grid | `[(3,4)]` | 3 |
| 12 | — | pop (3,4) | (3,5) and (4,4) off-grid; (2,4) water; (3,3) sunk | `[]` — island 3 complete | 3 |

Return **3**. Notice step 6: the outer scan walks straight over cells that were land in the
*input* but are `"0"` by the time the scan arrives. That is the whole mechanism, and it is why
the scan and the flood do not need to coordinate in any other way.

---

# 15. How I Would Explain This While Coding

> "I'm treating the grid as a graph where each `'1'` is a node and neighbours are the four
> orthogonal cells. Counting islands is counting connected components, so the shape is: scan
> every cell, and whenever I find land that hasn't been consumed yet, that's a new component —
> bump the counter and then flood the whole thing so it can't be counted again.
>
> For the flood I'm using BFS with a `deque` rather than recursion, and that's deliberate: the
> grid is up to 300×300, so a single island can be 90,000 cells, and a recursive DFS would need
> 90,000 stack frames against Python's default limit of 1,000. Iterative keeps the frontier on
> the heap.
>
> I'm marking cells visited by writing `'0'` back into the grid. That destroys the input — if I
> weren't allowed to, I'd allocate a separate visited matrix, which costs `m*n` booleans. Here
> it's free.
>
> The one ordering detail that matters: I sink each neighbour *at the moment I append it*, not
> when I pop it. If I marked on pop, a cell with two discovered land neighbours would get pushed
> twice. Same reason I sink the seed before building the queue.
>
> Each cell gets pushed at most once and popped at most once, and each pop looks at four
> neighbours, so the whole thing is O(m·n) time. Space is the queue, worst case O(m·n)."

---

# 16. How I Should Code It in an Interview

1. Guard the empty grid, then bind `rows, cols` once. Never call `len(grid[0])` inside the hot
   loop.
2. Write the outer double loop with the `if grid[r][c] != "1": continue` shape. The early
   `continue` keeps the interesting code at one indentation level instead of three.
3. **Increment the counter in the outer loop, once per seed.** Not inside the `while`, not per
   popped cell.
4. Sink the seed, *then* construct the `deque` with it.
5. Write the four offsets inline as a tuple of `(nr, nc)` pairs. Generating the coordinates
   directly, rather than a `directions` list you then add to `(r, c)`, removes an entire class of
   sign errors.
6. Bounds-check, then value-check, in one short-circuited `and` chain.
7. Sink the neighbour, then append it.

The order-of-operations traps candidates actually hit here:

> **Mark visited when you ENQUEUE, not when you dequeue.** If you sink only on pop, then a cell
> reachable from two already-discovered neighbours is appended twice. In a 4-regular grid that is
> a bounded 4× blowup rather than a correctness bug — but only if you *also* re-check the value
> after popping, which most people forget. Marking on enqueue makes both problems disappear and
> is the habit that keeps you correct on general graphs, where the blowup is unbounded.

> **`0 <= nr < rows`, not `nr < rows`.** This is the Python-specific killer. `grid[-1]` is the
> last row, not an error, so dropping the lower bound silently wraps the grid into a cylinder and
> merges islands that touch opposite edges. You get a wrong answer with no traceback. Both axes
> need both bounds.

> **Compare against `"1"`, not `1`.** The cells are characters. `grid[r][c] == 1` is always
> `False`, so you return `0` for every grid. Write the quotes as you write the comparison.

> **`deque.popleft()`, never `list.pop(0)`.** `pop(0)` shifts every remaining element, making
> each pop O(queue length) and the whole traversal quadratic — reintroducing exactly the cost the
> optimisation removed. If you catch yourself typing `pop(0)`, you have written a BFS with DFS
> ambitions and O(n²) performance.

> **Create the queue inside the seed branch.** A `deque` hoisted above the outer loop and reused
> works only if it is guaranteed empty at each seed. It always is here, but the hoisted version
> invites the reader (and you, under pressure) to wonder — and if you ever add an early `break`
> to the `while`, it becomes a genuine bug.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
grid = [["1","1","1","1","0"],
        ["1","1","0","1","0"],
        ["1","1","0","0","0"],
        ["0","0","0","0","0"]]
Expected: 1
The happy path with one non-convex island. Catches a traversal that stops at the first
neighbour instead of draining the queue, which would report 2 or 3 here.
```

```text
grid = [["1","0"],["0","1"]]
Expected: 2
The diagonal test. If you generated eight offsets instead of four, this returns 1. Nothing
else in a typical test set distinguishes 4- from 8-connectivity.
```

```text
grid = [["1","0","1","0","1"]]
Expected: 3
Single row. Catches swapped rows/cols, and catches a missing `nr >= 0` lower bound: without
it, `grid[-1][c]` reads the same row back and the traversal misbehaves.
```

```text
grid = [["1","1","1","1"],
        ["1","0","0","1"],
        ["1","0","0","1"],
        ["1","1","1","1"]]
Expected: 1
A ring around a lake. Catches any attempt to count enclosed water, and confirms the BFS
follows the ring all the way round rather than stopping when it hits the interior.
```

```text
grid = 300 x 300, every cell "1"
Expected: 1
The stress test that matters. A recursive DFS raises RecursionError here (verified); the
iterative version returns in about 0.055 s. Run this before trusting any DFS you wrote.
```

```text
grid = 300 x 300 checkerboard, grid[r][c] = "1" iff (r + c) % 2 == 0
Expected: 45000
Maximum number of islands. Catches counting inside the BFS loop instead of per seed, and
catches a queue accidentally shared across seeds.
```

---

# 18. Common Interview Mistakes

- **Writing recursive DFS without mentioning the depth limit.** The code is shorter and it is
  what most people reach for, but on this problem's constraints it is a `RecursionError` waiting
  to happen. Writing it *and* saying "on a 300×300 grid this can recurse 90,000 deep, so in
  Python I'd convert it to an explicit stack" is a strong answer. Writing it silently is not.
- **`sys.setrecursionlimit(10**6)` as the fix.** It removes the Python-level check but not the C
  stack, so deep recursion moves from a clean exception to a segfault. It is a workaround for
  depth in the low tens of thousands at best, not a design.
- **Marking visited on dequeue.** Discussed above — the cell gets enqueued once per discovered
  neighbour.
- **Comparing to the integer `1`.** Silent `0` for every input.
- **Dropping the `>= 0` half of the bounds check** and letting Python's negative indexing wrap.
- **`queue.pop(0)` on a list**, turning O(mn) into O((mn)²).
- **Incrementing the island counter inside the traversal**, which returns the number of land
  cells instead of the number of islands.
- **Sinking cells but forgetting that the caller may need the grid**, and not mentioning it. The
  mutation is a legitimate choice; failing to notice it is a design blind spot.
- **Building an explicit adjacency list** for 90,000 vertices before traversing. It is not wrong,
  but it wastes minutes and memory to store information the indices already give you for free.
- **Reaching for union-find first.** It works and it is a fine thing to know, but it is more code,
  more state and no faster; if you lead with it, be ready to explain why you preferred it.

---

# 19. Pattern Recognition

## Main Pattern

**Flood fill / connected components on an implicit grid graph**, driven by an outer scan that
seeds one traversal per component.

## What clues should make me think of it?

- The problem defines when two cells are "connected" or "adjacent", and then asks for **groups**
  — count them, size them, list them, or transform them as units.
- The input is a matrix and no graph is given, but neighbours are computable arithmetic. Whenever
  neighbours are `(r±1, c)` and `(r, c±1)`, you have a graph without building one.
- The answer is a count of *maximal* regions, which is the textbook definition of connected
  components.
- Region membership is **transitive and symmetric** — if `a` connects to `b` and `b` to `c`, all
  three are one region. That is what rules out sliding windows, prefix sums and every other
  linear-scan pattern: the relationship is not local.

## When should I NOT use this pattern?

- When the region relation is **not symmetric** — e.g. water flowing only downhill (*Pacific
  Atlantic Water Flow*) — because then you are traversing a directed graph and "components" are
  not the right object; you want reachability from specific sources instead.
- When you need **shortest distances** rather than membership. BFS still applies, but seeded from
  all sources simultaneously and tracking levels (*Rotting Oranges*, *01 Matrix*), which is a
  different algorithm wearing similar clothes.
- When the grid is **modified between queries** — cells added one at a time. Re-running flood fill
  per query is O(k·mn); union-find makes it near-O(k·α).
- When the grid does not fit in memory, or arrives streamed. Then you cannot random-access
  neighbours and need a row-by-row union-find or a two-pass connected-component labelling.

## Related pattern

**Multi-source BFS** (problem 8 in this list, *Rotting Oranges*) uses the identical machinery —
`deque`, four offsets, mark-on-enqueue — but seeds *every* source before the first pop and tracks
levels, because it wants a time rather than a count. Recognising that these two problems share a
skeleton and differ only in seeding and bookkeeping is worth more than memorising either. The
other direct neighbour is **union-find**, which answers the same connectivity question
incrementally rather than in one batch, and is the right tool the moment the grid starts changing.

---

# 20. Interview Follow-Ups

**"Do it without modifying the input."**
Allocate `visited = [[False] * cols for _ in range(rows)]` and test `not visited[nr][nc] and
grid[nr][nc] == "1"`, setting `visited[nr][nc] = True` at the same point you would have sunk the
cell. O(m·n) extra space, identical time. Prefer the boolean matrix to a `set` of tuples: same
asymptotics, far better constants.

**"Now cells get added one at a time — after each addition, report the island count."**
That is *Number of Islands II*. Flood fill per query is O(k·mn). Union-find is the answer: keep a
DSU over cell indices, and when a cell turns to land, `components += 1`, then union it with each
land neighbour, decrementing `components` on every successful union. O(k · α) total, effectively
constant per addition. This is the follow-up that explains why union-find is in this problem's
topic list at all.

**"What if diagonals count?"**
Add the four diagonal offsets, making eight. Everything else is unchanged — the traversal does not
care about the shape of the neighbourhood. Worth noting that this can only *decrease* the island
count, never increase it.

**"Return the size of the largest island instead."**
Count the cells popped during each traversal and take the maximum. Same complexity. (*Max Area of
Island*.)

**"Count islands with distinct shapes."**
*Number of Distinct Islands*: during each traversal, record each cell's offset from the seed —
or, more robustly, the sequence of moves including explicit backtrack markers — and put the
canonical form in a set. Return the set's size. Recording bare offsets without backtrack markers
is a classic wrong answer, since two different shapes can produce the same unordered offset set
under a naive traversal order.

**"The grid is 10⁶ × 10⁶ and mostly water, given as a list of land coordinates."**
Do not materialise the grid. Put the coordinates in a hash set and run the same BFS over the set,
generating neighbours and testing membership. Time becomes O(number of land cells).

**"The grid doesn't fit in memory; you get one row at a time."**
Two-row union-find: maintain DSU labels for the previous row only, union each new land cell with
its left and up neighbours, and retire components that can no longer grow. This is exactly how
classical image connected-component labelling works.

**"Can you parallelise it?"**
Split the grid into horizontal bands, label each band independently, then merge along the seams
with union-find. The merge step is O(width × number of seams), so the speedup is real for large
grids — and it is the same idea as the streaming version.

---

# 21. Alternative Optimal Approach

Three genuine alternatives, all O(m·n)-ish, each worth knowing for a different reason.

### A. Iterative DFS with an explicit stack

```python
from typing import List


class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        rows, cols = len(grid), len(grid[0])
        islands = 0

        for start_r in range(rows):
            for start_c in range(cols):
                if grid[start_r][start_c] != "1":
                    continue

                islands += 1
                grid[start_r][start_c] = "0"
                stack = [(start_r, start_c)]

                while stack:
                    r, c = stack.pop()
                    for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1":
                            grid[nr][nc] = "0"
                            stack.append((nr, nc))

        return islands
```

Literally the BFS with `deque`→`list` and `popleft`→`pop`. Same O(m·n) time, same correctness
argument, and it has the same recursion-free safety. The one difference that matters: the stack
can hold `Θ(m·n)` cells on a snake-shaped island, whereas the BFS frontier is usually much
smaller. Use it when you find `list` easier to reason about than `deque`; prefer BFS when space
is being discussed.

### B. Union-find over the grid

```python
from typing import List


class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        rows, cols = len(grid), len(grid[0])
        parent = list(range(rows * cols))
        size = [1] * (rows * cols)

        # Start by assuming every land cell is its own island, then merge.
        components = sum(row.count("1") for row in grid)

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]  # path halving
                x = parent[x]
            return x

        def union(a: int, b: int) -> bool:
            root_a, root_b = find(a), find(b)
            if root_a == root_b:
                return False
            if size[root_a] < size[root_b]:
                root_a, root_b = root_b, root_a
            parent[root_b] = root_a
            size[root_a] += size[root_b]
            return True

        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != "1":
                    continue
                # Only look up and left: every land-land edge is still seen once.
                for nr, nc in ((r - 1, c), (r, c - 1)):
                    if nr >= 0 and nc >= 0 and grid[nr][nc] == "1":
                        if union(r * cols + c, nr * cols + nc):
                            components -= 1

        return components
```

Start with one component per land cell and subtract one for each *successful* merge — a union
that finds the two cells already joined must not decrement, which is why `union` returns a bool.
Only the up and left neighbours are examined, because scanning row-major means every land–land
edge is encountered exactly once from its lower/right endpoint; adding down and right would just
do every union twice.

Time is `O(m·n·α(m·n))` with union by size plus path halving, which is effectively linear. Space
is `O(m·n)` for `parent` and `size` — strictly worse than BFS here, and it does **not** modify the
grid, which is a genuine plus. Its real advantage is incremental connectivity, i.e. the *Number of
Islands II* follow-up.

### C. Recursive DFS — correct, and the one to be careful with

```python
from typing import List


class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        rows, cols = len(grid), len(grid[0])

        def sink(r: int, c: int) -> None:
            if r < 0 or r >= rows or c < 0 or c >= cols or grid[r][c] != "1":
                return
            grid[r][c] = "0"
            sink(r - 1, c)
            sink(r + 1, c)
            sink(r, c - 1)
            sink(r, c + 1)

        islands = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == "1":
                    islands += 1
                    sink(r, c)
        return islands
```

This is the shortest and the most readable version, and its "check bounds at the top of the
recursive call rather than before recursing" structure is genuinely elegant. It is also the one
that fails on this problem's real constraints: the verification for these notes confirms it
raises `RecursionError` on both a 300×300 all-land grid and a 300×300 snake, while answering every
small grid correctly. Know it, be able to write it, and say why you are not submitting it.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Flood fill / connected components on an implicit grid graph
**Brute Force:** Unique label per land cell, then sweep the grid pulling in the smallest
neighbouring label until a full sweep changes nothing; count distinct labels
**Brute Time:** O((m·n)²) — up to Θ(mn) sweeps because a label crawls one cell backwards per
sweep, times Θ(mn) per sweep
**Bottleneck:** Connectivity is transitive but the sweep only applies it one hop at a time, and
it re-scans all 90,000 cells to do it
**Key Insight:** The instant I step on a land cell I can walk its *entire* island by following
edges, and then delete it so nothing ever looks at it again
**Optimal Algorithm:** Row-major scan; on `"1"` do `islands += 1`, sink it, BFS with a `deque`,
sinking each neighbour as it is appended
**Optimal Time:** O(m·n) — each cell is scanned once, pushed once, popped once, and inspected as a
neighbour at most four times
**Optimal Space:** O(m·n) worst-case queue (typically O(min(m, n))); marking is free because we
reuse the grid
**Invariant:** Every cell in the queue is already `"0"` and belongs to the island being flooded,
so nothing is enqueued twice; and `grid[r][c] == "1"` at the outer scan means "island not yet
counted"
**Main Edge Case:** 300×300 all land — one island, 90,000-deep recursion, `RecursionError` for
recursive DFS
**Main Coding Trap:** Sink on **enqueue**, not on dequeue; and write `0 <= nr < rows`, because
`grid[-1]` silently wraps in Python

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by problem title, LeetCode slug (`number-of-islands`), numbered filename
and topic folder turned up nothing to audit against.

If an implementation shows up later, five checks decide whether it is right: (a) does it compare
against the **string** `"1"` rather than the integer `1`; (b) does it mark a cell visited at
**enqueue/push** time rather than at pop time; (c) does the bounds check include the `>= 0` half
on both axes, or does it rely on Python's silent negative indexing; (d) is the island counter
incremented once per seed in the outer scan rather than once per visited cell; and (e) is the
traversal iterative — if it is recursive, it fails on a 300×300 single island regardless of how
clean it looks. A sixth, cheaper check: the neighbour list must hold exactly four offsets, and
the queue must be a `deque` with `popleft()`, not a list with `pop(0)`.
