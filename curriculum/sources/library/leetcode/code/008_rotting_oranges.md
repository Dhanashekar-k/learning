# Rotting Oranges

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/rotting-oranges
**Topics:** Array, Breadth-First Search, Matrix
**Main Pattern:** Multi-Source BFS on a grid (BFS level = elapsed minute)
**CSV Position:** 8
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an `m x n` grid where each cell is `0` (empty), `1` (fresh orange) or `2` (rotten
orange). Time moves in discrete minutes; during each minute **every** fresh orange sharing an
edge with **any** rotten orange turns rotten. Return the number of minutes until no fresh
orange is left, or `-1` if some fresh orange never rots.

The wording details that change the code:

- **"4-directionally adjacent"** — up, down, left, right. No diagonals. With diagonals
  `[[2,0],[0,1]]` would answer 1; as written it answers `-1`.
- **The spread is simultaneous.** Ten rotten oranges all infect their neighbours during the
  same minute; it is not one orange per minute. This is what breaks a loop that just drains a
  queue as fast as it can.
- **A `0` is a wall, not a corridor.** Rot cannot pass through an empty cell. That is the only
  reason `-1` is possible on a grid that looks connected.
- **The answer can be `0`.** No fresh oranges at minute 0 — all zeros, all rotten, or `[[0,2]]`
  — means zero minutes elapse. Not 1, not `-1`.
- Constraints: `1 <= m, n <= 10`, so at most **100 cells**, and the grid is never empty.

What makes it interesting is not the simulation. It is noticing that the minute a particular
orange rots is exactly its **shortest-path distance to the nearest orange that was already
rotten at the start**, measured in 4-directional steps through non-empty cells. Once you see
that, the problem stops being "simulate a spreading fire" and becomes "compute
distance-to-nearest-source for every cell, then take the maximum".

---

# 2. What Should I Say First in an Interview?

1. Restate it as a spreading process, stressing that the spread is **simultaneous**.
2. Confirm the two rules that decide the answer: 4-directional only, and `0` blocks the spread.
3. Ask about the two answers that are not a plain minute count — the no-fresh-oranges case and
   what `-1` really means.
4. Walk a tiny example so the interviewer sees you understand "one minute = one layer".
5. Name the direct simulation and its cost, then say what you would rather do.

Something you could actually say:

> "So I've got a grid of empty cells, fresh oranges and rotten oranges. Each minute every fresh
> orange next to a rotten one — up, down, left, right — goes rotten, and they all go at once. I
> want the minutes until nothing fresh is left, or −1 if something can never be reached. Take
> `[[2,1,1],[1,1,0],[0,1,1]]`: minute one, the corner's two neighbours rot; minute two, two
> more; the bottom-right orange goes last at minute four. The straightforward approach is to
> simulate minute by minute, rescanning the whole grid each time. That works, but notice what
> the answer actually *is* — the minute an orange rots is its distance to the nearest orange
> that started rotten. So this is shortest path on an unweighted grid with several sources,
> which means one breadth-first search."

---

# 3. Clarifying Questions

- **May I mutate the input grid?** It decides whether I need a separate `visited` matrix or can
  reuse the grid itself as the visited marker.
- **A grid of pure zeros — is that 0?** (Yes; "no cell has a fresh orange" is already true.)
  Worth confirming, because it is the case people return `-1` for by accident.
- **Can I assume the grid is rectangular and non-empty?** The constraints say yes, so `grid[0]`
  is safe to index — but I would say I am relying on that rather than silently assuming it.

Do **not** ask whether diagonals count or whether `0` cells conduct rot; the statement answers
both, and asking signals you did not read it.

**Which constraints actually decide the algorithm:** almost uniquely for a Medium, the *size*
constraint decides nothing. `m, n <= 10` caps the grid at 100 cells, so even an
`O((mn)²) = 10⁴` simulation runs instantly and the brute force in section 5 is genuinely
accepted by the judge. The interviewer is not testing whether you can hit a time limit — they
are testing whether you recognise the shortest-path structure. Say the quiet part out loud:
*"the constraints don't force BFS, but the problem shape does, and BFS is what survives when the
grid is 10⁵ × 10⁵."* The constraint that does bite is on **values**: cells hold only `0/1/2`, so
the grid can double as its own visited marker.

---

# 4. What Should I Notice?

### "Every minute, any fresh orange adjacent to a rotten one becomes rotten"

This describes a wavefront. At minute 0 the wave is the set of initially rotten cells; at minute
1 it is everything one step out; at minute 2, two steps out. A process that expands by exactly
one edge per time unit from a known starting set is the definition of **breadth-first search**,
which discovers vertices grouped by distance, one full layer at a time. The correspondence is
not an analogy, it is an equality: *the cells newly rotten at minute t are exactly BFS layer t*.

### "Minimum number of minutes"

