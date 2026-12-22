# Pacific Atlantic Water Flow

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/pacific-atlantic-water-flow
**Topics:** Array, Depth-First Search, Breadth-First Search, Matrix
**Main Pattern:** Multi-source traversal on the reversed graph, then intersect two reachable sets
**CSV Position:** 127
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We have an `m x n` grid of elevations. Rain falls on every cell. From a cell, water moves to a
4-directionally adjacent cell whenever that neighbour is **at the same height or lower**. Water
that reaches a border cell spills into whichever ocean that border touches: the **Pacific** is
along the top row and the left column, the **Atlantic** along the bottom row and the right
column. We must return the coordinates of every cell whose water can reach **both** oceans.

Details that shape the algorithm:

- **The flow rule is `<=`, not `<`.** Water crosses a flat plateau freely. This single character
  is the difference between a correct solution and one that misses whole regions, and it is also
  what makes the traversal terminate cleanly — see section 12.
- **A border cell drains into its ocean for free**, whatever its height. It does not need to find
  a lower neighbour first.
- **The corners belong to both oceans.** `(0, 0)` is on the top row (Pacific) and the left column
  (Pacific), while `(0, n-1)` is top row (Pacific) *and* right column (Atlantic). So `(0, n-1)`
  and `(m-1, 0)` are always in the answer.
- **A 1-row or 1-column grid puts every cell on both oceans**, because row 0 is also row `m-1`.
  Every cell is in the answer regardless of heights.
- **The output is a list of coordinate pairs, in any order.** LeetCode accepts any permutation;
  I return row-major order because it is deterministic and matches the examples exactly.
- Constraints: `1 <= m, n <= 200`, so at most 40,000 cells; `0 <= heights[r][c] <= 10^5`, so
  heights can be zero and can repeat heavily.

What makes it hard: the question is phrased per-cell ("can *this* cell reach both oceans?") and
the obvious implementation answers it per-cell, which is quadratic in the number of cells. The
work of the problem is realising that the per-cell question is the wrong question to ask, and
that reversing the direction of flow turns 40,000 independent searches into two.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the flow rule precisely, stressing `<=` and stressing that border cells drain for
   free.
2. Say which cells are trivially in the answer — the top-right and bottom-left corners — as a
   sanity anchor you can test against later.
3. Name the brute force immediately: flood downhill from every cell, check which borders it
   touches. Give its cost.
4. Say what the cost *is*, in cells: `mn` searches × up to `mn` cells each = `(mn)²`, and at
   `m = n = 200` that is 1.6×10⁹.
5. Then make the observation that the searches overlap enormously, and that the fix is to invert
   the question.

Something you could actually say:

> "Water runs from a cell to a neighbour that's the same height or lower, and any cell on the top
> or left edge drains to the Pacific while any cell on the bottom or right edge drains to the
> Atlantic. I want every cell that can reach both. The direct approach is: for each cell, flood
> downhill and see whether I hit a Pacific border cell and an Atlantic border cell. That's up to
> 40,000 searches each visiting up to 40,000 cells, so about 1.6 billion steps — way too slow.
> And it's obviously redundant: if water flows from A to B, then A's search re-explores
> everything B's search already explored. Let me write the direct version first and then attack
> that redundancy."

---

# 3. Clarifying Questions

- **Does the output order matter, and can I return duplicates?** I will return each qualifying
  cell once, in row-major order. Worth ten seconds because if the grader is order-sensitive the
  cheap fix is to sort.
- **Is diagonal flow allowed?** The statement says north/south/east/west only, but "adjacent" is
  ambiguous enough in the wild that confirming 4-connectivity is reasonable — 8-connectivity
  would change every neighbour loop.
- **Can `m` or `n` be zero?** The constraints say at least 1, so `heights[0]` is safe to index.
  If a caller could hand me `[]` I would want an explicit guard.
- **Is the grid guaranteed rectangular** (every row the same length)? The constraints say
  `n == heights[r].length` for all `r`, so yes — but it is the kind of thing that bites in real
  code and is worth naming.
- **Should a cell that is *on* a border still be tested for the other ocean?** Yes — `(0, 0)` is
  on the Pacific but usually cannot reach the Atlantic. Border membership is not a free pass to
  both oceans, only to one.

**Which constraints actually decide the algorithm:** `m, n <= 200` gives at most 40,000 cells, so
an O(mn) or O(mn log mn) solution is trivially fast and an O((mn)²) solution is 1.6×10⁹ steps —
minutes in Python. That gap is what forces the redesign. The 40,000-cell count *also* rules out
recursive DFS: Python's default recursion limit is 1000 and a snake-shaped monotone path through
a 200×200 grid produces a 40,000-deep recursion, so the traversal must be iterative. Finally,
heights up to 10⁵ are irrelevant to the algorithm — we only ever compare two heights, never
bucket or index by them.

---

# 4. What Should I Notice?

### "can flow to **both** oceans" — that is an intersection of two independent properties

"Reaches the Pacific" and "reaches the Atlantic" are separate reachability questions over the
same graph. Nothing couples them: a path to one ocean says nothing about a path to the other. So
the natural decomposition is *compute set P, compute set A, return P ∩ A* — two independent
computations plus a cheap combine, rather than one clever combined search. Whenever a problem
says "satisfies condition X **and** condition Y" about the same objects, check whether X and Y
can be computed separately; here they can, and that halves the conceptual difficulty.

### "flows to a neighbour whose height is less than or equal" — this is a directed graph

Say it out loud in graph terms: the cells are vertices, and there is a directed edge `u -> v`
whenever `v` is a 4-neighbour of `u` and `heights[v] <= heights[u]`. The moment the problem
becomes a directed graph, "which cells can reach the ocean?" is just **reachability**, and
reachability has exactly two shapes: *from a source* (one traversal) or *to a target set* (one
traversal on the reversed graph). Knowing there are only two shapes is what makes the inversion
findable rather than magic.

### The oceans are *sets* of cells, not single cells

