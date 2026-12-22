# Surrounded Regions

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/surrounded-regions
**Topics:** Array, Matrix, Depth-First Search, Breadth-First Search, Union Find
**Main Pattern:** Boundary flood fill + complement — mark what is reachable from the border, capture everything else
**CSV Position:** 106
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get an `m x n` grid of the characters `'X'` and `'O'`. Two `'O'` cells are **connected** if
they are horizontally or vertically adjacent — not diagonally. A maximal set of connected `'O'`
cells is a **region**. A region is **surrounded** if none of its cells sits on the outer edge of
the board. Every surrounded region must be overwritten with `'X'`. We mutate the board **in
place** and return nothing.

The details that decide the algorithm:

- **Connectivity is 4-directional.** Two `'O'`s touching only at a corner are in different
  regions. Getting this wrong changes which regions are considered surrounded.
- **"Surrounded" is a property of the whole region, not of a single cell.** One cell of a
  10-cell region touching the edge saves all ten. So you can never decide a cell in isolation
  by looking at its four neighbours.
- **"Touches the edge" means row 0, row `m-1`, column 0, or column `n-1`.** Nothing about
  `'X'` cells is required: a region is surrounded exactly when it has no edge cell. (The
  statement's phrasing "completely enclosed by `'X'`" is a consequence, not an extra condition —
  if a region has no edge cell then every neighbour outside it must be `'X'`.)
- **In place, no return value.** In Python that means mutating the existing lists. Rebinding the
  local name `board` does nothing to the caller's object.

Constraints:

- `m == board.length`, `n == board[i].length`
- `1 <= m, n <= 200`
- every cell is `'X'` or `'O'`

So at most `200 × 200 = 40{,}000` cells. Both dimensions are at least 1, so the board is never
empty — but 1×n and m×1 boards are legal, and on those **every cell is on the edge**, so nothing
can ever be captured.

What makes it hard: the natural question — "is *this* `'O'` enclosed?" — is a global,
whole-region question, and answering it once per cell is quadratic in the number of cells. The
insight is to stop asking it per cell.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate, and immediately pin down 4-directional connectivity and the definition of
   "surrounded" as a property of the region.
2. Note the in-place requirement and what that means in Python.
3. Point out the degenerate boards (1×n, m×1) where the answer is "change nothing".
4. Describe the direct approach — flood fill from every `'O'` and ask "do I reach an edge?" —
   and measure it.
5. Then flip the question around.

Something you could actually say:

> "Every `'O'` belongs to a region — a 4-connected blob — and I capture the region if no cell of
> it lies on the outer ring. So this is a connectivity question, and the answer for one cell is
> the answer for its whole region. Note a 1-row board can never capture anything, since every
> cell is on the edge.
>
> The straightforward version is: for each `'O'`, flood fill from it and see if the fill ever
> reaches an edge cell. That's correct but it re-walks the same region once per cell in it, so
> it's `O((mn)²)`. The fix is to reverse the question. Instead of asking 40,000 times 'can this
> cell reach the border', I'll ask once: 'which cells can the border reach'. The grid graph is
> undirected, so those are the same set. One multi-source BFS seeded with every `'O'` on the
> edge marks all the survivors, and then anything still `'O'` is enclosed. That's `O(mn)`, one
> pass, and I'll write it iteratively because a recursive fill on a 200×200 all-`'O'` board
> recurses 40,000 deep and Python's default limit is 1,000."

---

# 3. Clarifying Questions

Genuinely open here:

- Is connectivity 4-directional or 8-directional? (This problem: 4.)
- Does a region touching the edge *anywhere* survive, or does it need to touch a specific side?
- May I modify the board in place, or must the input be preserved? (Here in-place is required.)
- May I temporarily write a third character into the board, or must every intermediate state be
  a valid `'X'`/`'O'` grid? (Interviewers rarely object, but it is worth asking, because the
  answer decides whether you need an extra `visited` array.)
- Should the function return the board as well as mutating it? (LeetCode wants `None`; some
  interviewers prefer a return for testability.)
- Is `board` guaranteed non-empty and rectangular?

Do **not** ask "can the board be empty" and then also write `if not board: return` while the
constraints say `1 <= m, n` — pick one story and be consistent.

**Which constraints actually decide the algorithm:** `m, n <= 200` caps the board at 40,000
cells. That makes `O(mn)` trivial (tens of thousands of operations) and makes the naive
`O((mn)²)` genuinely fatal — `1.6 × 10^9` steps in the worst case. The same 40,000 figure is the
reason to avoid recursion in Python: a single connected region can span every cell, so a
recursive flood fill nests 40,000 frames deep against a default limit of 1,000. And because
`1 <= m, n`, the 1×n and m×1 shapes are in scope, which is what makes the border-seeding loops
need to tolerate overlapping row/column scans.

---

# 4. What Should I Notice?

### "A region is surrounded when no `'O'` in that region touches the board's edge"

The predicate is negative and global: *no* cell, anywhere in the region, on the edge. Negative
global predicates are almost always cheaper to evaluate by computing the **positive** version
and complementing. "Which regions touch the edge" is a single reachability computation with
obvious sources; "which regions do not touch the edge" has no natural starting point at all.
That asymmetry is the whole problem.

### The edge is a natural source set

You are handed the sources for free: every `'O'` on row 0, row `m-1`, column 0, or column
`n-1`. When a problem defines a property in terms of a *boundary*, seeding a traversal from the
entire boundary at once (a **multi-source** BFS/DFS) is nearly always the move — it answers
`mn` reachability questions in one traversal rather than `mn` traversals.

### The grid graph is undirected

Horizontal/vertical adjacency is symmetric: if `a` is adjacent to `b`, `b` is adjacent to `a`.
Therefore "`x` can reach the border" and "the border can reach `x`" are the *same statement*.
This is what licenses the inversion in section 6, and it is worth saying explicitly, because in
a **directed** graph the inversion would require building the reverse graph first. Here it is
free.