"Minimum" plus an **unweighted** graph (every step costs exactly one minute, no cell is slower
than another) is the signature of BFS specifically. Different per-cell costs would mean
Dijkstra. Unweighted + minimum = BFS — and DFS is actively wrong here, reporting 8 instead of 4
on the grid in section 18.

### There can be many rotten oranges at the start

This is what separates the problem from a plain "shortest path from A to B". The process starts
from a **set** of sources at once, and each fresh orange belongs to whichever source reaches it
first. The naive reading — run a BFS per rotten orange and take the minimum — is the thing to
avoid; the fix is to seed the queue with *all* sources before the first pop. Formally that is a
virtual super-source joined to every rotten cell by a zero-cost edge. Practically it is one line
in the initialisation.

### "If this is impossible, return -1"

A `-1` question on a grid is a **reachability** question. A fresh orange stays fresh precisely
when no path of 4-adjacent non-empty cells connects it to a source — its connected component
contains no rotten orange. No separate components pass is needed: BFS visits exactly the
reachable cells, so "anything still fresh when the queue drains" is the answer. Counting fresh
oranges up front and decrementing beats rescanning at the end, and doubles as a loop guard.

### The grid is an implicit graph over a 3-value alphabet

Cells are vertices; edges join 4-adjacent cells, generated on demand from a `directions` tuple
rather than stored. So `V = mn`, `E ≤ 2mn`, and any `O(V + E)` algorithm is `O(mn)` here. The
tiny value alphabet adds a bonus: writing `2` into a cell *is* marking it visited, since the
only cells ever enqueued are ones currently holding `1`.

---

# 5. Brute-Force Approach

## Intuition

Do exactly what the problem says. Repeat: scan the whole grid, find every fresh orange next to a
rotten one, rot them all, add one to the clock. Stop when a full scan produces no new rot. Then
if any fresh orange survives the answer is `-1`, otherwise it is the clock.

The one thing that must be right even here is **simultaneity**. If you rot cells as you find
them, an orange that rots at the top of a sweep infects its neighbour later in the *same* sweep
and the wavefront runs away — `[[2,1,1,1,1]]` would answer 1 instead of 4. So collect the
victims into a list first, then apply them all after the scan finishes.

## Algorithm

1. Repeat: collect into `to_rot` every in-bounds `1`-neighbour of every `2` cell; break if it is
   empty; otherwise write `2` into each of them and do `minutes += 1`.
2. Scan once more; if any `1` remains, return `-1`. Otherwise return `minutes`.

## Python Code

```python
from typing import List


class Solution:
    def orangesRotting(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        directions = ((1, 0), (-1, 0), (0, 1), (0, -1))
        minutes = 0

        while True:
            # Collect this minute's victims BEFORE changing anything, so an
            # orange that rots now cannot also infect a neighbour now.
            to_rot = []
            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] == 2:
                        for dr, dc in directions:
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                                to_rot.append((nr, nc))

            if not to_rot:
                break

            for r, c in to_rot:
                grid[r][c] = 2
            minutes += 1

        for row in grid:
            if 1 in row:
                return -1
        return minutes
```

## Time Complexity

One sweep visits all `mn` cells with at most 4 constant-time neighbour tests each, so a sweep is
`O(mn)`. Every sweep except the last converts at least one fresh orange, and there are at most
`mn` fresh oranges, so the loop runs at most `mn + 1` times. Multiplying gives **O((mn)²)**.

At the ceiling `m = n = 10` that is `100 × 100 = 10⁴` cell visits — microseconds. **This brute
force is accepted by LeetCode**, and it is worth saying so rather than pretending it TLEs.

## Space Complexity

**O(mn)** worst case for the `to_rot` list — a single minute can rot up to `mn - 1` oranges
(a grid rotten everywhere but one row rots that whole row at once). Rotting in place with a
temporary marker value like `3` drops this to `O(1)` auxiliary. The grid is input, not auxiliary.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is easy to name: **every minute, the algorithm re-examines every rotten orange
in the grid, including ones that rotted twenty minutes ago and are now surrounded entirely by
rot and walls.** Those cells can never cause another cell to rot — they are finished — yet each
sweep pays four bounds checks and four array reads for each of them, forever. It also re-walks
every `0` cell and every settled cell nowhere near the action.

The useful work at minute `t` is confined to a thin **frontier**: the cells that rotted at
minute `t - 1`. On a 10 × 10 grid the overhead is invisible; on a 2000 × 2000 grid with a
snake-shaped path the clock runs for ~4×10⁶ minutes at 4×10⁶ cell visits each — about 10¹³
operations.

A second brute force is worth naming because it is what people reach for once they *do* spot the
shortest-path framing: run a separate single-source BFS from each rotten orange, keep the
per-cell minimum, take the maximum over fresh cells. That is also `O((mn)²)` — up to `mn`
sources at `O(mn)` each — and it is the version the optimal solution directly collapses.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct repetitions, worth separating because the same mechanism kills both.