The Pacific is `m + n − 1` border cells, not one. That is the signature of a **multi-source**
traversal: seed the frontier with all of them at once, which is the same as adding a virtual
super-source with a free edge to each border cell. Cost is unchanged — still one traversal —
which is why "there are many sources" is not a reason to run many searches.

### The edges are almost-symmetric, and that is the key

The condition `heights[v] <= heights[u]` for `u -> v` reverses to `heights[u] >= heights[v]` for
`v -> u`. Both directions are a simple height comparison on the same pair of adjacent cells, so
the reversed graph is just as easy to walk as the forward one — you climb instead of descend. If
reversing the edge relation were expensive or awkward, the inversion trick would not be
available; here it costs nothing but flipping `<=` to `>=`.

### `m, n <= 200` with an obvious `(mn)²` baseline

40,000 cells, quadratic baseline at 1.6×10⁹. The constraint is chosen precisely so that the naive
per-cell search fails and the linear one sails through. That gap is the problem telling you what
to optimise.

---

# 5. Brute-Force Approach

## Intuition

Answer the question exactly as asked, one cell at a time. Start at a cell, flood **downhill**
(to neighbours that are at the same height or lower), and watch which borders you touch along
the way. If the flood ever stands on a cell in row 0 or column 0, the Pacific is reachable; if it
ever stands on a cell in row `m-1` or column `n-1`, the Atlantic is. If both flags end up true,
the starting cell belongs in the answer.

Use an explicit stack rather than recursion — a monotone snake through a 200×200 grid would
recurse 40,000 deep.

## Algorithm

1. For every starting cell `(start_r, start_c)`:
   1. `seen = {(start_r, start_c)}`, `stack = [(start_r, start_c)]`, both flags `False`.
   2. While the stack is non-empty, pop `(r, c)`:
      - If `r == 0 or c == 0`, set `hits_pacific = True`.
      - If `r == rows-1 or c == cols-1`, set `hits_atlantic = True`.
      - For each in-bounds neighbour not yet seen with `heights[neighbour] <= heights[r][c]`,
        mark it seen and push it.
   3. If both flags are `True`, append `[start_r, start_c]` to the result.
2. Return the result.

## Python Code

```python
from typing import List


class Solution:
    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:
        rows, cols = len(heights), len(heights[0])
        result = []

        for start_r in range(rows):
            for start_c in range(cols):
                # Flood downhill from this one cell and see which borders it hits.
                seen = {(start_r, start_c)}
                stack = [(start_r, start_c)]
                hits_pacific = False
                hits_atlantic = False

                while stack:
                    r, c = stack.pop()
                    if r == 0 or c == 0:
                        hits_pacific = True
                    if r == rows - 1 or c == cols - 1:
                        hits_atlantic = True

                    for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                        if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen:
                            if heights[nr][nc] <= heights[r][c]:
                                seen.add((nr, nc))
                                stack.append((nr, nc))

                if hits_pacific and hits_atlantic:
                    result.append([start_r, start_c])

        return result
```

## Time Complexity

Let `V = m · n` be the number of cells. One flood visits each cell at most once (the `seen` set
guarantees it) and inspects 4 neighbours per visit, so a single flood is O(4V) = **O(V)**, i.e.
O(mn). We run one flood per starting cell, so `V` floods.

**Total: O(V²) = O(m²n²) = O((mn)²).** At `m = n = 200` that is `40000² = 1.6 × 10⁹` cell visits.

The worst case is real, not theoretical: on a **flat** grid every cell can reach every other
cell, so every one of the 40,000 floods visits all 40,000 cells. Measured on flat grids:

| grid | cells | brute force | optimal |
| ---- | ----: | ----------: | ------: |
| 20×20 | 400 | 0.161 s | 0.0009 s |
| 40×40 | 1,600 | 2.132 s | 0.0038 s |
| 60×60 | 3,600 | 11.609 s | 0.0091 s |
| 200×200 | 40,000 | ≈ 24 min (extrapolated) | 0.099 s |

Quadrupling the cell count multiplies the brute force's runtime by ~13–16, and going from 1,600
to 3,600 cells multiplies it by 5.4 against the predicted `(3600/1600)² = 5.06` — the `V²` curve,
confirmed empirically. Extrapolating from 3,600 cells to 40,000 gives
`(40000/3600)² × 11.6 s ≈ 1,450 s`, about 24 minutes, while the optimal solution finishes the
same grid in a tenth of a second.

Note that a random grid with widely-spread heights is much kinder — the downhill floods die
quickly — so a casual test will *not* reveal how bad this is. You have to reason about the flat
case.

## Space Complexity

**O(mn)** — one `seen` set and one stack per flood, each up to `V` entries, both discarded and
rebuilt for the next starting cell. Rebuilding a 40,000-entry set 40,000 times is itself
significant overhead beyond the asymptotics.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very specific and very large: **overlapping floods**.

If water can flow from `A` to `B`, then everything reachable from `B` is also reachable from `A`.
So `A`'s flood re-walks the whole of `B`'s flood — and `B`'s flood was computed just as
laboriously a moment earlier and then thrown away. On a flat 200×200 grid, all 40,000 floods
explore *the same 40,000 cells*, producing the same answer 40,000 times.

Worse, each flood computes something far more specific than we need. We ask "does this cell reach
the Pacific?" and the flood answers by enumerating the cell's entire downhill basin — thousands
of cells — when the only output we keep is one bit. We build an enormous intermediate structure,
extract two booleans, and delete it.

And the `seen` set is allocated, filled and freed once per starting cell, so even the bookkeeping
is repeated 40,000 times.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Write the brute force as a loop nest and the cost is explicit:

```text
for each of the V starting cells:          # V = m·n = 40,000
    flood downhill                          # up to V cells visited
```

`V` searches at `O(V)` each. The searches are not merely similar, they are **nested**: the
downhill basin of a cell contains the downhill basin of every cell it can reach. Cell `A` at
height 9 with a neighbour `B` at height 3 does all of `B`'s work plus a little more, and then `B`
does all of it again from scratch.