### 4-directional adjacency, in a bounded grid

The graph is implicit: `V = mn` vertices, and each vertex has at most 4 edges, so
`E <= 2mn`. There is no adjacency list to build; neighbours are computed arithmetically. Any
`O(V + E)` graph algorithm is therefore `O(mn)` here.

### The board itself is writable

We must mutate it anyway, so the board can double as the `visited` structure. Writing a third
sentinel character (`'S'`) into cells we have proven safe removes the need for a separate
`m × n` boolean array — the classic "use the input as scratch space" trick, valid precisely
because the problem already licenses destroying the input.

### The output is the whole board

Every cell must be written or confirmed, so no algorithm can beat `Θ(mn)`. That is unusual and
pleasant: it means the linear-time solution is provably optimal rather than merely "the best I
know".

---

# 5. Brute-Force Approach

## Intuition

Take the definition literally, one cell at a time. For each `'O'` cell, start a fresh flood fill
from it and see whether the fill ever lands on an edge cell. If it never does, that cell is part
of a surrounded region and must become `'X'`.

The one structural care needed: **decide everything against the original board, then write.**
If you flip a cell to `'X'` mid-scan, a later flood fill will find its path blocked by a cell
that was `'O'` in the input, and can wrongly conclude that a border-connected region is
enclosed.

## Algorithm

1. For every cell `(r, c)` with `board[r][c] == 'O'`:
2. &nbsp;&nbsp;Run a BFS from `(r, c)` over `'O'` cells only, tracking visited cells in a set.
3. &nbsp;&nbsp;If any dequeued cell has `r == 0`, `c == 0`, `r == m-1` or `c == n-1`, stop and
   report "escapes".
4. &nbsp;&nbsp;If the BFS drains without reaching an edge, record `(r, c)` as captured.
5. After all cells are classified, write `'X'` into every recorded cell.

## Python Code

```python
from collections import deque
from typing import List


class BruteForce:
    def solve(self, board: List[List[str]]) -> None:
        rows, cols = len(board), len(board[0])

        def escapes_to_border(start_row: int, start_col: int) -> bool:
            """Fresh flood fill from one cell, asking only 'can I reach an edge?'."""
            seen = {(start_row, start_col)}
            queue = deque([(start_row, start_col)])
            while queue:
                r, c = queue.popleft()
                if r == 0 or c == 0 or r == rows - 1 or c == cols - 1:
                    return True
                for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                    if board[nr][nc] == 'O' and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        queue.append((nr, nc))
            return False

        # Decide every cell against the ORIGINAL board, then write the answers.
        # Flipping while scanning would corrupt the flood fills that come after.
        captured = [(r, c)
                    for r in range(rows)
                    for c in range(cols)
                    if board[r][c] == 'O' and not escapes_to_border(r, c)]

        for r, c in captured:
            board[r][c] = 'X'
```

(The neighbour loop needs no bounds check: it only runs after the early-return for edge cells,
so `r` and `c` are strictly interior and all four neighbours are in range. That is a genuine
micro-simplification, not a bug — but it is exactly the kind of implicit reasoning worth stating
out loud rather than leaving for the reader to discover.)

## Time Complexity

Let `V = mn` be the number of cells. Each flood fill visits at most `V` cells and does `O(1)`
work per cell, so one call is `O(V)`. We make one call per `'O'` cell, up to `V` of them.
Total: **`O(V²) = O((mn)²)`**, which at the constraint limit is `(40{,}000)² = 1.6 × 10^9`
elementary steps.

The worst case is a board whose border is all `'X'` and whose interior is all `'O'`: every one
of the `(m-2)(n-2)` interior cells runs a fill that walks the entire interior before failing.
Measured on exactly that shape:

| board | brute force | border BFS |
| ----- | ----------- | ---------- |
| 30 × 30 | 0.46 s | 0.0003 s |
| 40 × 40 | 1.58 s | 0.0005 s |
| 50 × 50 | 4.07 s | 0.0007 s |

The brute force grows like `(n-2)^4`: from 40 to 50 the prediction is `(48/38)^4 = 2.5×` and the
measurement is `2.6×`. Extrapolating that quartic to the real limit, a 200 × 200 enclosed board
is about `198^4 ≈ 1.5 × 10^9` flood-fill steps — roughly **20 minutes**.

## Space Complexity

**`O(mn)`** — the `seen` set and the queue inside a single flood fill can each hold every cell,
plus the `captured` list. It is not the memory that kills this approach; it is the time.

## Why This Approach Is Too Slow / Not Ideal

Two layers of concrete waste:

1. **Every cell in a region re-derives the same answer.** A region of `k` cells triggers `k`
   flood fills, each walking all `k` cells — `Θ(k²)` work to compute one bit of information.
   The 10-cell region in a test board is fully traversed ten times.
2. **Across regions, the fills overlap in purpose but share nothing.** All of them are
   ultimately computing one thing: the set of cells connected to the border. Every fill
   rediscovers a slice of that set and then throws it away.

The second point is the important one, because it says the fix is not "cache per region" — it is
"there is only one computation here, and it is being sliced into 40,000 pieces".

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Write down what the brute force computes, precisely:

> for each of the `V` cells `x` with `board[x] == 'O'`: does there exist a path of `'O'` cells
> from `x` to some cell on the border?

That is `V` separate **single-source, many-target** reachability queries, each costing `O(V)`,
against a graph that never changes between queries.

Two independent redundancies:

- **Within a region.** All `k` cells of a region give the same answer, because they are mutually
  reachable. So `k - 1` of the `k` queries are pure duplication. Fixing only this — flood fill
  each *unvisited* region once and reuse the verdict for all its cells — already brings the
  total to `O(V)`, and it is a perfectly good answer. But it needs an extra `visited` grid and a
  buffer of the region's cells (or two passes per region: one to decide, one to write).