**Repetition A — re-scanning dead cells.** The sweep asks, once per minute, of every one of the
`mn` cells: "are you rotten, and do you have a fresh neighbour?" For a cell that rotted long ago
with only rotten or empty neighbours, the answer is permanently no, and we ask anyway. Across
`T` minutes we ask `T × mn` questions when only about `mn` can ever be productive — each cell is
genuinely *active* for exactly one minute of its life, the minute right after it rots.

**Repetition B — re-deriving the same distances.** The per-source BFS variant computes, for a
fresh cell `x`, its distance from source `s₁`, then from `s₂`, and so on, keeping the minimum.
Only the smallest one ever affects the answer, so we compute `k` numbers per cell and discard
`k - 1` of them.

## What information do I wish I had?

> "For every cell, I wish I knew — in one pass, not one pass per source — the number of steps to
> the **nearest** initially rotten orange, walking only through orange cells."

Call it `rot_time(cell)`, or `∞` if no such walk exists. With that table the problem collapses to
two lines: the answer is `max(rot_time(x))` over initially fresh cells `x`, and `-1` if any of
those is `∞`. (An empty maximum — no fresh cells — is 0.)

And a second, operational wish that removes repetition A:

> "I wish I only ever touched a cell during the single minute when it can do something — the
> minute right after it turns rotten."

## What data structure or technique provides that?

A **FIFO queue seeded with every source at once**: multi-source BFS.

Why FIFO specifically: BFS's defining property is that it dequeues vertices in non-decreasing
order of distance from the start set. So the *first* time a cell is reached, it is reached along
a shortest walk, and its distance can be finalised immediately and never revisited. That is
wish #1 — the whole nearest-source table built in one sweep. A LIFO stack destroys the property
(that is DFS, which yields *some* path length, not the shortest). A priority queue also works
but is strictly heavier: Dijkstra's `O(E log V)` buys nothing when every edge weighs the same.

Why seeding all sources at distance 0 is legitimate: imagine one virtual vertex `S` joined to
every initially rotten cell by a cost-0 edge. Then `rot_time(x)` is exactly `dist(S, x)`, and a
BFS from `S` would pop all the rotten cells first (all at distance 0) before proceeding outward.
Putting them all in the queue before the first pop is that BFS with `S` elided. Nothing in BFS's
correctness argument requires a single start vertex — it requires that the queue's contents are
ordered by distance, and a queue initialised with a whole equal-distance layer satisfies that
from the start.

The queue also grants the operational wish for free: a cell enters when it rots and leaves one
round later, so it is active for exactly one round — repetition A gone by construction.

The last piece turns distances back into a clock. I never need the table, only its maximum. So
process the queue in **rounds**, each draining exactly the cells present when it began: round
number = distance = minute, and one counter replaces the whole `dist` matrix.

## What complexity does that remove?

The outer repetition, entirely. Instead of `T` sweeps of `mn` cells (or `mn` BFS runs of `mn`
cells), every cell is enqueued at most once, dequeued at most once, and inspected as a neighbour
at most four times: **O((mn)²) → O(mn)** time, space staying **O(mn)** for the queue with *no*
visited matrix at all. The `-1` detection gets simpler too — instead of a final rescan or a
components argument, keep a running `fresh_count` and read it once at the end.

---

# 7. Optimal Approach

## Core Idea

One pass over the grid does two jobs: push every rotten cell into a queue (the BFS sources, all
at time 0) and count the fresh oranges. If the fresh count is already zero, return 0.

Then repeat rounds. Each round is one minute: snapshot the queue's length, pop exactly that
many cells, and for each, rot every in-bounds fresh neighbour — writing `2`, decrementing
`fresh_count`, pushing it for the *next* round. Increment the clock once per round. Stop when
the queue empties or nothing fresh remains. Return the clock if `fresh_count` reached 0, else
`-1`.

## Why This Works

Define `rot_time(x)` as the length of the shortest 4-directional walk from `x` to any initially
rotten cell through cells holding `1` or `2` (so `0` blocks), or `∞` if none exists. Two facts:

1. **BFS computes `rot_time` correctly** — the standard BFS property, with multi-source seeding
   justified by the super-source reduction above.
2. **`rot_time(x)` is the actual minute `x` rots.** The rule says `x` is rotten at minute `t` iff
   some neighbour was rotten at `t - 1`. That recurrence — one more than the minimum over
   neighbours — *is* the unweighted shortest-path recurrence. Section 12 does the induction.

So the last orange to rot is the fresh cell with the largest finite `rot_time`, and the number
of rounds performed is exactly that value.

## Invariant

Number the rounds `k = 1, 2, 3, …`. **At the moment round `k` begins:**

- the queue holds **exactly** the cells with `rot_time == k - 1`, and nothing else;
- every cell with `rot_time <= k - 1` holds the value `2`;
- every cell still holding `1` has `rot_time >= k` (possibly `∞`);
- `fresh_count` equals the number of cells still holding `1`;
- `minutes == k - 1`.