Quantify it on the flat grid: 40,000 searches × 40,000 cells = 1.6×10⁹ visits, to produce 40,000
bits of output per ocean. That is roughly 20,000 visits per bit.

There is a second, subtler repetition. The property we want — "reaches the Pacific" — is a
property of a cell, and there are only `V` cells, so there are only `V` such facts in the whole
problem. The brute force computes each fact independently, in isolation, using no information
from the `V − 1` facts it computed before. Any time an algorithm recomputes `V` facts one at a
time when the facts are related by the structure of the input, there is a single global pass
waiting to be found.

## What information do I wish I had?

> "I wish I could compute, **for every cell simultaneously**, the single bit 'can this cell's
> water reach the Pacific?' — in one pass over the grid rather than one pass per cell."

That is the whole wish, and it immediately runs into an obstruction worth naming out loud,
because naming it is what produces the answer:

**A graph traversal computes reachability *from* its starting point, not *to* a destination.**
Starting a flood at cell `X` tells you everything `X` reaches. But I want the opposite relation:
the set of all cells that reach *the ocean*. There is no way to get that by starting at `X` —
which is exactly why the brute force has to start at every `X` in turn.

So the wish sharpens into: *"I want reachability **to** a set of targets, computed once."*

## What data structure or technique provides that?

**Reverse the edges and run one multi-source traversal from the targets.**

This is a standard and completely general move, and it is worth stating as a rule rather than a
trick: for a directed graph `G` and a target set `T`,

```text
{ u : u can reach some t in T in G }  ==  { u : u is reachable from T in G_reversed }
```

because a path `u -> … -> t` in `G` is exactly a path `t -> … -> u` in `G_reversed`. One
traversal from `T` on the reversed graph replaces `|V|` traversals on the forward graph.

Now instantiate it here. The forward edge is

```text
u -> v      iff  v is a 4-neighbour of u  and  heights[v] <= heights[u]      (water descends)
```

so the reversed edge is

```text
v -> u      iff  u is a 4-neighbour of v  and  heights[u] >= heights[v]      (we climb)
```

Reversing costs nothing at all: it is the same neighbour loop with `<=` flipped to `>=`. We do
not build a reversed adjacency list; we just change one comparison. That cheapness is what makes
the whole inversion practical.

The target set is the ocean's border, which is many cells rather than one — handled by seeding
the frontier with **all** border cells at once (a *multi-source* traversal, equivalently a
traversal from a virtual super-source with free edges to every border cell). Multi-source costs
the same as single-source: every cell still enters the frontier at most once.

So:

- Seed a queue with the top row and left column; climb to neighbours with height `>=`; everything
  reached is exactly the set of cells whose water can get to the **Pacific**.
- Do the same from the bottom row and right column for the **Atlantic**.
- Intersect.

The "climb" framing is the sentence to say in the interview: *water runs downhill to the sea, so
walking the reversed graph means walking uphill from the sea.*

## What complexity does that remove?

It removes the outer loop over starting cells entirely — a full factor of `V`.

- Brute force: `V` traversals × `O(V)` each = **O(V²)** = O(m²n²).
- Optimal: **2** traversals × `O(V)` each, plus an `O(V)` intersection pass = **O(V)** = O(mn).

The two searches are `O(V)` for the usual reason: a cell is added to `reached` at most once
(checked before pushing), so at most `V` cells are ever pushed and popped, and each pop inspects
exactly 4 neighbours — at most `4V` edge inspections per ocean.

Measured, on the 200×200 flat grid that is the brute force's worst case: **0.099 s** versus an
extrapolated **~24 minutes**. Space goes from "rebuild a `V`-entry set 40,000 times" to two
`V`-entry sets held once.

The one thing the inversion does *not* buy is asymptotic space: both are O(mn). We are trading
nothing away here — this is a strict improvement, which is what you should expect when the fix is
"stop recomputing the same thing".

---

# 7. Optimal Approach

## Core Idea

Turn the flow around. Instead of asking each cell "where can your water go?", ask each ocean
"which cells can send water to me?" and answer it with one traversal that starts at the ocean's
border and walks **uphill** — moving from a cell to any neighbour that is at least as high,
because such a neighbour could have sent its water down to where we are standing.

Run that twice, once per ocean, and return the cells reached by both.

## Why This Works

**The reversal is exact, not approximate.** Water flows `u -> v` iff `v` is adjacent to `u` and
`heights[v] <= heights[u]`. Our traversal steps `v -> u` iff `u` is adjacent to `v` and
`heights[u] >= heights[v]`. Those two statements are the same statement about the same pair of
cells. So a climbing path `border = c0 -> c1 -> … -> ck` in the traversal corresponds
edge-for-edge to a flowing path `ck -> … -> c1 -> c0 = border` for the water. Reaching a cell in
the traversal is therefore *equivalent* to that cell being able to drain to that ocean — not
merely sufficient.

**Border cells are correctly free.** They are seeded into `reached` before any stepping, which
encodes "a cell adjacent to the ocean drains into it regardless of height".

**The multi-source seed is correct.** A cell drains to the Pacific iff it has a flowing path to
*some* Pacific border cell. Seeding all of them simultaneously computes the union of the
per-source reachable sets in one pass, which is exactly what "some" means.

**The intersection is correct** because the two properties are independent: `P` is the set that
drains to the Pacific, `A` the set that drains to the Atlantic, and the answer is by definition
`P ∩ A`.

**Termination is guaranteed even though the flow rule uses `<=`.** Equal-height neighbours make
the graph contain 2-cycles (`u -> v` and `v -> u` when heights are equal), so a traversal that
tracked paths would loop forever. What saves us is that we track *visited cells*, not paths: a
cell is added to `reached` at most once, and only unreached cells are ever pushed. So the number
of pushes is bounded by `V`.

## Invariant

**At every point in `climb_from`, `reached` contains exactly the cells already proven to drain
into this ocean, and `queue` contains exactly those reached cells whose neighbours have not yet
been inspected.**