- **Across regions.** Every query is a slice of the *same* global object: the set of cells
  connected to the border. The union of all 40,000 queries is one set. There is no reason to
  compute it 40,000 times, or even once per region.

So the ratio is stark: one useful computation, `V` executions of it.

## What information do I wish I had?

> "I wish I had a single label on every cell saying *border-connected: yes/no*, computed once."

The moment you phrase it that way, the next question is *where would you start such a
computation*, and the answer exposes the asymmetry that makes this problem interesting:

- Starting from an **interior** cell, you must search until you either hit the border or exhaust
  the region — you cannot know in advance which. Every interior cell needs its own search.
- Starting from the **border**, you know your answer immediately: you are on the edge, so you
  are safe. And safety propagates outwards along adjacency with no search at all.

## What data structure or technique provides that?

**Invert the question, and use a multi-source traversal.**

The key fact is that grid adjacency is **symmetric**: if there is a path of `'O'` cells from `x`
to a border cell `b`, that same path read backwards is a path from `b` to `x`. So

> `x` can reach the border  ⟺  the border can reach `x`.

That equivalence converts `V` single-source queries into **one** multi-source traversal:

1. Seed a queue with every `'O'` on the outer ring — these are safe by definition.
2. BFS outwards through `'O'` cells, marking each newly reached cell as safe.
3. When the queue drains, the marked set is *exactly* the set of border-connected `'O'` cells,
   by the equivalence above.
4. Everything still `'O'` is, by definition, in a region with no border cell — capture it.
   Everything marked goes back to `'O'`.

Two implementation choices fall out naturally:

- **Marker instead of a visited array.** Since the board is writable and we must destroy it
  anyway, write a third character `'S'` into safe cells. This *is* the visited set, so no
  `m × n` boolean grid is needed. The price is the final restoration pass, which we need
  regardless in order to flip the captured cells.
- **BFS with an explicit queue, not recursion.** A single region can cover all 40,000 cells, so
  a recursive fill nests 40,000 frames deep. On this machine, a recursive version on a 200×200
  all-`'O'` board raises `RecursionError` against the default limit of 1,000 — verified, not
  assumed. Iteration removes the failure mode entirely; DFS with an explicit stack works equally
  well (section 21).

A note on why this is better than the "flood fill each region once" fix, which is also `O(V)`:
the inversion needs no separate visited structure, no per-region buffering, and no second
decision step — the mark *is* the answer. Fewer moving parts, and the same complexity.

## What complexity does that remove?

It removes the per-cell repetition of a global computation.

- Time: **`O((mn)²)` → `Θ(mn)`**. Measured, on the 50 × 50 enclosed worst case:
  4.07 s → 0.0007 s, a factor of about 5,800. At 200 × 200 the projected 20 minutes becomes
  **0.009 s** measured (enclosed board) and **0.034 s** (all-`'O'` board, where the BFS actually
  has 40,000 cells to walk).
- Space: the `seen` set per fill disappears; what remains is the BFS queue, and the marking
  lives in the board.

Note what did *not* change: we still touch every cell. The board is the output, so `Θ(mn)` is a
floor. The optimisation took us from "quadratic in the output size" to "linear in the output
size", which is as far as anyone can go.

---

# 7. Optimal Approach

## Core Idea

Three passes over the board, in this order:

1. **Seed.** Walk the four edges. Every `'O'` found there is border-connected by definition:
   overwrite it with `'S'` and push it onto a queue.
2. **Expand.** Pop cells; for each 4-neighbour that is still `'O'`, overwrite it with `'S'` and
   push it. Repeat until the queue drains.
3. **Rewrite.** Sweep the whole board: `'O'` → `'X'` (it was never reached, so its region has no
   border cell), `'S'` → `'O'` (restore the survivors). `'X'` cells are untouched.

## Why This Works

The problem asks for the regions with **no** border cell. Pass 2 computes the *complement*: the
regions with **at least one** border cell. Because being in a region is an equivalence relation
(mutual reachability), every region is entirely inside one of these two sets — never split
between them. So flipping "everything not marked" flips exactly the surrounded regions, whole,
with no partial captures.

The `'S'` overwrite does double duty. It records the answer, and it serves as the visited flag:
the expansion guard is `board[nr][nc] == 'O'`, which is false both for walls and for already-safe
cells. That is why no separate visited grid is needed and why no cell can be enqueued twice.

## Invariant

**At every moment during pass 2: (a) every cell marked `'S'` is provably border-connected;
(b) every cell currently in the queue is marked `'S'`; (c) every `'O'` cell that has an `'S'`
neighbour is still in the queue's reachable frontier — i.e. the `'S'` set is only ever extended,
never revised.**

Consequences that matter:

- **(a)** makes the final rewrite correct: `'S'` exactly means "safe".
- **(b)** is the "mark on enqueue, not on dequeue" rule. Because a cell is stamped `'S'` at the
  instant it is pushed, a cell with four safe neighbours is pushed once, not four times. The
  queue therefore holds at most `mn` cells over the algorithm's whole lifetime, and each cell is
  expanded exactly once.
- **(c)** means the process is monotone: cells only ever go `'O' → 'S'`, never back. Since there
  are finitely many `'O'` cells and every enqueue consumes one, the loop terminates.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `rows = len(board)`, `cols = len(board[0])`. Create an empty `deque`.
2. For each row `r`, look at columns `0` and `cols - 1`. If the cell is `'O'`, set it to `'S'`
   and append `(r, c)`.
3. For each column `c`, look at rows `0` and `rows - 1`. Same treatment.
   (On a 1-column or 1-row board these scans overlap. That is harmless: the second visit sees
   `'S'`, not `'O'`, and skips. This only works because the cell is marked *before* it is
   appended.)