Three consequences fall straight out:

- Snapshotting `len(queue)` before the inner loop is what preserves the first clause: cells
  appended during round `k` have `rot_time = k` and must wait for round `k + 1`. Without the
  snapshot one round drains the whole queue and the clock reads 1.
- Because a cell flips to `2` at **enqueue** time, not dequeue time, no cell is enqueued twice —
  a second discoverer in the same round sees `2`, not `1`. This bounds the queue by `mn` and the
  runtime by `O(mn)`.
- When the loop exits with `fresh_count > 0`, some cell holds `1` while the queue is empty. An
  empty queue means nothing has `rot_time = k - 1`, so nothing can have `rot_time = k` either.
  That cell's `rot_time` is `∞`: unreachable. Hence `-1`.

---

# 8. Step-by-Step Optimal Algorithm

1. Read `rows = len(grid)` and `cols = len(grid[0])`.
2. Create an empty `deque` called `queue`; set `fresh_count = 0`.
3. Sweep every cell `(r, c)` once: if it holds `2`, append `(r, c)` to `queue`; else if it holds
   `1`, increment `fresh_count`. Ignore `0` cells — they are walls.
4. If `fresh_count == 0`, return `0` now. This covers the empty grid, the all-rotten grid and
   `[[0,2]]`, and stops the main loop from ever counting a spurious minute.
5. Set `minutes = 0` and `directions = ((1,0), (-1,0), (0,1), (0,-1))`.
6. While `queue` is non-empty **and** `fresh_count > 0`:
   1. `minutes += 1` — this round is one elapsed minute.
   2. `level_size = len(queue)`, captured **before** any pops.
   3. Repeat `level_size` times: pop `(r, c)`; for each `(dr, dc)`, let `nr, nc = r+dr, c+dc`;
      if in bounds **and** `grid[nr][nc] == 1`, set it to `2`, decrement `fresh_count`, and
      append `(nr, nc)`.
7. Return `minutes` if `fresh_count == 0`, otherwise `-1`.

The two orderings carrying all the risk: **snapshot the level size before popping** (6.2) and
**write the `2` at enqueue time** (6.3).

---

# 9. Optimal Python Solution

```python
from collections import deque
from typing import List


class Solution:
    def orangesRotting(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        queue = deque()
        fresh_count = 0

        # Every orange that is already rotten is a BFS source at time 0.
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 2:
                    queue.append((r, c))
                elif grid[r][c] == 1:
                    fresh_count += 1

        if fresh_count == 0:
            return 0

        minutes = 0
        directions = ((1, 0), (-1, 0), (0, 1), (0, -1))

        while queue and fresh_count > 0:
            minutes += 1
            # len(queue) is snapshotted here: exactly the cells that rotted at
            # minute `minutes - 1`. Anything appended below belongs to the next
            # minute and must not be processed in this round.
            for _ in range(len(queue)):
                r, c = queue.popleft()
                for dr, dc in directions:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                        grid[nr][nc] = 2  # mark on ENQUEUE, not on dequeue
                        fresh_count -= 1
                        queue.append((nr, nc))

        return minutes if fresh_count == 0 else -1
```

`range(len(queue))` evaluates `len(queue)` exactly once, when the `range` object is built — that
is why the snapshot survives the appends inside the body.

---

# 10. Optimal Complexity

## Time Complexity

**O(m · n).** The initialisation sweep touches each of the `mn` cells once. A cell is appended
only when it holds `1`, and the same statement that appends it writes `2` into it — so **no cell
is enqueued twice**, and total enqueues and dequeues are each ≤ `mn`. Each dequeue does exactly
4 neighbour computations of constant cost, summing to `4mn`. Total `mn + mn + 4mn = O(mn)`.

In graph terms `V = mn`, `E ≤ 2mn`, so this is the textbook `O(V + E)` BFS bound specialised to
a grid. Nothing is amortized — every bound is a hard per-cell count. The round count equals the
largest finite `rot_time` (at most `mn - 1`), but that does **not** multiply the cost: the rounds
*partition* the dequeues rather than repeat them.

## Space Complexity

**O(m · n)** auxiliary, all of it the queue. Peak queue size is the largest BFS layer plus,
transiently, part of the next — worst case `Θ(mn)`, since an entirely rotten grid queues all
`mn` cells at initialisation and a grid rotten along one row rots two adjacent rows in one
minute. Even a single corner source gives layers of size `Θ(min(m, n))`, so this does not reduce
to `O(1)`.

There is **no visited matrix** — writing `2` serves that purpose, the one concrete saving from
being allowed to mutate. Forbid mutation and you add a `visited` or `dist` matrix, still `O(mn)`
with a larger constant. No recursion, so no stack depth to worry about.

---

# 11. Why Is This Optimal?