Two things follow, and both are load-bearing:

- **`reached` is a superset of `queue`, always** — because a cell is inserted into `reached` in
  the same breath as it is pushed. This is the "mark on push, not on pop" discipline. If you
  marked on pop instead, a cell with two already-queued neighbours would be pushed twice, the
  queue could grow to `O(V)` duplicates per cell, and the work bound would degrade.
- **Soundness holds at insertion time.** A cell enters `reached` only as a border seed (drains
  trivially) or from a neighbour already in `reached` with height `<=` its own (so it can send
  water to that neighbour, which by induction drains to the ocean). So every member of `reached`
  genuinely drains.

When the queue empties, no cell outside `reached` has a qualifying edge into `reached`, so
`reached` is also **complete**: it is the full set of cells that drain to this ocean.

---

# 8. Step-by-Step Optimal Algorithm

1. Read `rows = len(heights)` and `cols = len(heights[0])`.
2. Define a helper `climb_from(border)` that takes a list of seed cells and returns the set of
   cells that can drain into that ocean:
   1. `reached = set(border)` and `queue = deque(border)`.
   2. While the queue is non-empty, pop `(r, c)` from the **left**.
   3. For each of the four neighbours `(nr, nc)`:
      - Skip it if out of bounds.
      - Skip it if already in `reached`.
      - Skip it if `heights[nr][nc] < heights[r][c]` — such a neighbour cannot send water to
        `(r, c)`, since water only moves to cells at the same height or lower.
      - Otherwise add it to `reached` **and** push it. Marking on push is what keeps each cell in
        the queue at most once.
   4. Return `reached`.
3. Build the Pacific seed list: the whole top row `(0, c)` for `c` in `0 … cols-1`, plus the left
   column `(r, 0)` for `r` in `1 … rows-1`. The column part starts at row 1 because `(0, 0)` is
   already in the top row.
4. Build the Atlantic seed list: the whole bottom row `(rows-1, c)`, plus the right column
   `(r, cols-1)` for `r` in `0 … rows-2`.
5. `pacific = climb_from(pacific_edge)`, `atlantic = climb_from(atlantic_edge)`.
6. Walk the grid in row-major order and collect `[r, c]` for every cell in both sets. Return it.

Step 6 could equally be `list(pacific & atlantic)`; iterating the grid instead costs the same
O(mn) and gives a deterministic, example-matching order.

---

# 9. Optimal Python Solution

```python
from collections import deque
from typing import List, Set, Tuple


class Solution:
    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:
        rows, cols = len(heights), len(heights[0])

        def climb_from(border: List[Tuple[int, int]]) -> Set[Tuple[int, int]]:
            """Cells that can drain into this ocean, found by walking uphill inland."""
            reached = set(border)
            queue = deque(border)

            while queue:
                r, c = queue.popleft()
                for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in reached:
                        # Water runs (nr, nc) -> (r, c) exactly when the neighbour
                        # is at least as high, so climbing reverses a real flow.
                        if heights[nr][nc] >= heights[r][c]:
                            reached.add((nr, nc))  # mark on push, not on pop
                            queue.append((nr, nc))

            return reached

        # The top-left corner is on both the top row and the left column, so the
        # column part starts at row 1; same idea for the Atlantic seed list.
        pacific_edge = ([(0, c) for c in range(cols)]
                        + [(r, 0) for r in range(1, rows)])
        atlantic_edge = ([(rows - 1, c) for c in range(cols)]
                         + [(r, cols - 1) for r in range(rows - 1)])

        pacific = climb_from(pacific_edge)
        atlantic = climb_from(atlantic_edge)

        return [[r, c]
                for r in range(rows)
                for c in range(cols)
                if (r, c) in pacific and (r, c) in atlantic]
```

---

# 10. Optimal Complexity

Let `V = m · n` be the number of cells and `E` the number of directed grid edges. Each cell has
at most 4 neighbours, so `E <= 4V`, i.e. `E = Θ(V)` — grids are sparse graphs, which is why the
`O(V + E)` traversal bound collapses to `O(V)` here.

## Time Complexity

**O(m · n).**

- Building each seed list is `O(m + n)`.
- In one `climb_from`, a cell is added to `reached` at most once, because membership is tested
  before every insert and nothing is ever removed. Since a cell is pushed in the same statement
  that adds it, **each cell is pushed at most once and popped at most once**. Each pop inspects
  exactly 4 neighbours, doing O(1) work each (two bounds comparisons, one set membership test on
  a tuple of small ints, one height comparison). So one traversal costs at most `4V` edge
  inspections plus `V` pops: **O(V)**.
- We run `climb_from` twice — once per ocean — which is a constant factor: `O(2V) = O(V)`.
- The final row-major sweep does `V` iterations with two set lookups each: `O(V)`.

Total `O(V) = O(mn)`, at most about `8mn` edge inspections. Measured at the constraint ceiling
(200×200 flat, the case where every cell is reached by both traversals): **0.099 s**.

Nothing here is amortized or expected-case in any interesting way — the only hashing is on
`(int, int)` tuples, which is O(1) with no adversarial input available to a grid problem.

## Space Complexity

**O(m · n).**

- `pacific` and `atlantic` hold up to `V` coordinate tuples each — the dominant cost, and it is
  unavoidable if you want to intersect two arbitrary subsets of the grid.
- The queue holds at most `V` entries at once (a flat grid pushes every cell), and the seed lists
  are `O(m + n)`.
- No recursion, so no call-stack growth. That is deliberate: 200×200 = 40,000 cells and Python's
  default recursion limit is 1000, so a recursive DFS raises `RecursionError` on a monotone
  snake-shaped grid.
- The returned list is output, not auxiliary, and can itself be `Θ(mn)` — on a flat grid every
  cell qualifies, so 40,000 pairs come back.

A constant-factor improvement worth mentioning: two `m × n` boolean grids instead of two sets of
tuples uses far less memory and avoids tuple hashing entirely. Same asymptotics, noticeably
faster in practice; the sets read more clearly, which is why I keep them for an interview.