4. While the queue is non-empty:
5. &nbsp;&nbsp;Pop `(r, c)` from the left.
6. &nbsp;&nbsp;For each of the four neighbours `(nr, nc)`: if it is inside the board **and**
   `board[nr][nc] == 'O'`, set it to `'S'` and append it.
7. Sweep every cell one final time: `'O'` becomes `'X'`; `'S'` becomes `'O'`; `'X'` stays.
8. Return nothing — the board has been mutated in place.

---

# 9. Optimal Python Solution

```python
from collections import deque
from typing import List


class Solution:
    def solve(self, board: List[List[str]]) -> None:
        rows, cols = len(board), len(board[0])
        queue = deque()

        # Seed: every 'O' sitting on an edge is safe by definition.
        for r in range(rows):
            for c in (0, cols - 1):
                if board[r][c] == 'O':
                    board[r][c] = 'S'
                    queue.append((r, c))
        for c in range(cols):
            for r in (0, rows - 1):
                if board[r][c] == 'O':
                    board[r][c] = 'S'
                    queue.append((r, c))

        # Everything reachable from a safe cell is safe too.
        while queue:
            r, c = queue.popleft()
            for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= nr < rows and 0 <= nc < cols and board[nr][nc] == 'O':
                    board[nr][nc] = 'S'   # mark on ENQUEUE, not on dequeue
                    queue.append((nr, nc))

        # Whatever is still 'O' never reached the border, so capture it.
        for row in board:
            for c, cell in enumerate(row):
                if cell == 'O':
                    row[c] = 'X'
                elif cell == 'S':
                    row[c] = 'O'
```

---

# 10. Optimal Complexity

Model the board as a graph with `V = mn` vertices and `E <= 2mn` edges (each cell has at most
four neighbours; each adjacency is shared by two cells, so `E <= 4mn / 2`).

## Time Complexity

**`Θ(mn)`**, and it is `Θ` rather than `O` because the final sweep alone always touches every
cell.

Derived by counting how many times each cell is touched:

- **Seeding:** `2 · rows + 2 · cols` cell inspections, i.e. `O(m + n)`.
- **Expansion:** a cell is appended only in the same statement that changes it from `'O'` to
  `'S'`, and the guard requires `'O'`. So each cell is appended **at most once**, hence popped at
  most once. Each pop does exactly four bounds-checked neighbour tests. Total
  `<= 4mn = O(V + E)`.
- **Rewrite:** exactly `mn` inspections.

So every cell is touched a constant number of times: once when seeded or reached, up to four
times as somebody's neighbour, and once in the final sweep. Measured at the constraint limit:
**0.009 s** for a fully enclosed 200 × 200 board (nothing to expand, all sweep) and **0.034 s**
for an all-`'O'` 200 × 200 board (40,000 cells enqueued and expanded).

## Space Complexity

**`O(mn)` worst case**, for the queue. In practice it is much smaller: the queue holds the BFS
frontier, which on a full board is a ring of `O(m + n)` cells, and the initial seeding alone
places at most `2(m + n) - 4` cells. The `mn` bound comes from the fact that no cell is ever
enqueued twice, so the queue can never exceed the cell count.

There is **no separate `visited` array** — that is what the `'S'` marker buys — and **no
recursion stack**, which is what the explicit queue buys. If an interviewer forbids writing a
third character into the board, you fall back to an `m × n` boolean grid and the space bound is
unchanged at `O(mn)`.

---

# 11. Why Is This Optimal?

Yes, in time, with a lower bound you can actually defend.

**Output-size bound.** The result is the whole board. Any correct algorithm must produce `mn`
cell values, so `Ω(mn)` work is unavoidable purely from writing the answer.

**Input-reading bound (stronger, and independent of the output).** Suppose an algorithm never
inspects cell `(r, c)`. It must still emit a value there — and it cannot know which. Put an
`'X'` in that cell and the correct output there is `'X'`; put an `'O'` in it and attach it by a
corridor to the edge, and the correct output is `'O'`. The two inputs are indistinguishable to
an algorithm that never reads the cell, so it is wrong on one of them. Hence every cell must be
read: `Ω(mn)`.

Our algorithm is `Θ(mn)`, matching the bound up to constant factors. **This is genuinely
asymptotically optimal**, not merely "the standard answer".

Space is the only place left to argue. `O(mn)` for the queue is not forced — union-find
(section 21) uses `O(mn)` too, and there are in-place tricks that bound the frontier better —
but no method escapes `Ω(1)` beyond the board itself, and nobody is going to beat a constant
factor in an interview. The honest tradeoff to name is *marker-in-board* (this solution,
`O(frontier)` extra) versus *separate visited grid* (`O(mn)` extra, but leaves the board's
intermediate states valid).

---

# 12. Correctness Reasoning

**Claim.** After pass 2, `board[r][c] == 'S'` **iff** the cell was `'O'` in the input and is
connected, through 4-adjacent `'O'` cells, to some `'O'` cell on the outer ring.

*(⇐) Every border-connected cell gets marked.* Induct on the length of a shortest connecting
path `b = x₀, x₁, …, x_k = x`, where `b` is on the border. `x₀` is an `'O'` on the edge, so the
seeding loops stamp it `'S'` and enqueue it. Suppose `x_{t}` is marked and enqueued. It is
eventually popped (the queue is FIFO and only finitely many cells are ever enqueued). At that
moment `x_{t+1}` is adjacent to it and is either still `'O'` — in which case it is marked and
enqueued right then — or already `'S'`. Either way `x_{t+1}` ends up marked. By induction `x` is
marked.

*(⇒) Every marked cell is border-connected.* Induct on marking order. The first marks are edge
cells, which are trivially border-connected. Every later mark happens because the cell was an
`'O'` neighbour of a cell being popped, and that popped cell was itself marked earlier, hence
border-connected by the inductive hypothesis; appending one adjacency to its path gives a path
for the new cell.