**In time, yes, up to constant factors, with an easy lower-bound argument.** Any correct
algorithm must read every cell. Suppose one returns its answer without ever reading cell
`(r, c)`. An adversary sets that cell to `1` and walls it off with zeros; the true answer becomes
`-1` while the algorithm's answer is unchanged. So reading all `mn` cells is necessary, giving
**Ω(mn)**, and this algorithm is `O(mn)`.

**In space, the O(mn) queue is not provably forced, but no better bound is known here.** You can
shave the queue by encoding rot times in the grid (write `minute + 2` and sweep for cells
labelled `minute + 1`), but that trades the queue for repeated scans and pushes time back toward
`O((mn)²)`. Within `O(mn)` time, a frontier of `Θ(mn)` cells is genuinely what you must hold.

---

# 12. Correctness Reasoning

**Claim 1 — the process rule *is* the BFS recurrence.** Let `R(t)` be the cells rotten at the end
of minute `t`. The statement defines `R(0)` as the initially rotten cells and
`R(t) = R(t-1) ∪ { x : grid[x] == 1 and x is 4-adjacent to some cell of R(t-1) }`. Define
`rot_time(x) = min { t : x ∈ R(t) }`. By induction on `t`, a cell enters `R(t) \ R(t-1)` exactly
when its nearest member of `R(0)` is `t` steps away through non-empty cells: it needs a
neighbour that entered at `t - 1`, which by hypothesis sits at distance `t - 1`. So `rot_time` is
the shortest-path distance from the source set — no simulation is required to know it.

**Claim 2 — round `k` rots exactly the cells with `rot_time = k`.** Induction on `k`. Base
`k = 1`: the queue holds exactly the initially rotten cells, i.e. `rot_time = 0`, by construction
of the initialisation sweep. Step: assume the queue at the start of round `k` is
`{x : rot_time(x) = k-1}`. Round `k` pops all of them and marks every fresh 4-neighbour. A fresh
cell `y` is marked iff it still holds `1` and has a neighbour at distance `k - 1`, i.e. iff
`rot_time(y) = k` and it was not already marked earlier — and it cannot have been, since by
hypothesis earlier rounds marked only strictly smaller `rot_time`. Duplicate discovery *within*
round `k` is impossible because the first discoverer writes `2` before any other neighbour looks.
So the queue at the start of round `k + 1` is exactly `{x : rot_time(x) = k}`.

**Claim 3 — the returned number is right.** If `fresh_count` hits 0, it did so during some round
`k`, which by Claim 2 rotted the cells of `rot_time = k`. The loop guard then fails, so
`minutes = k` = the largest finite `rot_time` among originally fresh cells — exactly when the
last orange rots. The counter cannot overshoot: `minutes` increments at the top of a round, and
the only round after which we return it is one that drove `fresh_count` to zero, i.e. a
productive round.

**Claim 4 — `-1` fires exactly when it should.** If the queue empties with `fresh_count > 0`,
then by Claim 2 nothing has `rot_time = k - 1`, so nothing can have any larger finite
`rot_time`; every remaining fresh cell is at `∞`. Conversely if some fresh cell is unreachable,
BFS never reaches it, `fresh_count` never hits 0, and the queue must eventually empty since
total enqueues are bounded by `mn`.

**Claim 5 — the `fresh_count == 0` early return is load-bearing.** Without it, `[[2,2]]` enters
the loop with a non-empty queue, increments `minutes` to 1, rots nothing, exits with
`fresh_count == 0`, and returns **1** instead of 0.

**Termination.** Every round pops at least one cell and total enqueues are bounded by `mn`, so
at most `mn` rounds occur.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| No fresh oranges at the start | `[[0,2]]`, `[[2,2],[2,2]]` | Loop runs a barren round and returns 1 instead of 0 | `fresh_count == 0` early return fires before the loop; the `fresh_count > 0` guard is a second net |
| No oranges at all | `[[0]]`, `[[0,0],[0,0]]` | Returning `-1` because "nothing rotted" | `fresh_count == 0` → 0; the asked-for condition is already true |
| No rotten orange anywhere | `[[1,1],[1,1]]` | Returning 0 because the queue is empty and the loop never runs | Loop body never executes; `fresh_count = 4 > 0` → `-1` |
| Fresh orange walled off by zeros | `[[2,1,1,1,1,0,1,1,1,1]]` | Answering with the reachable part's time (4) instead of `-1` | Blocked cells are never enqueued, so `fresh_count` stays positive when the queue drains |
| Several sources spreading at once | `[[2,1,1,1,1,1,1,1,2]]` → 4 | Seeding BFS from only the first rotten cell found, giving 7 | All `2` cells enter the queue during initialisation, so wavefronts meet in the middle |
| Minimum grid, single cell | `[[1]]` → `-1`; `[[2]]` → 0 | `len(grid[0])` on an assumed-2D input; off-by-one in bounds checks | `rows = cols = 1`; all four neighbours fail the bounds test; fresh-count logic decides |
| Longest possible chain | `[[2,1,1,1,1,1,1,1,1,1]]` → 9 | Counting *layers* rather than *minutes*, returning 10 | `minutes` increments once per round; the loop stops the instant `fresh_count` hits 0 |
| Maximum constraint size | 10×10 all fresh, one corner rotten → 18 | Assuming a small answer bound; a quadratic sim that is "fast enough" only here | Each cell enqueued once; 18 rounds, 100 dequeues total |