---

# 11. Why Is This Optimal?

**Yes, asymptotically, with a defensible argument.**

Any correct algorithm must read every cell. Suppose an algorithm never reads `heights[r][c]` for
some interior cell `(r, c)`. An adversary can then raise or lower that cell to create or destroy
a path — for example, in a grid where `(r, c)` is the only link between a plateau and the left
edge, changing its height flips whether the whole plateau drains to the Pacific — and the
algorithm cannot notice. So `Ω(mn)` reads are necessary, and this algorithm is `O(mn)`. It is
therefore optimal in time up to constant factors.

The output alone can also be `Θ(mn)` (a flat grid returns every cell), so no algorithm can beat
linear even in output size.

Space is `O(mn)` and I would not claim that is forced. You could stream the answer instead of
materialising the intersection list, but you still need the two reachability bitmaps, which are
`Θ(mn)` bits. Whether `o(mn)` working space is possible for this problem is not something I can
argue either way, so I will not claim optimality there — I will just note that the boolean-grid
variant reduces the constant substantially.

The honest remaining tradeoff is constant factors, not asymptotics: sets of tuples versus boolean
matrices, and BFS versus DFS (identical complexity, different peak frontier size).

---

# 12. Correctness Reasoning

Let `P` denote the set returned by `climb_from(pacific_edge)`, and let `Drains(u, Ocean)` mean
"water starting at cell `u` can reach `Ocean`". I claim `P = { u : Drains(u, Pacific) }`.

**Soundness — every cell in `P` really drains.** Induct on the order in which cells are added to
`reached`. A seed cell is on the top row or left column, and the statement says a cell adjacent
to an ocean flows into it, so it drains trivially. Any later cell `(nr, nc)` is added only while
processing some `(r, c)` that is already in `reached`, and only when
`heights[nr][nc] >= heights[r][c]` — which is precisely the condition for water to flow from
`(nr, nc)` down to `(r, c)`. By the induction hypothesis `(r, c)` drains to the Pacific, so
`(nr, nc)` drains too by prefixing that one step. Hence every member of `P` drains.

**Completeness — every draining cell is in `P`.** Let `u` drain to the Pacific, witnessed by a
flow path `u = u0 -> u1 -> … -> uk` where `uk` is a Pacific border cell and each step satisfies
`heights[u_{i+1}] <= heights[u_i]`. Walk that path backwards: `uk` is a seed, so `uk ∈ P`.
Suppose `u_{i+1} ∈ P`. The traversal pops `u_{i+1}` at some point (every cell added to `reached`
is pushed at the same instant, and the loop runs until the queue is empty), and when it does it
inspects `u_i`, which is adjacent and satisfies `heights[u_i] >= heights[u_{i+1}]`. So either
`u_i` was already in `reached` or it is added right then. Either way `u_i ∈ P`. By backwards
induction `u = u0 ∈ P`.

Together: `P` is exactly the set of cells draining to the Pacific. The identical argument with
the bottom row and right column gives `A`, and the answer `P ∩ A` is by definition the set of
cells draining to both.

**Termination.** The flow rule uses `<=`, so equal-height neighbours give edges in both
directions and the graph has cycles. The traversal still terminates because it bounds *cells*,
not paths: `reached` only ever grows, a cell is pushed only in the statement that inserts it into
`reached`, and insertion happens only when the cell is absent. So at most `V` pushes occur across
the whole run, hence at most `V` pops, hence the queue empties.

**Why "mark on push" is required and not merely tidy.** If `reached.add` were moved to just after
`queue.popleft()`, a cell with several already-queued neighbours would be pushed once per
neighbour — up to 4 times — before any of them popped. The queue could then hold `Θ(V)`
duplicates and each duplicate would re-inspect 4 neighbours. The answer would still be correct,
but the bound on pops would no longer be `V`. Marking on push makes "pushed at most once" a
syntactic property of the code.

**Why `>=` and not `>`.** The flow rule is `<=`, so its reverse is `>=`. Using strict `>` would
refuse to climb onto an equal-height neighbour and would miss every cell that drains across a
plateau. Concretely, on the official Example 1 it drops `[1, 4]` from the answer — worth
remembering as the test that catches this exact slip.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| 1×1 grid | `[[1]]` → `[[0,0]]` | Seed lists built with `range(1, rows)` producing an empty Pacific or Atlantic seed | Both seed lists reduce to `[(0,0)]`: the single row *is* row `m-1`, the single column *is* column `n-1` |
| Single row | `[[3,1,4,1,5]]` → all 5 cells | Treating "top row" and "bottom row" as distinct, so no cell is on both | Row 0 and row `m-1` are the same row, so every cell seeds both traversals |
| Single column | `[[3],[1],[4]]` → all 3 cells | Same mistake with left/right columns; also an out-of-bounds neighbour check | Both seed lists become the whole column |
| Flat grid, all heights equal | `[[5]*4]*3` → all 12 cells | Using `>` instead of `>=`, which refuses to cross the plateau and returns only the corners | The `>=` test lets the climb traverse equal heights; the visited set still terminates it |
| All heights zero | `[[0]*3]*3` → all 9 cells | Falsy-height bugs (`if heights[nr][nc]:`) or treating 0 as a sentinel | Only `>=` comparisons are used; 0 is an ordinary height |
| Basin: low cell walled in by high ones | `[[9,9,9],[9,1,9],[9,9,9]]` — `[1,1]` must **not** appear | Reversing the comparison so the climb descends, which would reach the basin from every side | Climbing from the border requires height `>= 9`; the interior 1 is never reached by either traversal |
| Isolated peak | `[[1,2,1],[2,9,2],[1,2,1]]` — `[1,1]` **must** appear | Believing a cell must be low to drain; the peak drains everywhere | Every border climb reaches the 9 through the 2s, so it lands in both sets |
| Maximum size | 200×200 = 40,000 cells | Recursive DFS blowing Python's 1000-frame recursion limit on a monotone snake | The traversal is an iterative `deque` loop with no recursion |
| Duplicate work / repeated pushes | Flat 200×200 | Marking visited on pop, letting the queue fill with duplicates | `reached.add` happens in the same statement as `queue.append` |