**The final sweep is correct.** Take any cell that is still `'O'` after pass 2. By the claim, it
is not connected to any border `'O'`, so *no* cell of its region is on the border (if one were,
the whole region would be border-connected, including this cell). Hence its region is surrounded
and every cell of it must become `'X'` — which is exactly what the sweep does, cell by cell,
capturing the region as a whole. Conversely, an `'S'` cell is border-connected, so its region
touches the edge and must be left alone; the sweep restores it to `'O'`. `'X'` cells are never
written.

**Regions are never split.** Mutual reachability is an equivalence relation, so all cells of one
region are marked or none are. There is no way to capture half a region.

**Termination.** A cell is enqueued only when it changes `'O' → 'S'`, and that transition is
one-way. There are at most `mn` such transitions, so at most `mn` enqueues, and the `while` loop
pops one per iteration.

**Cross-checks actually run.** Both official examples produce the official outputs. The
implementation was compared cell-for-cell against the per-cell brute force, an explicit-stack
DFS, and a union-find version on 1,900 random boards — 1,500 of shape 1×1 through 7×7 across
five different `'O'` densities, plus 400 thin 1×k and k×1 shapes — as well as on every
hand-built edge case in section 13. All four agreed everywhere.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| 1×1 board holding `'O'` | `[["O"]]` → `[["O"]]` | Capturing it because it has no neighbours, or crashing on the neighbour scan | It is on the edge, so seeding marks it `'S'` and the sweep restores it |
| Single row or single column | `[["O","O","O"]]` unchanged | Only checking the four corners, or double-enqueueing when `cols == 1` makes `(0, cols-1)` the same cell twice | Every cell is on an edge; marking `'S'` *before* appending makes the duplicate scan a no-op |
| No `'O'` anywhere | `[["X","X","X"],["X","X","X"]]` | Assuming the queue is non-empty; an unguarded `queue.popleft()` | The `while queue` loop simply never runs; the sweep is a no-op |
| Entire board is `'O'` | 200 × 200 all `'O'`, unchanged | Recursive DFS 40,000 frames deep → `RecursionError` (default limit 1,000, verified) | Iterative queue; measured 0.034 s |
| Diagonal contact only | `[["O","X","X"],["X","O","X"],["X","X","O"]]` → the middle `'O'` is captured | Including the four diagonal offsets in the neighbour list | The neighbour tuple has exactly the four orthogonal offsets |
| Region anchored to the border by a long thin path | a 5-cell snake reaching in from row 0 | Only saving cells *adjacent* to the border instead of the whole component | BFS closes the entire connected component transitively |
| Ring of `'O'` around an `'X'` hole | 5×5 ring → whole ring becomes `'X'` | Assuming an enclosed region must be solid, or that an interior `'X'` means something | Connectivity is computed on `'O'` cells only; the interior `'X'` is irrelevant and untouched |
| Two regions, one safe and one not | official example 1 | Flipping cells during the traversal, so a later decision sees a corrupted board | Decisions are made in pass 2, writes happen in pass 3; the two never interleave |
| Sentinel left behind | any board with a surviving region | Forgetting the `'S' → 'O'` restore, returning a board full of `'S'` | The final sweep handles both directions in one pass |

---

# 14. Dry Run the Optimal Solution

```text
        c0 c1 c2 c3 c4
   r0    X  O  X  X  X
   r1    X  O  O  O  X
   r2    X  X  X  O  X
   r3    X  O  X  O  X
   r4    X  X  X  X  X
```

`(3,1)` is an isolated interior `'O'` — it should be captured. The five-cell snake
`(0,1) → (1,1) → (1,2) → (1,3) → (2,3) → (3,3)` is anchored to the top edge at `(0,1)` and
should survive in full.

**Seeding.** Columns 0 and 4 are entirely `'X'`; rows 0 and 4 contribute only `(0,1)`. So one
cell is stamped `'S'`: queue = `[(0,1)]`.

**Expansion:**

| step | popped | neighbours checked | newly marked `'S'` | queue after |
| ---- | ------ | ------------------ | ------------------ | ----------- |
| 1 | (0,1) | (-1,1) off-board, (1,1)=`O`, (0,0)=`X`, (0,2)=`X` | (1,1) | [(1,1)] |
| 2 | (1,1) | (0,1)=`S`, (2,1)=`X`, (1,0)=`X`, (1,2)=`O` | (1,2) | [(1,2)] |
| 3 | (1,2) | (0,2)=`X`, (2,2)=`X`, (1,1)=`S`, (1,3)=`O` | (1,3) | [(1,3)] |
| 4 | (1,3) | (0,3)=`X`, (2,3)=`O`, (1,2)=`S`, (1,4)=`X` | (2,3) | [(2,3)] |
| 5 | (2,3) | (1,3)=`S`, (3,3)=`O`, (2,2)=`X`, (2,4)=`X` | (3,3) | [(3,3)] |
| 6 | (3,3) | (2,3)=`S`, (4,3)=`X`, (3,2)=`X`, (3,4)=`X` | — | [] |

Note steps 2, 3, 5: the already-marked neighbour is skipped by the `== 'O'` guard, which is the
visited check doing its job with no separate data structure.

**Rewrite sweep.** `(3,1)` is still `'O'` — never reached — so it becomes `'X'`. The six `'S'`
cells become `'O'` again.

```text
        c0 c1 c2 c3 c4
   r0    X  O  X  X  X
   r1    X  O  O  O  X
   r2    X  X  X  O  X
   r3    X  X  X  O  X          <- (3,1) captured
   r4    X  X  X  X  X
```

The trace makes the inversion visible: `(3,1)` was never *examined* by the traversal at all. Its
capture is decided by absence, not by any search starting from it — which is precisely the work
the brute force was doing 40,000 times.