---

# 14. Dry Run the Optimal Solution

`grid = [[2,1,1],[1,1,0],[0,1,1]]` (official example 1, answer 4). Cells written `(row, col)`.

Initialisation: the only `2` is `(0,0)`, so `queue = [(0,0)]`; the six `1` cells give
`fresh_count = 6`. Not zero, so we enter the loop.

| Round (minute) | Queue at start | Popped | Fresh neighbours rotted | `fresh_count` after | Queue for next round |
| -------------- | -------------- | ------ | ----------------------- | ------------------: | -------------------- |
| 1 | `[(0,0)]` | `(0,0)` | `(1,0)`, `(0,1)` | 4 | `[(1,0), (0,1)]` |
| 2 | `[(1,0), (0,1)]` | `(1,0)`, `(0,1)` | `(1,1)` from `(1,0)`; `(0,2)` from `(0,1)` — `(2,0)` is a `0` wall, and `(1,1)` already reads `2` when `(0,1)` looks | 2 | `[(1,1), (0,2)]` |
| 3 | `[(1,1), (0,2)]` | `(1,1)`, `(0,2)` | `(2,1)` from `(1,1)`; `(0,2)` finds nothing, `(1,2)` is a `0` | 1 | `[(2,1)]` |
| 4 | `[(2,1)]` | `(2,1)` | `(2,2)` | **0** | `[(2,2)]` |

The guard now sees `fresh_count == 0` and exits with `minutes = 4`, so we return **4**. Note
round 4 ends with a *non-empty* queue — the loop stops on the fresh count, not the queue, which
is exactly what keeps the clock from reading 5.

Contrast example 2, `[[2,1,1],[0,1,1],[1,0,1]]`: `(2,0)` is fresh and both its neighbours
`(1,0)`, `(2,1)` are `0`, so it is never enqueued; the queue drains with `fresh_count = 1` → `-1`.

---

# 15. How I Would Explain This While Coding

> "This isn't really a simulation — the minute an orange rots is just its distance to the nearest
> orange that was already rotten, four ways, zeros as walls. So: shortest path on an unweighted
> grid, which means BFS, and because several oranges can start rotten, multi-source BFS — they
> all go in the queue at distance zero before I pop anything, same as one virtual source wired
> to all of them by free edges.
>
> One sweep seeds the queue and counts the fresh oranges; if that count is already zero I return
> zero immediately, otherwise `[[0,2]]` costs me a spurious minute. Then I process the queue in
> rounds, one round per minute, taking the queue's length *before* I start popping because
> anything I push now belongs to the next minute. Each popped cell checks four neighbours; any
> in-bounds `1` gets written to `2` right there, the fresh count drops, and it goes on the queue.
> Marking at enqueue rather than dequeue is what stops two neighbours claiming the same orange
> in one round.
>
> Fresh count zero at the end means the round counter is the answer; non-zero means something was
> walled off, so `-1`. Every cell is enqueued at most once with four constant-time checks, so
> O(m·n) time and O(m·n) for the queue, no visited matrix. It does mutate the input — say the
> word and I'll use a separate distance matrix."

---

# 16. How I Should Code It in an Interview

1. Grab `rows, cols` on one line first. Every bounds check depends on them, and it stops you
   writing `len(grid)` five times.
2. **One sweep, two jobs.** Seed the queue and count the fresh oranges in the *same* nested loop.
   The `if/elif` structure makes it obvious that a cell is `2` **or** `1`, never both.
3. **Early return `0` when `fresh_count == 0`, before the loop.** Say why out loud: `[[0,2]]`.
4. `directions` as a tuple of four pairs, defined once outside the loop.
5. **Snapshot the level size before popping** — `for _ in range(len(queue))`, or
   `level_size = len(queue)` on its own line if you want it unmistakable. This single line is
   what turns "BFS" into "BFS that measures time".
6. **Increment `minutes` at the top of the round**, not the bottom, paired with the
   `fresh_count > 0` guard. Incrementing at the bottom forces you to reason about whether a
   final unproductive round counted; top-plus-guard is correct by construction.
7. **Mark rotten at enqueue time** — `grid[nr][nc] = 2` sits immediately above the `append`.
8. Decide `-1` from `fresh_count`, not from a final rescan.

Order-of-operations traps to state explicitly:

> **Snapshot the queue length before the inner loop.** A flat `while queue:` with no level
> boundary still rots every orange correctly, but you have no idea what minute anything happened,
> and a naive `minutes += 1` per pop returns the number of *oranges*, not minutes.