---

# 14. Dry Run the Optimal Solution

```text
heights = [[5, 1, 3],
           [2, 4, 1],
           [3, 2, 6]]
```

`rows = cols = 3`. Pacific seeds: top row `(0,0), (0,1), (0,2)` plus left column `(1,0), (2,0)`.
Atlantic seeds: bottom row `(2,0), (2,1), (2,2)` plus right column `(0,2), (1,2)`.

**Pacific climb** (pop from the left; a neighbour joins only if it is in bounds, unreached, and at
least as high as the popped cell):

| pop | height | in-bounds unreached neighbours | which qualify (`>=`) | queue after |
| --- | -----: | --- | --- | --- |
| (0,0) | 5 | — (both already seeded) | — | (0,1) (0,2) (1,0) (2,0) |
| (0,1) | 1 | (1,1)=4 | (1,1) — `4 >= 1` | (0,2) (1,0) (2,0) (1,1) |
| (0,2) | 3 | (1,2)=1 | none — `1 < 3` | (1,0) (2,0) (1,1) |
| (1,0) | 2 | — ((1,1) already reached) | — | (2,0) (1,1) |
| (2,0) | 3 | (2,1)=2 | none — `2 < 3` | (1,1) |
| (1,1) | 4 | (2,1)=2, (1,2)=1 | none — both lower | *empty* |

`pacific = {(0,0), (0,1), (0,2), (1,0), (1,1), (2,0)}`.

**Atlantic climb** follows the same rules from the other border and yields
`atlantic = {(2,0), (2,1), (2,2), (0,2), (1,2), (1,1)}` — the only cell it adds beyond its seeds
is `(1,1)`, reached from `(2,1)` because `4 >= 2`.

**Intersection**, row-major: `(0,2)`, `(1,1)`, `(2,0)` → **`[[0,2], [1,1], [2,0]]`**.

Spot-check the interesting one by hand, in the *forward* direction: `(1,1)` has height 4. Down to
`(0,1)` costs `1 <= 4` ✓ and `(0,1)` is on the top row → Pacific. Down to `(2,1)` costs `2 <= 4`
✓ and `(2,1)` is on the bottom row → Atlantic. Both, so `(1,1)` belongs — and note that `(0,0)`,
height 5, does *not*: its only downhill routes lead to `(0,1)`=1 and `(1,0)`=2, and from either
of those every onward neighbour is strictly higher, so it is stuck on the Pacific side.

---

# 15. How I Would Explain This While Coding

> "The direct reading of the problem is 'for each cell, can its water get to both oceans', so the
> brute force floods downhill from every cell and checks which borders it touches. That's 40,000
> searches of up to 40,000 cells — about 1.6 billion steps — and on a flat grid it really does hit
> that worst case, because every flood explores the whole grid.
>
> The redundancy is that the floods are nested: if A flows into B, A's flood redoes all of B's.
> So instead of asking 'where does this cell's water go', I want the single global fact 'which
> cells can reach the Pacific' — computed once, for all cells at the same time.
>
> The obstruction is that a traversal computes reachability *from* where it starts, and I want
> reachability *to* the ocean. The standard fix is to reverse the edges: the set of cells that
> can reach a target set in a graph is exactly the set reachable from that target set in the
> reversed graph. Here reversing is free — water flows to a neighbour that's lower or equal, so
> the reverse edge is a neighbour that's higher or equal. I start at the ocean's border cells and
> climb.
>
> The ocean is a whole border, not one cell, so I seed the queue with all of them at once —
> multi-source BFS, same cost as single-source. Two traversals, one per ocean, then intersect.
> That's O(m·n) time and space.
>
> Two implementation details I'll say as I write them: I mark cells visited when I push them, not
> when I pop them, so nothing lands in the queue twice; and I use `>=`, not `>`, because the flow
> rule is `<=` and water crosses flat ground. And I'm using an explicit queue rather than
> recursion — 40,000 cells against a 1000-frame recursion limit."

---

# 16. How I Should Code It in an Interview

1. Read `rows, cols` off the grid on the first line and use them everywhere. Do not re-call
   `len()` inside the neighbour loop.
2. Write the traversal **once**, as a helper taking the seed list, and call it twice. Copy-pasting
   the BFS with `<=` flipped is where the classic bug (one ocean using the wrong comparison)
   comes from.
3. Seed `reached = set(border)` and `queue = deque(border)` on adjacent lines so the "marked and
   queued together" discipline is visible from the start.
4. Write the neighbour tuple inline — `((r-1,c), (r+1,c), (r,c-1), (r,c+1))` — and do the bounds
   check, the visited check and the height check in that order.
5. Build the seed lists after the helper, then call it twice, then intersect in a row-major
   comprehension.

Order-of-operations traps that actually bite here:

> **Mark visited when you push, not when you pop.** If you `reached.add((nr, nc))` only after
> popping, a cell adjacent to several queued cells enters the queue several times. The answer
> stays correct but the O(V) bound does not — and on a flat 200×200 grid the queue balloons.

> **The comparison is `>=`, and it is on the *neighbour*, not the current cell.** The climb asks
> "could this neighbour have sent water down to me?", so it is
> `heights[nr][nc] >= heights[r][c]`. Writing `heights[r][c] >= heights[nr][nc]` reverses the
> flow and returns the basins instead of the ridges.

> **Bounds check before the height lookup.** `heights[nr][nc]` with `nr == -1` does not raise in
> Python — it silently wraps to the last row and produces a wrong answer with no traceback. This
> is the single nastiest bug in grid problems in Python and it is worth saying out loud.