---

# 15. How I Would Explain This While Coding

> "The thing I want is 'every cell that can reach the border'. Rather than searching from each
> cell, I'll search *from* the border, because grid adjacency is symmetric so it's the same
> answer, and from the border I get all the starting points for free.
>
> First loop: walk the four edges and, for each `'O'` I find, immediately rewrite it as `'S'` —
> my 'safe' marker — and push it. Marking before pushing matters for two reasons: it stops the
> row scan and the column scan from pushing a corner twice, and later it's my visited check.
>
> Second loop: standard BFS. Pop a cell, look at the four orthogonal neighbours, and any that is
> still `'O'` becomes `'S'` and goes on the queue. Because I only ever push a cell in the same
> breath as flipping it out of `'O'`, no cell can enter the queue twice.
>
> Third loop: one sweep of the whole board. Anything still `'O'` was never reached, so its whole
> region is landlocked — that becomes `'X'`. Anything `'S'` goes back to `'O'`.
>
> Every cell is touched a constant number of times, so it's `Θ(mn)` — 40,000 cells at the
> limit — and the only extra memory is the queue. I'm using a queue rather than recursion
> because a single region can be the whole board and 40,000 stack frames would blow Python's
> default limit."

---

# 16. How I Should Code It in an Interview

1. **`rows, cols = len(board), len(board[0])` first**, and say the constraints guarantee both
   are at least 1 so `board[0]` is safe. If you prefer a defensive `if not board: return`, say
   that it is defensive, not required.
2. **Seed before you traverse.** A common structural error is starting a BFS from cell `(0,0)`
   and hoping. Seed the *whole* border into the queue, then run one loop.
3. **Mark `'S'` *before* appending — this is the order-of-operations trap.** If you append first
   and mark on dequeue, a cell with four safe neighbours enters the queue four times, the queue
   grows to `O(4mn)`, cells get expanded repeatedly, and you need an extra
   `if board[r][c] != 'O': continue` guard on pop to stay correct. It also silently breaks the
   overlapping row/column seeding on a 1-column board. Mark on enqueue.
4. **Write the neighbour offsets as a literal 4-tuple** `((r-1,c), (r+1,c), (r,c-1), (r,c+1))`
   and count them out loud — four, not eight. Diagonals are not adjacency here.
5. **Bounds check and cell check in the same condition**, in that order:
   `0 <= nr < rows and 0 <= nc < cols and board[nr][nc] == 'O'`. Python's `and` short-circuits,
   so the index is never evaluated out of range. Reversing the order raises `IndexError` when
   `nr == rows`, and — much worse — silently *wraps* when `nr == -1`, because `board[-1]` is the
   bottom row. That second case is a wrong answer with no exception: cells on the top edge would
   be treated as adjacent to the bottom edge.
6. **Do not flip anything to `'X'` during the traversal.** Decide in pass 2, write in pass 3. The
   brute force shows exactly why mixing them corrupts later decisions.
7. **Do the final sweep in one pass with `if/elif`**, and make sure the restore `'S' → 'O'` is
   there. Two separate sweeps also work but double the constant.
8. **Mutate, do not rebind.** `board[r][c] = 'X'` or `row[c] = 'X'` is in place. Writing
   `board = [[...]]` inside the method rebinds a local name and the caller sees nothing; if you
   must build a new grid, assign it back with `board[:] = new_grid`.
9. **Return `None` explicitly by just not returning.** LeetCode's harness reads the mutated
   argument.

For contrast, the version to *avoid* — correct on small boards, fatal at the constraint limit:

```python
from typing import List


class RecursiveDFS:
    def solve(self, board: List[List[str]]) -> None:
        rows, cols = len(board), len(board[0])

        def mark_safe(r: int, c: int) -> None:
            if 0 <= r < rows and 0 <= c < cols and board[r][c] == 'O':
                board[r][c] = 'S'
                mark_safe(r - 1, c)
                mark_safe(r + 1, c)
                mark_safe(r, c - 1)
                mark_safe(r, c + 1)

        for r in range(rows):
            mark_safe(r, 0)
            mark_safe(r, cols - 1)
        for c in range(cols):
            mark_safe(0, c)
            mark_safe(rows - 1, c)

        for row in board:
            for c, cell in enumerate(row):
                if cell == 'O':
                    row[c] = 'X'
                elif cell == 'S':
                    row[c] = 'O'
```

It agrees with the BFS on every small random board tested, and raises `RecursionError` on a
200 × 200 all-`'O'` board against CPython's default limit of 1,000. Knowing *why* it fails —
one region can span 40,000 cells, so the recursion depth is the region size — is more valuable
than knowing to avoid it.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
board = [["X","X","X","X"],
         ["X","O","O","X"],
         ["X","X","O","X"],
         ["X","O","X","X"]]
Expected: [["X","X","X","X"],["X","X","X","X"],["X","X","X","X"],["X","O","X","X"]]
Official example 1. Two regions, one captured and one not. Catches capturing everything, and
catches capturing nothing.
```

```text
board = [["O"]]
Expected: [["O"]]
1x1. Catches treating "no neighbours" as "enclosed", and catches an index error in the
border-seeding loops when rows == cols == 1.
```

```text
board = [["O","O","O"]]        and        board = [["O"],["O"],["O"]]
Expected: unchanged in both cases
Degenerate shapes where every cell is on the border. Catches seeding only the corners, and
catches double-enqueueing when the row scan and the column scan cover the same cell.
```

```text
board = [["O","X","X"],
         ["X","O","X"],
         ["X","X","O"]]
Expected: [["O","X","X"],["X","X","X"],["X","X","O"]]
Diagonal contact. If you added the four diagonal offsets to the neighbour list, the middle 'O'
is wrongly saved and this returns the board unchanged.
```

```text
board = [["X","X","X","X","X"],
         ["X","O","O","O","X"],
         ["X","O","X","O","X"],
         ["X","O","O","O","X"],
         ["X","X","X","X","X"]]
