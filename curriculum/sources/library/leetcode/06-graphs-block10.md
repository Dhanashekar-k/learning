# Block 10 — Exit test and cold drill · 60 min

**Graphs is not done until this passes.** Not when the notes exist, not when the blocks are read —
when this prints 3/3 and you get 4 of 5 on the drill.

---

## Part 1 — The exit test (20 min)

`python3 gexit.py`. No notes, no LeetCode tab, no autocomplete. The clock starts when you open the
file.

### Item 1 — Grid BFS, from a blank editor, under 5 minutes

Write LC 200 Number of Islands cold. Then, without looking anything up, answer:

1. **What does a missing `0 <= nr` do?** — It doesn't raise. `dr` is never below −1, so `nr` is never
   below −1, and `grid[-1]` is a legal reference to the last row. The grid becomes a torus.
   **Counterexample: `[["1","0","1"]]` → 1 island, should be 2.**
2. **Why aren't you writing recursive DFS?** — 300×300 = 90,000 cells is allowed; a full-grid DFS
   snakes to roughly that depth; the limit is 1,000, and on your Python 3.10
   `setrecursionlimit` segfaults rather than raising.
3. **What's the complexity?** — `O(m·n)`. `V = mn`, `E < 2mn` because every cell has at most four
   neighbours and each edge is shared. **Not "O(n)".**

### Item 2 — Kahn's algorithm, cold

Write LC 210 Course Schedule II. Then:

1. **Which way do the edges go?** — `prerequisites[i] = [a, b]` means take **b** before **a**, so the
   arrow is `b → a` and in-degree accumulates on `a`. Check with `n=2, [[1,0]]` → must be `[0,1]`.
2. **Why can't the length check catch a reversed graph?** — Reversing every edge preserves
   acyclicity (Stage 1A F5), so a backwards DAG is still a DAG. Measured: 0 caught out of 4,000.
   **LC 207 accepts backwards edges on every input.**
3. **Why `indeg = [0]*n` and not a defaultdict?** — A course in no pair would never become a key,
   never enter the initial queue, and the length check would fail on a valid input.

### Item 3 — The DSU class, cold

Write `find` (iterative, path halving), `union` (by rank, returning `False` on a cycle), and `count`.
Then:

1. **The α(n) sentence, honestly** — "O(α(n)) amortised, inverse Ackermann, at most 4 for any n you
   can store, so effectively constant. Not literally O(1): one `find` can be longer; the bound is
   amortised."
2. **What breaks with `p[b] = a` instead of `p[rb] = ra`?** — You re-parent a *node*, so its siblings
   stay under the old root: you merge a subtree, not a set, while `count` decrements anyway. The
   count lies and `find` disagrees. **`n=5, [(0,1),(0,2),(3,1),(2,1)]` → count 1, truth 2.**

**If an item fails, it names the block to redo:** item 1 → Block 1 · item 2 → Block 5 ·
item 3 → Block 6.

---

## Part 2 — The cold drill (40 min)

`python3 gdrill.py`. **Five unseen problems, 8 minutes each, narrated out loud as if someone is
watching you type.** All five are from your Amazon frequency list and none appears in Blocks 1–9.

**Before writing a line of any of them, say the four things out loud:**

1. The expected complexity, from the constraints.
2. The brute force, and its complexity.
3. The likely bottleneck.
4. The most dangerous edge case.

Then say the **four decisions** from Block 0 — node, edge, visited, carry — before you name a
template.

| # | LC | Problem | Freq | Tests |
|---|---|---|---|---|
| 1 | 1466 | Reorder Routes to Make All Paths Lead to City Zero | 23.6 | Block 3 |
| 2 | 1267 | Count Servers that Communicate | 21.9 | Block 1 |
| 3 | 2101 | Detonate the Maximum Bombs | 18.0 | Block 3 |
| 4 | 1765 | Map of Highest Peak | 18.0 | Block 2 |
| 5 | 1559 | Detect Cycles in a 2D Grid | 18.0 | Block 3 |

**Each one maps to exactly one block**, so a failure tells you precisely where the gap is — that's
the point of the selection.

### What each is really testing (read only after you attempt them)

**1466** — the graph is directed but you must **traverse it as undirected**, carrying a cost of 1 for
edges pointing the wrong way and 0 for the others. If you only follow the given directions you never
leave city 0's subtree.

**1267** — the trap is reaching for a traversal. Row and column *counts* answer it in two passes,
`O(mn)`, no graph at all. Same instinct as 419 Battleships in Block 1.

**2101** — the edges are **directed and derived from geometry**: bomb `i` reaches `j` if `j` is
inside `i`'s radius, which is not symmetric. Build the graph, then run a traversal **from every
node** and take the max — `O(n²)` build, `O(n·(V+E))` total, fine at `n ≤ 100`. If you assume
symmetry you get a wrong answer, not a slow one.

**1765** — multi-source BFS, seeded from every water cell. If you BFS from each land cell instead
you get `O((mn)²)`.

**1559** — undirected cycle detection on a grid, so you need the **parent argument** (here: the cell
you came from). Without it every single edge looks like a 2-cycle and you return `True` on
`[["A","B"],["B","A"]]`.

---

## The debrief — do this the same evening

For each of the five, write one line: **where would the round have been lost?** Not "I got it wrong"
— the specific moment. Some real examples of that sentence:

- *"I spent four minutes on 1267 building an adjacency list before noticing counts were enough."*
- *"On 2101 I made the edges undirected and got 5 instead of 3."*
- *"On 1559 I forgot the parent and returned True immediately."*
- *"I never said the complexity out loud on any of them."*

**That sentence is the deliverable of this block**, more than the score is.

---

## What "done" looks like

| | Target |
|---|---|
| Exit test | **3/3**, item 1 under 5 minutes |
| Drill | **4/5** with working code and clean narration |
| Narration | complexity + brute force + bottleneck + edge case, out loud, on all five |

**If the exit test fails, do not move on.** The failing item names the block; redo that block and
retest. Reading another block instead is the failure mode this whole course is built to prevent —
and your trees exit test, still sitting at 0/4, is the evidence.

---

## After you pass

Two things worth doing in the remaining time, in this order:

1. **The trees exit test** (`exit_test.py`) — it's four items and it has never been attempted.
   Trees and graphs share the 28% bucket; half of it is currently unverified.
2. **`06-graphs.md`'s recognition procedure**, read once cold. It's the decision tree that turns an
   unseen statement into a template in under a minute, and it's the thing you'll actually run in the
   room.