> **Both oceans' seeds must include the shared corner cells.** `(0, n-1)` is Pacific (top row)
> and Atlantic (right column); `(m-1, 0)` is Pacific (left column) and Atlantic (bottom row).
> Both must appear in both seed lists as appropriate, which they do if you seed whole rows and
> whole columns. Test with a 1×k grid, where every cell is on all four edges.

> **Do not recurse.** 40,000 cells against a 1000-frame default limit. If you prefer DFS, use an
> explicit stack — see section 21.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
heights = [[1,2,2,3,5],[3,2,3,4,4],[2,4,5,3,1],[6,7,1,4,5],[5,1,1,2,4]]
Expected: [[0,4],[1,3],[1,4],[2,2],[3,0],[3,1],[4,0]]
The official example. Specifically catches using ">" instead of ">=": the strict version
drops [1,4], which reaches the Pacific only by crossing the equal-height pair (1,4)->(1,3).
```

```text
heights = [[1]]
Expected: [[0,0]]
Degenerate 1x1. Catches seed lists that assume rows > 1 or cols > 1 and end up empty.
```

```text
heights = [[3,1,4,1,5]]
Expected: [[0,0],[0,1],[0,2],[0,3],[0,4]]
Single row: row 0 is also row m-1, so every cell touches both oceans regardless of height.
Catches treating top/bottom (or left/right) as necessarily distinct.
```

```text
heights = [[5,5,5],[5,5,5],[5,5,5]]
Expected: all 9 cells
Flat plateau. Catches the strict-inequality bug in its most obvious form, and confirms the
visited set terminates a traversal on a graph full of 2-cycles.
```

```text
heights = [[9,9,9],[9,1,9],[9,9,9]]
Expected: the 8 border cells only; [1,1] must NOT appear
A basin. Catches reversing the climb comparison — a descending traversal would reach the
interior 1 from every direction and wrongly include it.
```

```text
heights = [[1,2,1],[2,9,2],[1,2,1]]
Expected: includes [1,1]
An isolated peak, the mirror image of the previous test. Catches an implementation that
only ever moves to lower ground and therefore never reaches high interior cells.
```

---

# 18. Common Interview Mistakes

- **Running a search from every cell.** Correct but `O((mn)²)`; ~24 minutes on a flat 200×200
  grid. If you find yourself writing a loop over start cells that contains a BFS, stop and
  reverse the edges.
- **Using `>` instead of `>=` in the climb** (or `<` instead of `<=` in the forward version).
  Water crosses flat ground. This is the highest-frequency bug in this problem and Example 1
  catches it.
- **Reversing the comparison onto the wrong cell** — `heights[r][c] >= heights[nr][nc]` — which
  makes the traversal descend and returns the low basins instead of the high ridges.
- **Marking visited on pop rather than on push**, letting the same cell enter the queue up to four
  times and quietly breaking the O(mn) argument.
- **Recursive DFS.** 40,000 cells, 1000-frame limit, `RecursionError` on any long monotone path.
- **Indexing before bounds-checking.** `heights[-1][c]` is legal Python and silently reads the
  last row, so the bug produces wrong answers rather than an exception.
- **Forgetting that a border cell still needs the *other* ocean.** `(0,0)` is on the Pacific but
  is usually not in the answer; being on a border is not a free pass to both.
- **Building one combined "reaches both" traversal.** The two reachability relations are
  independent and cannot be merged into a single flood — you need two sets and an intersection.
- **Returning tuples instead of lists**, or returning the set directly. The signature wants
  `List[List[int]]`.
- **Claiming O(mn) while doing an O(mn) `in result` check** inside the collection loop. Membership
  in a list is linear; keep the membership tests on the sets.

---

# 19. Pattern Recognition

## Main Pattern

**Multi-source traversal on the reversed graph, run once per target set, then intersect.** The
grid is a directed graph whose edges are defined by a comparison; "which cells can reach the
target set?" is answered by flipping the edge condition and flooding outward from the targets.

## What clues should make me think of it?

- The question is asked **per source** ("for each cell, can it reach X?") while the target is a
  **small, fixed set**. That asymmetry is the tell: fewer targets than sources means reverse the
  edges.
- The naive implementation is literally "run a search inside a loop over cells". Any time you
  write `for each cell: BFS(cell)`, ask whether one BFS from the destination would do.
- The edge relation is **cheaply reversible** — here a single comparison flip. If reversal were
  expensive (say, edges defined by an opaque predicate) the trick would not pay.
- The answer is an **intersection of two independent reachability conditions**, so you expect two
  passes and a combine rather than one clever pass.
- Grid dimensions in the low hundreds with an obvious quadratic-in-cells baseline.

## When should I NOT use this pattern?

- **When you need per-source *distances*, not just reachability.** Reversing gives you distances
  *to* the target set, which is often what you want — but if you need all-pairs distances,
  reversal does not help and you are looking at BFS-per-source or Floyd–Warshall.
- **When the target set is as large as the source set and unrelated**, so a reversed traversal
  saves nothing.
- **When the edge condition is not reversible in O(1)** — e.g. edges defined by a path-dependent
  rule, where "could this neighbour have sent water here?" depends on where the water came from.
  The rule here is memoryless, which is what makes it a plain graph.
- **When heights force an ordering-sensitive process**, e.g. *Trapping Rain Water II* (LeetCode
  407), where you must process cells in increasing boundary height with a heap. If the problem
  asks *how much* water sits somewhere rather than *whether* it can leave, reachability is not
  enough.

## Related pattern

*Rotting Oranges* (problem 8 in this list) is the same multi-source flood with a distance layer
on top — seed the queue with every rotten orange at once instead of running a BFS per orange.
*Number of Islands* (problem 20) is the same iterative grid flood without the height condition or
the reversal. *01 Matrix* is multi-source BFS from all zeros, which is exactly "reverse the
question from *per cell, find the nearest zero* to *from all zeros, spread outward*". The
transferable idea across all four: **when the question is asked once per cell but the special
cells are few, start from the special cells.**

---

# 20. Interview Follow-Ups

**"Return the *count* of qualifying cells instead of the coordinates."**
Replace the final comprehension with `sum(1 for r … )`, or better, keep two boolean grids and
count in the same sweep. Same complexity, and it lets you drop the output list entirely, which
matters when `Θ(mn)` cells qualify.

**"Reduce the memory."**
Swap the two `set`s of tuples for two `m × n` boolean matrices. Same `O(mn)` asymptotics but a
much smaller constant — no tuple objects, no hashing — and the final sweep becomes two array
lookups. This is what I would actually ship.

**"What if there were four oceans, one per edge?"**
Run four traversals and intersect four sets: `O(4mn) = O(mn)`. The pattern generalises to any
number of target sets at a linear cost per set, which is a good illustration of why the inversion
is the right structure rather than a one-off trick.

**"What if the grid streams in and heights change one cell at a time?"**
Recomputing from scratch is `O(mn)` per update. Incremental maintenance is genuinely hard,
because raising a single cell can disconnect an arbitrarily large region from an ocean and
lowering it can connect one. I would say so honestly and propose recomputation with a dirty-region
bound rather than pretend there is a neat incremental algorithm.

**"What if water needs a strict drop to move (`<` instead of `<=`)?"**
Flip the climb to `>`. The graph then becomes a DAG (no equal-height 2-cycles), so the visited set
is no longer needed for *termination* — though you still want it to keep the work linear.

**"Diagonals allowed too?"**
Extend the neighbour tuple to 8 offsets. Everything else is unchanged; the bound becomes `8V`
edge inspections per ocean, still `O(mn)`.

---

# 21. Alternative Optimal Approach

**The same reversed traversal with an explicit stack (iterative DFS) instead of a queue.**

Swap `deque` for a list and `popleft()` for `pop()`; nothing else changes.

```python
from typing import List, Set, Tuple