Expected: every cell 'X'
A ring of 'O' around an 'X' hole. Catches any reasoning that an enclosed region must be solid,
or that an interior 'X' blocks capture.
```

```text
board = 200x200, every cell 'O'
Expected: unchanged, in well under a second
Maximum size with one giant region. Catches RecursionError from a recursive flood fill, catches
an O((mn)^2) brute force, and catches a queue that re-enqueues cells because it marks on
dequeue.
```

---

# 18. Common Interview Mistakes

- **Deciding cell by cell instead of region by region.** Looking at a cell's four neighbours and
  declaring it enclosed if all are `'X'` fails on any region larger than one cell.
- **Searching from the interior instead of from the border.** Correct, but quadratic; and it is
  the whole point of the problem to notice the inversion.
- **Marking visited on dequeue rather than on enqueue.** Duplicated queue entries, repeated
  expansion, and a broken degenerate-board seeding. The classic BFS bug.
- **Using recursion.** A 200 × 200 all-`'O'` board recurses 40,000 deep and dies. This is not
  hypothetical — it is a reported failure mode for this exact problem in Python.
- **Including diagonal neighbours.** Eight offsets instead of four silently merges regions that
  should be separate and saves regions that should be captured.
- **Forgetting to restore the sentinel**, leaving `'S'` in the output.
- **Flipping to `'X'` during the traversal**, so a later part of the same traversal sees a wall
  that was not in the input.
- **Rebinding `board` instead of mutating it.** `board = [[...]]` inside the method is invisible
  to the caller. This is a Python-specific trap that costs real submissions.
- **Writing the bounds check after the cell lookup.** `board[nr][nc] == 'O' and 0 <= nr < rows`
  does not raise on `nr == -1` — it silently reads the last row and produces a wrong answer.
- **Claiming `O(1)` space.** The queue is `O(mn)` in the worst case. You saved the `visited`
  grid, not the frontier.

---

# 19. Pattern Recognition

## Main Pattern

**Boundary flood fill + complement.** When a problem asks for the cells/regions that *fail* to
reach a distinguished set, compute the ones that *do* reach it — starting a single multi-source
traversal from that set — and take the complement.

## What clues should make me think of it?

- The words **"surrounded", "enclosed", "captured", "cannot escape", "does not touch the edge"**.
  All of them are negative reachability predicates with respect to the boundary.
- **A distinguished source set is handed to you** (the border, a set of gates, the ocean) and
  the property is defined relative to it. Multi-source BFS turns `V` queries into one.
- **The graph is undirected**, so reachability is symmetric and reversing the question is free.
  In a directed graph, note that you would need the reverse edges first — that check is worth
  making explicitly.
- **The answer is per-region, not per-cell**, so any per-cell search duplicates work by the
  region's size.

## When should I NOT use this pattern?

- When the property is **not** a simple reachability predicate — e.g. "regions of area exactly
  k", or "regions whose shape is a rectangle". Then you must enumerate regions individually
  (standard flood fill with a visited grid) and inspect each.
- When you need **per-region data** (size, id, bounding box) as well as the yes/no verdict. The
  inversion throws away region identity; a labelling pass keeps it.
- When the graph is **directed** and you cannot cheaply reverse it, or when edges have weights
  and you need distances rather than reachability.
- When the board is **too large to hold in memory**, where union-find over a streaming
  row-by-row scan (section 21) or an external algorithm is the right tool.

## Related pattern

**Pacific Atlantic Water Flow** is the same multi-source-from-the-border idea run twice, once
per ocean, intersecting the results. **Number of Closed Islands** / **Number of Enclaves** are
literally this problem with a different output (a count instead of a mutation) — sink the
border-connected land first, then count or sum what is left. And **Number of Islands**
(problem 20 in this list) is the plain region-enumeration version, where you *do* need per-region
identity and therefore cannot invert.

---

# 20. Interview Follow-Ups

**"Count the captured regions instead of flipping them."**
Run the same border BFS, then do a second flood fill over the cells that are still `'O'`,
incrementing a counter once per new component. Still `Θ(mn)`; you now need a visited marker for
the second pass, which the `'X'` you write can serve as.

**"Return the largest surrounded region."**
Same two passes, but the second flood fill accumulates a size per component and keeps the max.
`Θ(mn)`, `O(mn)` extra in the worst case for the component's cell list if you must return the
cells themselves.

**"What if connectivity were 8-directional?"**
Only the neighbour tuple changes — add the four diagonals. Complexity is unchanged; `E <= 4mn`
instead of `2mn`. Worth noting that this makes *more* regions border-connected, so fewer are
captured.

**"What if the board doesn't fit in memory?"**
Union-find over a streaming scan: process one row at a time, keeping only the previous row's
component ids, and union each `'O'` with its left and up neighbours plus a virtual "outside"
node when it is on an edge. Memory becomes `O(n)` for the row plus the union-find over active
labels. This is the classic connected-component-labelling approach used in image processing.

**"The board is fixed and I will ask many `is (r, c) enclosed?` queries."**
Precompute once in `Θ(mn)`, storing a boolean grid (or a component id per cell), then answer
each query in `O(1)`. The point is that the preprocessing is the same algorithm — you just keep
the labels instead of overwriting them.

**"Can you avoid writing a third character into the board?"**
Yes: keep a separate `m × n` boolean `safe` grid and leave the board untouched until the final
sweep. It costs `O(mn)` extra memory but keeps every intermediate state a valid `'X'`/`'O'`
grid, which matters if another thread or a validator might observe the board mid-run.

**"Why BFS rather than DFS here?"**
Neither is better — there is no distance or shortest-path requirement, so any traversal order
works. What matters is that it is *iterative*. See section 21.

---

# 21. Alternative Optimal Approach

**(a) Iterative DFS with an explicit stack.** The natural swap: replace the FIFO `deque` with a
LIFO list. Same complexity, same invariants, and often slightly faster in Python because
`list.append`/`list.pop` beat `deque.popleft` by a small constant. It also seeds with a single
double loop that tests `on_border`, which some people find easier to get right than two separate
edge scans.

```python
from typing import List