> **Set the cell to `2` when you push it, not when you pop it.** Consider a fresh cell with two
> rotten neighbours in the same round: mark-on-pop lets both enqueue it, so `fresh_count` is
> decremented twice and can go negative, and the queue can outgrow `mn`. That breaks both the
> `-1` test and the O(mn) bound.

> **Do not increment `minutes` for a round that rots nothing.** The `fresh_count > 0` guard is
> what prevents it; an all-rotten grid is the case that catches it.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
grid = [[2,1,1],[1,1,0],[0,1,1]]  ->  4
Happy path with a wall. Catches counting rounds instead of minutes (gives 5) and
treating 0 cells as passable (gives 3 by cutting the corner).
```

```text
grid = [[2,1,1],[0,1,1],[1,0,1]]  ->  -1
An orange fenced in by zeros. Catches returning the reachable maximum (2), and
deciding -1 from "did the queue empty" rather than "is anything still fresh".
```

```text
grid = [[0,2]]  ->  0
No fresh oranges at all. Catches the missing early return: without it the loop runs
one barren round and answers 1.
```

```text
grid = [[1,1],[1,1]]  ->  -1
No sources, so the queue is empty and the loop never runs. Catches code that returns
`minutes` unconditionally (gives 0).
```

```text
grid = [[2,1,1,1,1,1,1,1,2]]  ->  4
Two sources converging. Catches seeding BFS from only the first rotten cell found
(answers 7), and per-source logic with min/max the wrong way round.
```

```text
grid = 10x10 of all 1s with grid[0][0] = 2  ->  18
Maximum constraint size, longest path. Catches an off-by-one in the clock at scale.
```

---

# 18. Common Interview Mistakes

- **Draining the queue in one flat `while queue:` loop with no level boundary.** The oranges rot
  correctly but the minute count is meaningless. This is *the* mistake on this problem.
- **Using DFS.** DFS finds *a* path, not the shortest, so it inflates times. Concrete
  counterexample: on `[[2,1,1],[1,1,1],[1,1,1]]` the true answer is 4 (the far corner is 4 steps
  from `(0,0)`), but a DFS marking cells visited on first touch and walking right-then-down
  snakes through all 8 fresh cells in one chain and reports **8**. Fixing DFS means revisiting
  cells whenever a shorter path appears — no longer DFS, and slower.
- **Running a separate BFS from each rotten orange.** Correct but `O((mn)²)`, and it usually
  arrives with a min/max mix-up: `min` over sources per cell, `max` over cells.
- **Marking rotten on dequeue instead of enqueue**, allowing duplicate enqueues, an undershooting
  `fresh_count`, and a queue larger than `mn`.
- **Returning `-1` for a grid with no oranges whatsoever.** `[[0,0]]` is 0 minutes.
- **Returning 1 for an all-rotten grid** because the loop ran a barren round.
- **Rotting oranges in place during a single sweep** (the brute force's simultaneity bug), which
  lets a chain rot in one minute — `[[2,1,1,1,1]]` returns 1 instead of 4.
- **Including diagonal directions.** Eight directions is a different problem; `[[2,0],[0,1]]`
  would wrongly answer 1 instead of `-1`.
- **Mutating the input without mentioning it.** It is allowed and it buys the free visited
  marker, but say it out loud — some interviewers will ask you to preserve the grid.

---

# 19. Pattern Recognition

## Main Pattern

**Multi-source BFS on an implicit grid graph, with BFS level = elapsed time.**

## What clues should make me think of it?

- A process that **expands one step per time unit** from a set of starting positions — fire, rot,
  flood, infection, signal propagation.
- A **minimum time or step count** on an **unweighted** grid. Unweighted + minimum ⇒ BFS, not
  DFS, not Dijkstra.
- **More than one starting point**, each target claimed by whichever start reaches it first —
  the tell for seeding all sources instead of looping over them.
- **Blocking cells** plus an "impossible / return −1" branch, so reachability is part of the
  answer, which BFS gives you for free.

## When should I NOT use this pattern?

- **When steps have different costs.** If some cells took 3 minutes, layers stop being distance
  classes; use Dijkstra (or 0-1 BFS with a deque if the weights are only 0 and 1).
- **When you only need connectivity, not distance.** "Number of Islands" or "is X reachable from
  Y" is served equally well by DFS or union-find, and DFS is shorter to write.
- **When the state space is not the grid.** If position carries extra state (keys collected,
  wall-breaks remaining), BFS still applies but over `(cell, state)` tuples, and the grid can no
  longer serve as the visited structure.

## Related pattern

**Single-source BFS with a `dist` matrix** is the parent; this is the case where the source set
is larger than one and only the maximum distance is needed, so the matrix collapses to a
counter. The same super-source trick drives *01 Matrix* (seed all zeros), *Walls and Gates*
(seed all gates) and *Shortest Bridge* (seed one whole island). The mirror image is **BFS
topological sort** (Kahn's algorithm, problem 13 in this list) — also a queue drained in layers,
but the layers are dependency levels rather than distances.

---

# 20. Interview Follow-Ups

**"What if rot also spreads diagonally?"**
Extend `directions` to all eight offsets; nothing else changes. BFS does not care about the
degree of the graph, so it stays `O(mn)` with `8mn` neighbour checks instead of `4mn`.

**"What if different oranges take different numbers of minutes to rot?"**
BFS breaks — layers are no longer equal-distance sets. Use Dijkstra with a heap,
`O(mn log(mn))`. If the only two costs are 0 and 1, use 0-1 BFS: a `deque` where zero-cost moves
are `appendleft`ed and unit-cost moves `append`ed, keeping `O(mn)`.

**"Which orange rots last, and can you avoid mutating the input?"**
Both are the same change: keep a `dist` matrix instead of a counter, setting
`dist[nr][nc] = dist[r][c] + 1` on discovery and testing `dist[nr][nc]` for "not yet visited".
The answer is `max(dist)` over originally fresh cells and the argmax names the orange. Same
`O(mn)` time, and the grid is left untouched.

**"The grid is 10⁵ × 10⁵ but almost all cells are empty. Can you beat O(mn)?"**
Only by never materialising the grid. Store the oranges as a hash set of coordinates and run the
same multi-source BFS over that set: cost becomes `O(K)` in the number of oranges, not the area,
and the `-1` test becomes "did I visit all `K` fresh coordinates". Reading a dense `mn` grid is
already `Ω(mn)`, so the win is entirely in the sparse representation.

---

# 21. Alternative Optimal Approach

**Carry the minute inside the queue entries instead of processing in rounds.**

Push `(r, c, 0)` for every source; on discovery push `(nr, nc, t + 1)` and set
`minutes = t + 1`. The level snapshot disappears and the loop is a flat `while queue:`.

```python
        minutes = 0
        while queue:
            r, c, t = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                    grid[nr][nc] = 2
                    fresh_count -= 1
                    minutes = t + 1
                    queue.append((nr, nc, t + 1))

        return minutes if fresh_count == 0 else -1