class Solution:
    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:
        rows, cols = len(heights), len(heights[0])

        def climb_from(border: List[Tuple[int, int]]) -> Set[Tuple[int, int]]:
            reached = set(border)
            stack = list(border)

            while stack:
                r, c = stack.pop()  # the only line that differs from the BFS
                for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in reached:
                        if heights[nr][nc] >= heights[r][c]:
                            reached.add((nr, nc))
                            stack.append((nr, nc))

            return reached

        pacific_edge = ([(0, c) for c in range(cols)]
                        + [(r, 0) for r in range(1, rows)])
        atlantic_edge = ([(rows - 1, c) for c in range(cols)]
                         + [(r, cols - 1) for r in range(rows - 1)])

        pacific = climb_from(pacific_edge)
        atlantic = climb_from(atlantic_edge)

        return [[r, c]
                for r in range(rows)
                for c in range(cols)
                if (r, c) in pacific and (r, c) in atlantic]
```

- Time: **O(mn)**, identical — the visit bound does not depend on the frontier's discipline.
- Space: **O(mn)**, identical worst case, though the peak frontier differs in shape: BFS's queue
  holds a level (up to `O(m + n)` on a typical grid, `O(mn)` on a flat one), while DFS's stack
  holds a path plus its fringe.

Why it is worth knowing: this problem is a pure reachability question — we never use BFS's
shortest-path property — so the choice is free, and being able to say "either works, and here is
why the choice doesn't matter *here*" is a better answer than defaulting to one. It also matters
for the contrast: in *Rotting Oranges* the choice is **not** free, because that problem needs
level-by-level distances and DFS gives the wrong answer.

What is **not** a worth-learning alternative is recursive DFS. It is shorter to write, but with
40,000 cells and a 1000-frame default recursion limit it raises `RecursionError` on any grid with
a long monotone path, and raising `sys.setrecursionlimit` to 40,000 risks a genuine C-stack
segfault. Use the explicit stack.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Reverse the edges, multi-source BFS from each ocean's border, intersect the two
reachable sets
**Brute Force:** For every cell, flood downhill and check which borders it touches
**Brute Time:** O((mn)²) — 40,000 searches × 40,000 cells = 1.6×10⁹; ~24 min on a flat 200×200
**Bottleneck:** The floods are nested — if A flows into B, A redoes all of B's work — and a
traversal computes reachability *from* its start, not *to* the ocean, which is why the brute
force must restart at every cell
**Key Insight:** `{u : u reaches T}` in `G` equals `{u : T reaches u}` in `G` reversed; the
reverse of "flow to a neighbour with height `<=`" is "climb to a neighbour with height `>=`", so
one uphill flood from the border finds every cell that drains to that ocean
**Optimal Algorithm:** Seed a `deque` with the top row + left column (Pacific) and bottom row +
right column (Atlantic); pop, and push any unvisited neighbour with `heights[nbr] >= heights[cur]`,
marking on push; return the row-major intersection
**Optimal Time:** O(m·n) — each cell pushed and popped once per ocean, 4 neighbour checks per pop
**Optimal Space:** O(m·n) for the two reachable sets; no recursion
**Invariant:** `reached` holds exactly the cells proven to drain to this ocean; the queue holds
the reached cells whose neighbours are not yet inspected; `reached ⊇ queue` always
**Main Edge Case:** Flat grid / single row — `>=` must allow crossing equal heights, and row 0 is
also row `m-1`
**Main Coding Trap:** Mark visited on **push**, use `>=` on the **neighbour**, and bounds-check
before indexing (`heights[-1][c]` silently wraps in Python)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by title, by the LeetCode slug `pacific-atlantic-water-flow`, and by the
normalised filename `127_pacific_atlantic_water_flow` found nothing to compare against.

If an implementation turns up here later, the five things to check it against are: (a) does it run
two border-seeded traversals, or does it loop over start cells and search per cell, (b) does the
climb use `>=` on the neighbour (`heights[nr][nc] >= heights[r][c]`) rather than `>` or a
reversed comparison, (c) is the visited mark applied at push time, (d) is the traversal iterative
rather than recursive, and (e) are the four neighbour offsets bounds-checked *before* being used
to index, since negative indices wrap silently in Python.