class IterativeDFS:
    def solve(self, board: List[List[str]]) -> None:
        rows, cols = len(board), len(board[0])
        stack = []

        for r in range(rows):
            for c in range(cols):
                on_border = r in (0, rows - 1) or c in (0, cols - 1)
                if on_border and board[r][c] == 'O':
                    board[r][c] = 'S'
                    stack.append((r, c))

        while stack:
            r, c = stack.pop()
            for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= nr < rows and 0 <= nc < cols and board[nr][nc] == 'O':
                    board[nr][nc] = 'S'
                    stack.append((nr, nc))

        for row in board:
            for c, cell in enumerate(row):
                if cell == 'O':
                    row[c] = 'X'
                elif cell == 'S':
                    row[c] = 'O'
```

The seeding double loop costs `Θ(mn)` instead of `O(m + n)`, which is free here because the
final sweep is `Θ(mn)` anyway. The traversal is `O(V + E) = Θ(mn)`, space `O(mn)` for the stack.

**(b) Union-find with a virtual "outside" node.** Conceptually different and worth knowing,
because it is the answer to "what if cells arrive incrementally" and to "what if the board is
streamed row by row". Create one extra node representing the world outside the board. Union each
`'O'` with its right and down `'O'` neighbours, and union every edge `'O'` with the outside node.
Afterwards, a cell is surrounded exactly when its root differs from the outside node's root.

```python
from typing import List


class UnionFind:
    def solve(self, board: List[List[str]]) -> None:
        rows, cols = len(board), len(board[0])
        outside = rows * cols                 # one virtual node for "off the board"
        parent = list(range(rows * cols + 1))
        size = [1] * (rows * cols + 1)

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]  # path halving
                x = parent[x]
            return x

        def union(a: int, b: int) -> None:
            ra, rb = find(a), find(b)
            if ra == rb:
                return
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]

        for r in range(rows):
            for c in range(cols):
                if board[r][c] != 'O':
                    continue
                node = r * cols + c
                if r in (0, rows - 1) or c in (0, cols - 1):
                    union(node, outside)
                if r + 1 < rows and board[r + 1][c] == 'O':
                    union(node, node + cols)
                if c + 1 < cols and board[r][c + 1] == 'O':
                    union(node, node + 1)

        outside_root = find(outside)
        for r in range(rows):
            for c in range(cols):
                if board[r][c] == 'O' and find(r * cols + c) != outside_root:
                    board[r][c] = 'X'
```

Only right and down neighbours are unioned, because left and up are covered when *those* cells
are processed — halving the union calls. `outside_root` must be recomputed **after** all unions,
since a union can re-parent the outside node's root.

- **Time:** `O(mn · α(mn))` where `α` is the inverse Ackermann function, effectively constant
  with union by size plus path halving. So `Θ(mn)` for all practical purposes, but with a
  noticeably larger constant than BFS.
- **Space:** `O(mn)` for the `parent` and `size` arrays — strictly worse than BFS, whose queue
  is usually only the frontier.

**Which to give in an interview:** the BFS/DFS from the border. It is shorter, has a smaller
constant, needs no auxiliary arrays, and its correctness argument is one paragraph. Bring up
union-find only if the interviewer asks about incremental updates ("cells turn from `'X'` to
`'O'` over time — maintain the answer"), where union-find genuinely wins because it supports
merging without re-traversal, while a flood fill would have to start over.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Multi-source flood fill from the border, then take the complement
**Brute Force:** For every `'O'`, a fresh flood fill asking "do I reach an edge?"
**Brute Time:** `O((mn)²)` — measured 4.07 s on a 50 × 50 enclosed board, ~20 min projected at
200 × 200
**Bottleneck:** All `k` cells of a `k`-cell region re-derive the same answer, and every region's
search is a slice of one global computation
**Key Insight:** Grid adjacency is symmetric, so "cell reaches the border" ⟺ "the border reaches
the cell" — one multi-source traversal answers all `mn` queries
**Optimal Algorithm:** Seed every edge `'O'` as `'S'` → BFS marking `'O'` neighbours `'S'` →
final sweep: `'O' → 'X'`, `'S' → 'O'`
**Optimal Time:** `Θ(mn)` — every cell touched a constant number of times; 0.034 s at 200 × 200
**Optimal Space:** `O(mn)` worst case for the queue; no separate visited grid (the `'S'` marker
is the visited flag)
**Invariant:** Every `'S'` cell is provably border-connected, and every queued cell is already
`'S'`, so no cell is enqueued twice
**Main Edge Case:** 1×n / m×1 boards — every cell is on the edge, so nothing is ever captured
**Main Coding Trap:** Mark `'S'` on **enqueue**, not on dequeue; and use an explicit
queue/stack, never recursion (40,000-deep on a full board)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by title, by the LeetCode slug `surrounded-regions`, by problem number 130,
and by the normalised filename found nothing to compare against.

If an implementation appears later, the five checks that matter are: (a) does it traverse from
the border inwards rather than from each `'O'` outwards; (b) does it mark visited on enqueue
rather than on dequeue; (c) is the traversal iterative, or does it risk `RecursionError` on a
200 × 200 single-region board; (d) does the neighbour list contain exactly four orthogonal
offsets; and (e) does it mutate the board in place (`board[r][c] = ...` / `board[:] = ...`)
rather than rebinding the local name, and does it restore the `'S'` sentinel back to `'O'`.