```

- Time: **O(mn)** — identical accounting, each cell enqueued once.
- Space: **O(mn)**, slightly larger constant because each entry is a 3-tuple.

Why it is worth knowing: it removes the level-snapshot line, where most people introduce their
bug, and `minutes = t + 1` is safe as a plain assignment because BFS pops in non-decreasing `t`
order, so the last assignment is automatically the maximum. It also needs **no** early return for
the all-rotten case — the loop pops the sources, rots nothing, `minutes` stays 0. The cost is
that elapsed time becomes explicit state you must keep consistent. Prefer the round-based
version as a habit — it is what transfers to tree level-order and word-ladder problems — and
reach for this one when you also want per-cell rot times.

**What is *not* a viable alternative:** DFS in any form (wrong distances, section 18) and
Dijkstra (correct but `O(mn log(mn))` for no benefit on unit weights).

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Multi-source BFS on a grid; one BFS level = one minute
**Brute Force:** Re-scan the whole grid each minute, collect all victims, apply them together
**Brute Time:** O((mn)²) — up to `mn` minutes × `O(mn)` per sweep (still passes at m,n ≤ 10)
**Bottleneck:** Every sweep re-examines every long-dead rotten cell; only the frontier matters
**Key Insight:** The minute an orange rots = its shortest 4-directional distance to the nearest
initially-rotten orange, so seed BFS with **all** rotten cells at time 0 (virtual super-source)
and count the levels
**Optimal Algorithm:** Sweep once to queue all `2`s and count `1`s; return 0 if none fresh; then
per round snapshot `len(queue)`, pop that many, rot fresh neighbours (mark `2` on enqueue,
decrement count), `minutes += 1` per round
**Optimal Time:** O(m·n) — each cell enqueued/dequeued at most once, 4 neighbour checks each
**Optimal Space:** O(m·n) for the queue; no visited matrix (writing `2` is the mark)
**Invariant:** At the start of round `k` the queue holds exactly the cells with `rot_time = k−1`,
and every cell with `rot_time ≤ k−1` already holds `2`
**Main Edge Case:** No fresh oranges at the start (`[[0,2]]`, all-rotten grid) → 0, not 1
**Main Coding Trap:** Snapshot `len(queue)` before popping the level, and write `2` at **enqueue**
time, not dequeue time

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by problem title, LeetCode slug (`rotting-oranges`), numbered filename and
topic folder turned up nothing to audit against.

If an implementation appears later, four things decide whether it is right: (a) does it seed the
queue with **every** rotten cell before the first pop, or only the first one it finds; (b) does
it establish level boundaries — a `len(queue)` snapshot or a per-entry minute — rather than
counting pops; (c) does it mark a cell rotten at enqueue time so nothing is queued twice; and
(d) does it return `0` rather than `1` or `-1` when the grid starts with no fresh oranges. A
fifth, cheaper check: `directions` must hold exactly four offsets, not eight.
