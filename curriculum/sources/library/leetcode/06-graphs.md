# Graphs — PART 1: every algorithm

**28% of the frequency weighting — the biggest bucket, and your self-identified weak spot.**
**Exit test (`00-syllabus.md`, item 11):** grid BFS from a blank editor in under five minutes, no
lookups · Kahn's algorithm cold · the DSU class cold. All three, or graphs is not done.

Every code block, every counterexample and every number in this file was **executed** before it was
written down: 34/34 template assertions pass, and the failure rates below come from randomized runs
of 3,000–4,000 cases each. Where this file contradicts `00-syllabus.md` or `02-data-structures.md`
§15, **this file is the corrected version** — §4 and the trap table say exactly what changed.

**Assumed known and not repeated:** Python, complexity, `deque`/`set`/`dict` costs
(`01-python.md`, `02-data-structures.md` §A), tree BFS with `for _ in range(len(q))`, tree DFS and
the three shapes (`05-trees.md`).

---

## The one sentence

A tree DFS needs no `visited` set for exactly one reason: **child pointers go one way and there is
exactly one path to every node.** A graph is what you get when you drop that guarantee. Everything
in this file is bookkeeping to restore it — `visited` restores "each node once," and BFS's FIFO
queue restores "the first path you find is the shortest."

That's the whole topic. Trees → graphs is not a new algorithm; it is the same traversal plus a
`visited` set, plus a decision about *when* you write to it.

**You already crossed this bridge.** `05-trees.md` idiom 7 — LC 863, "all nodes distance K" — builds
a parent map and BFSes the tree. The moment you added parent pointers, the tree became a graph with
two-way edges, and the `visited` set appeared. That is the same move as every problem below.

---

# 1. The four decisions

Most graph problems are not handed to you as a graph. They're handed to you as a grid, a word list,
a set of prerequisites, or a pile of exchange rates. **Converting the word problem into a graph is
the entire difficulty**; once it's a graph, the algorithm is one of six templates in this file.

Before writing a line, answer these four out loud, in this order. This is the frame the rest of the
file hangs off.

### 1. What is a node?

The thing you can *be at*. Not "the thing the problem talks about" — the thing whose identity fully
determines what you can do next.

| Statement | Node |
|---|---|
| grid of land and water | a cell `(r, c)` |
| list of words, change one letter at a time | a **word** |
| courses and prerequisites | a course |
| accounts with shared emails | an account, or an email |
| `a/b = 2.0, b/c = 3.0` | a **variable name** |
| "you may break at most k walls" | `(r, c, walls_used)` — **not** `(r, c)` |

The last row is the one that decides hard problems. If the answer depends on how you arrived, the
arrival state is part of the node. Ask: **would I ever want to visit this cell twice, in two
different conditions?** If yes, the condition is part of the node identity, and your `visited` must
be keyed on the widened tuple. Get this wrong and `visited` prunes a path you needed.

### 2. What is an edge?

The legal move, and whether it is **directed**.

- Grid: the four (or eight) neighbours — the edges are *implied*, never materialised.
- Word ladder: differ in exactly one position — implied, and there are O(V²) of them if you build
  them naively (§7).
- Prerequisites: **directed**, and the direction is where you will get it backwards (§8).
- Islands / provinces / friend circles: **undirected**, so add both directions.

The tell for directed: the statement has an asymmetric verb. *"b before a"*, *"a depends on b"*,
*"a follows b"*. The tell for undirected: *"connected to"*, *"adjacent"*, *"friends with"*.

### 3. What does `visited` mean here?

Three different things, and mixing them up is a class of bug on its own.

| Meaning | Structure | Used by |
|---|---|---|
| "I have already **enqueued** this node" | `set` or `dist` dict | BFS — write it at push time (§4) |
| "I have already **finished** this node" | colour array | directed cycle detection (§5) |
| "this node is destroyed / consumed" | mutate the input | island sinking (§3) |

If you can't name which of the three you mean, you will write the fourth one by accident.

### 4. What do I carry along the traversal?

Just the node? The node and its distance? The node and an accumulated product? A path?

- Nothing extra → connectivity, components, "does a path exist."
- Distance → shortest path. Either a `dist` dict or a third element in the queue tuple.
- A running value → weighted DFS (LC 399 carries a product).
- The whole path → only when the problem asks you to *print* the path. It makes the space O(V·L);
  say so before you do it.

**Say all four out loud in the room before you touch the keyboard.** It takes 30 seconds, it is the
part the interviewer is actually scoring in the first five minutes, and it forces you to catch the
"the state is wider than the cell" case *before* you've written a `visited` set on the wrong key.

---

# 2. Representations

### Adjacency list — the default

```python
adj = defaultdict(list)
for u, v in edges:
    adj[u].append(v)
    adj[v].append(u)           # drop this line for a directed graph
```

Space O(V+E). Neighbours of `u` in O(deg u). Traversal **O(V+E)**. Use it unless something forces
otherwise.

### Adjacency matrix

`mat[u][v]` is 1 if the edge exists. Space **O(V²)**. Edge lookup O(1); neighbours O(V).

**You almost never choose this — the input format chooses it for you.** LC 547 Number of Provinces
hands you `isConnected` as an n×n matrix. There is no adjacency list to be had without building one,
and the traversal must scan a whole row per node, so it is **O(V²) whatever you do**. At LC 547's
`n ≤ 200` that is 40,000 matrix reads even when the graph has no edges at all — measured. Say this
out loud: *"the input is a matrix, so this is O(n²) and it's the input format, not my algorithm."*
Converting the matrix to a list first costs O(V²) anyway and buys nothing.

The general rule: matrix wins when the graph is **dense** (E ≈ V²) or you need O(1) edge existence
tests. Adjacency list wins otherwise, and "otherwise" is nearly every LeetCode graph.

### Edge list

Just `[(u, v), ...]`. Space O(E). Useless for traversal — you cannot ask "neighbours of u" without
scanning everything. **This is union-find's native format** (§9), and that's the tell: if the input
is a raw edge list and the question is about *connectivity* rather than paths, DSU consumes it
directly with no conversion step.

### Implicit graphs — the ones that actually show up

The graph is never built. Neighbours are **computed on demand** from the node itself.

| Problem | Node | Neighbour function |
|---|---|---|
| grid (200, 1091, 994, 130, 417) | `(r, c)` | `(r+dr, c+dc)` for `dr, dc in DIRS` |
| word ladder (127) | a word | swap one letter (see §7 for the fast version) |
| open the lock (752) | a 4-digit string | turn one wheel ±1 |
| snakes and ladders (909) | a square index | `+1..+6`, then follow the jump |

**The tell:** the statement describes *moves*, not edges. Nothing hands you a list of pairs.

Two consequences worth saying:

1. **V and E are not given to you.** For a grid they are `RC` and `< 2RC` (§11). For LC 752 the
   state space is 10⁴ whether or not the input mentions it. Compute them before you claim a
   complexity.
2. **The neighbour function can be expensive**, and that cost multiplies your O(V+E). Word ladder is
   the canonical case: the naive neighbour test is O(V·L) per node, which is what makes the wildcard
   bucket in §7 necessary rather than clever.

---

# 3. The grid skeleton

**Type this until it is muscle memory. It is half your exit test.**

```python
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))          # 4-directional
# D8 = tuple((a, b) for a in (-1,0,1) for b in (-1,0,1) if (a, b) != (0, 0))   # 8-directional

R, C = len(grid), len(grid[0])
seen = {(sr, sc)}
q = deque([(sr, sc, 0)])                            # (row, col, distance)
while q:
    r, c, d = q.popleft()
    for dr, dc in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] == 1 and (nr, nc) not in seen:
            seen.add((nr, nc))                      # mark HERE, at push time
            q.append((nr, nc, d + 1))
```

Four things in the guard, always in this order — **bounds, then value, then visited** — because the
value test would raise or lie if the bounds test hadn't already passed.

`R, C = len(grid), len(grid[0])` crashes on `[]`. If the constraints allow an empty grid, guard it;
LC 200, 994, 130 and 417 all guarantee `m, n ≥ 1`, so on those you may skip it and should say that
you checked.

## The Python-specific trap: `0 <= nr` is load-bearing

Write the guard as `if nr < R and nc < C` and **nothing raises.** `dr` and `dc` are in `{-1, 0, 1}`,
so `nr` is never below `-1`, and `grid[-1]` is a perfectly legal reference to the *last row*. The
lower bound is not a safety check against a crash. It is the only thing stopping row 0 from being
adjacent to row R−1 and column 0 from being adjacent to column C−1. **The grid silently becomes a
torus.**

**The minimal counterexample — a 1×3 grid:**

```
1 0 1          correct: 2 islands
               buggy:   1 island
```

From `(0, 0)`, `dc = -1` gives `nc = -1`. The guard `nc < C` is `-1 < 3` → `True`. Then
`grid[0][-1]` is `grid[0][2]`, which is `'1'`. The two separate islands are now "adjacent" and get
merged. Same thing vertically on a 3×1 column, and on any grid with land in row 0 and row R−1 of the
same column:

```
1 0 0
0 0 0          correct: 2 islands
1 0 0          buggy:   1 island
```

**Measured, 4,000 random grids up to 5×5:**

| write-up | silently wrong | crashes |
|---|---|---|
| sink-the-island (`grid[nr][nc] = '0'`, no `seen` set) | **1,272 / 4,000 (32%)** | 6 |
| `seen` set of raw `(r, c)` tuples | 10 | **2,633 / 4,000 (66%)** |

Two different failure modes from the same missing character, and which one you get depends on how
you marked visited. The sink version silently merges islands and returns a wrong count. The
`seen`-set version stores `(-1, 0)` as if it were a real cell, then expands *from* it to `(-2, 0)`,
and eventually `IndexError`s — which at least is loud.

**32% on random 5×5 grids is not a corner case.** It is a coin flip on whether your submission is
wrong, and a hand-drawn 4×4 test will usually miss it because you'll draw the land in the middle.
When you dry-run in the room, **put a 1 in row 0 and a 1 in the last row of the same column.**

## Two more grid facts you need before §11

**Recursive DFS on a grid overflows the stack at LeetCode's constraints.** Measured with the default
`sys.getrecursionlimit() == 1000`:

| all-ones grid | cells | result |
|---|---|---|
| 31×31 | 961 | ok |
| **32×32** | **1024** | **RecursionError** |
| 300×300 | 90,000 | RecursionError |

LC 200, 1091, 130 and 417 all allow **300×300 = 90,000 cells**. A full-grid recursive DFS reaches a
depth of roughly the cell count, because it snakes. So: **use BFS, or an explicit stack, on any
grid problem.** If you write recursive DFS, say out loud *"this is O(mn) depth in the worst case and
would need `setrecursionlimit`"* — and note from `05-trees.md` that `setrecursionlimit` **segfaults
on Python 3.10**, so it is not a fix you want to rely on in the room.

**BFS space on a grid is the frontier, not the grid.** Measured on an open 300×300 grid from a
corner: peak queue **300** — the frontier is an anti-diagonal, O(R+C). The `visited` set is the
O(RC) term, not the queue. (Worst case the queue *is* O(RC) — multi-source BFS starts with every
cell in it — so quote O(mn) for the bound and mention the diagonal if they push.)

---

# 4. BFS

**Invariant.** *The queue holds nodes in non-decreasing distance order, and at most two distinct
distances at any moment — so the first time a node is dequeued, its recorded distance is the
shortest one.*

Measured: over 3,000 random graphs, the maximum number of distinct distances simultaneously present
in the queue was **exactly 2**, never 3.

```python
def bfs(adj, src):
    dist = {src: 0}                    # dist doubles as `visited`
    q = deque([src])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:          # check ...
                dist[v] = dist[u] + 1  # ... write ...
                q.append(v)            # ... and push, all in one block
    return dist
```

O(V+E) time, O(V) space. `dist` being both the distance map and the visited set is not a trick —
"has a distance" and "has been reached" are the same predicate, and keeping them in one structure is
what makes it impossible for them to disagree.

## Why first-dequeue is the shortest distance

Two steps. Say both; the second is the one that shows you understand it.

**Step 1 — the queue never holds more than two levels.** Induction on the number of pops. Initially
the queue is `[src]`, one distance value. Suppose the queue reads `d, …, d, d+1, …, d+1`. We pop
from the *front*, so we pop a `d`. We push only `d+1` values, and we push to the *back*, which is
already the `d+1` region. So the queue still reads `d, …, d, d+1, …, d+1` (or collapses to all
`d+1` when the last `d` is popped). ∎

**Step 2 — therefore the recorded distance is the true distance.** By step 1, every node at true
distance `k−1` is popped before any node at true distance `k`. A node `v` at true distance `k` must
have a neighbour at true distance `k−1`; that neighbour is expanded before anything at distance `k`
is, so `v` is discovered with `dist[u] + 1 = k`. It cannot be discovered earlier: that would require
a neighbour with `dist < k−1`, which would make `v`'s true distance less than `k`. And because we
mark at push time, `dist[v]` is written **exactly once** and never degraded. ∎

**The sentence to say out loud:** *"Every edge has weight 1, so FIFO order is already distance order
— the queue is a sorted-by-distance list I get for free. That's why BFS needs no priority queue,
and it's exactly what breaks the moment edges have different weights, which is where Dijkstra
starts."* That single sentence is the whole reason §10 exists.

Verification: BFS matched a Bellman-Ford reference on **3,000 random directed and undirected
graphs, 0 mismatches.**

## Mark on enqueue vs mark on dequeue — the precise version

`00-syllabus.md` calls this "the #1 graph bug" and `02-data-structures.md` §15 says mark-on-dequeue
is "still correct, but O(V²) on dense graphs and it breaks the dist bookkeeping." **Both statements
are imprecise, and one of them is wrong. Here is what actually happens.**

There are three variants, not two:

| # | Variant | Correct? | Pushes |
|---|---|---|---|
| A | Mark on **enqueue**: check, write `dist`, push — one block | ✅ | V−1 |
| B | Mark on **dequeue**, distance carried in the queue tuple `(u, d)` | ✅ | ≤ E |
| C | Mark on **dequeue**, distance written into a shared dict **unguarded** | ❌ | ≤ E |

```python
# B — correct, just slower
seen = set(); dist = {}
q = deque([(src, 0)])
while q:
    u, d = q.popleft()
    if u in seen: continue
    seen.add(u); dist[u] = d
    for v in adj[u]:
        if v not in seen: q.append((v, d + 1))
```
```python
# C — WRONG
seen = set(); dist = {src: 0}
q = deque([src])
while q:
    u = q.popleft()
    if u in seen: continue
    seen.add(u)
    for v in adj[u]:
        dist[v] = dist[u] + 1       # overwrites a value that was already correct
        q.append(v)
```

**Measured over 3,000 random graphs, distances compared against correct BFS:**

| variant | wrong |
|---|---|
| A — mark on enqueue | **0 / 3000** |
| B — mark on dequeue, distance in the tuple | **0 / 3000** |
| C — mark on dequeue, unguarded `dist` write | **2,385 / 3000 (80%)** |

**The verdict: mark-on-dequeue is not a correctness bug. The unguarded distance write is.** They
co-occur because writing `dist[v] = dist[u] + 1` outside the `if` is the natural thing to type once
you've moved the visited check to the pop, but they are separable, and only one of them changes
answers.

### The minimal counterexample, and yes it fires on a grid

**Three cells in a row — a 1×3 open grid, source at the left.** As a graph: `0 — 1 — 2`.

| variant | result | correct |
|---|---|---|
| A, B | `{0: 0, 1: 1, 2: 2}` | ✅ |
| **C** | **`{0: 2, 1: 3, 2: 2}`** | every entry wrong, including the source's own distance |

The trace: pop 0, write `dist[1] = 1`. Pop 1, write `dist[0] = dist[1] + 1 = 2` — the source's
distance is now 2 — and `dist[2] = 2`. Pop 2, write `dist[1] = dist[2] + 1 = 3`. Nothing ever
stopped the back-edge from writing.

So the answer to *"can it fire on a grid at all"* is **yes, on a 1×3 grid** — but only variant C.
Variant B on a grid is harmless, which brings us to the cost.

### What mark-on-dequeue actually costs

The push count goes from `V−1` to `E`. So the blowup factor is **E/V — the average degree over 2.**

| graph | V | E | pushes A | pushes B | ratio | wall clock |
|---|---|---|---|---|---|---|
| 300×300 grid | 90,000 | 179,400 | 89,999 | 179,400 | **1.99×** | 0.122s → 0.127s (**1.04×**) |
| word ladder H(8,4), degree 24 | 65,536 | ~786k | 65,535 | 786,432 | **12.0×** | 0.49s → 0.81s (1.65×) |
| complete graph K₁₀₀₀ | 1,000 | 499,500 | 999 | 499,500 | **500×** | — |
| dense V=1500 | 1,500 | ~1.1M | — | — | ~750× | 0.062s → 0.441s (**7.09×**) |

**On a grid the degree is at most 4, so mark-on-dequeue costs a factor of 2 and cannot TLE anything.
It is not the #1 grid bug. It is not a grid bug at all.** It matters on dense graphs and on
high-degree implicit state spaces — and even there, at LeetCode's constraints (LC 547 caps n at 200,
LC 133 at 100), nothing dense enough to TLE exists.

### So what is the #1 graph bug?

Ranked by measured failure rate on the problems you'll actually see:

1. **Recursive DFS on a max-constraint grid** — 300×300 is allowed on four of your ten problems, and
   it is a *certain* RecursionError, not a probabilistic one.
2. **The missing `0 <=` lower bound** — silently wrong on 32% of random grids.
3. **The unguarded distance write** (variant C) — 80% wrong when it's present.
4. Mark-on-dequeue by itself — a 2× constant on a grid. Worth fixing for tidiness; never the reason
   you failed.

Keep saying "mark on enqueue" — it's the right habit and it's variant A. But if an interviewer asks
*why*, the honest answer is **"so each node is pushed once, and so the distance is written once and
can't be overwritten by a longer path"** — not "otherwise it's wrong," because on its own it isn't.

### The other seeding bug

Forgetting `dist = {src: 0}` and starting from `dist = {}`:

`0 — 1 — 2` from source 0 → `{1: 1, 0: 2, 2: 2}`. The source gets rediscovered through its own
neighbour and lands at distance 2. **Seed the source in the same statement that creates the
structure**, exactly like `seen[0] = 1` in LC 560 (`04-hashing-prefix-sums.md` pattern 4). Same
class of bug: the invariant has to hold *before* the loop starts.

---

# 5. DFS

**Invariant.** *Every node is expanded at most once, so the union of the recursion trees over all
start nodes is a spanning forest — one tree per connected component.*

DFS answers reachability, components and cycles. **It does not answer shortest path.** The first
path DFS finds to a node is whatever path it happened to take.

### Recursive

```python
def dfs(adj, u, seen):
    seen.add(u)
    for v in adj[u]:
        if v not in seen:
            dfs(adj, v, seen)
```

### Iterative

```python
def dfs_iter(adj, src):
    seen = {src}
    st = [src]
    while st:
        u = st.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                st.append(v)
    return seen
```

**This is BFS with `pop()` instead of `popleft()`.** That's the whole difference, and it's worth
saying in the room.

**But the visit order is not the same as the recursive version.** On `0→[1,2], 1→[3], 2→[3]`:

| | order |
|---|---|
| recursive | `0, 1, 3, 2` |
| iterative, mark on push | `0, 2, 3, 1` |
| iterative, push `reversed(adj[u])`, mark on **pop** | `0, 1, 3, 2` |

For connectivity and components this is irrelevant — the *set* is identical. It matters the moment
the order is the answer (postorder, path reconstruction, lexicographically smallest anything). Note
the symmetry with §4: **BFS wants mark-on-enqueue; DFS postorder requires mark-on-pop**, because
"finished" is a property you only know when you come back up.

### Connectivity and components

```python
def components(n, edges):
    adj = defaultdict(list)
    for u, v in edges:
        adj[u].append(v); adj[v].append(u)
    seen, count = set(), 0
    for s in range(n):
        if s in seen:
            continue
        count += 1                      # a new component starts here
        st = [s]; seen.add(s)
        while st:
            u = st.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v); st.append(v)
    return count
```

**The outer loop is the whole idea and it is what people forget.** One traversal reaches one
component. "Number of islands," "number of provinces," "number of connected components" are all this
loop; the `count += 1` sits in the *outer* loop, not the inner one. Isolated vertices count:
`components(3, [])` is 3.

O(V+E), and the outer loop adds nothing — it touches each node once.

### Cycle detection, undirected: the parent argument

```python
def has_cycle_undirected(n, edges):
    adj = defaultdict(list)
    for u, v in edges:
        adj[u].append(v); adj[v].append(u)
    seen = set()
    def dfs(u, parent):
        seen.add(u)
        for v in adj[u]:
            if v == parent:            # the edge we arrived on — not a cycle
                continue
            if v in seen or dfs(v, u):
                return True
        return False
    return any(s not in seen and dfs(s, -1) for s in range(n))
```

**Why the parent argument is necessary.** You stored the undirected edge `u—v` as *two* directed
entries, `v ∈ adj[u]` and `u ∈ adj[v]`. So the moment DFS steps from `u` to `v`, it immediately sees
`u` in `adj[v]`, finds it already visited, and reports a cycle. **Every single edge looks like a
2-cycle to a DFS that can't tell "I came from there" from "I've been there before."**

**The minimal counterexample: one edge, `0—1`.** Without the parent argument, `has_cycle` returns
`True`. Two nodes, one edge, no cycle. The parent version returns `False`.

Checked: on 4,000 random simple graphs the parent version was wrong **0 times**. And — contrary to
common folklore — it is also correct on **multigraphs**: 4,000 random multigraphs, 0 wrong. A double
edge `0=1` gives `adj[0] = [1, 1]`, so after the recursion returns, the *second* copy of `1` is seen
and is not the parent, and the cycle is caught. Don't volunteer a "multigraph caveat" you can't
defend.

Alternative for undirected cycles: **union-find** (§9). `union` returning `False` means the edge
closes a cycle. Often shorter and it's the right answer for LC 261 / 684 / 1101.

### Cycle detection, directed: three colours

`WHITE` = untouched. `GREY` = on the current recursion stack. `BLACK` = fully explored.

```python
WHITE, GREY, BLACK = 0, 1, 2

def has_cycle_directed(n, edges):
    adj = defaultdict(list)
    for u, v in edges:
        adj[u].append(v)
    color = [WHITE] * n
    def dfs(u):
        color[u] = GREY
        for v in adj[u]:
            if color[v] == GREY:            # back edge to the current path -> cycle
                return True
            if color[v] == WHITE and dfs(v):
                return True
        color[u] = BLACK                    # finished: safe to re-encounter
        return False
    return any(color[i] == WHITE and dfs(i) for i in range(n))
```

**Invariant.** *`GREY` is exactly the set of nodes on the current root-to-`u` path. An edge into a
`GREY` node closes a directed cycle; an edge into a `BLACK` node reaches a subgraph already proved
acyclic, and is harmless.*

**Why a plain `visited` set is not enough — the minimal counterexample is a diamond:**

```
0 → 1 → 3
0 → 2 → 3
```

Four nodes, four edges, obviously acyclic. A `seen`-only check visits `0, 1, 3`, backs up to `2`,
sees `3` already visited and reports a cycle. **False positive on a DAG.** Verified: `False` with
three colours, `True` with a plain set.

The distinction `GREY` makes and a `set` cannot: *"already visited"* is not the same as *"currently
being visited."* In an undirected graph the parent argument does the same job for the same reason;
in a directed graph you need the full stack membership, because you can re-enter a node from a
different branch without it being a cycle.

Self-loop `0 → 0`: caught, because `color[0]` is `GREY` when the loop edge is examined.

---

# 6. Multi-source BFS

**Invariant.** *Seed the queue with **every** source at distance 0 before the loop. The single-source
proof in §4 then applies verbatim to a virtual super-source joined to all of them by zero-cost edges
— so the first time a node is dequeued, its distance is the minimum over all sources.*

This is one line of difference from §4 and it converts a whole class of problems from
"run BFS from each source, O(k(V+E))" to "one BFS, O(V+E)."

```python
def orangesRotting(grid):
    R, C = len(grid), len(grid[0])
    q = deque()
    fresh = 0
    for r in range(R):                          # seed ALL sources first
        for c in range(C):
            if grid[r][c] == 2: q.append((r, c))
            elif grid[r][c] == 1: fresh += 1

    minutes = 0
    while q and fresh:                          # <-- the guard
        minutes += 1
        for _ in range(len(q)):                 # one level per minute
            r, c = q.popleft()
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] == 1:
                    grid[nr][nc] = 2
                    fresh -= 1
                    q.append((nr, nc))
    return -1 if fresh else minutes
```

## The off-by-one in the level counter, and the guard that fixes it

`while q:` alone counts **levels**, and the number of levels is `max_distance + 1` — the last pass
processes the deepest cells and produces nothing, but still increments. The answer you want is
`max_distance`.

**Measured:**

| input | correct | `while q:` |
|---|---|---|
| `[[2]]` | 0 | **1** |
| `[[0,2]]` | 0 | **1** |
| `[[2,1,1],[1,1,0],[0,1,1]]` | 4 | **5** |
| `[[1]]` | −1 | −1 |

`[[2]]` is the whole bug in one cell: one rotten orange, nothing to do, zero minutes.

**`while q and fresh:` fixes it** because it stops the moment there is nothing left to rot, so the
empty final pass never happens. `minutes - 1` does *not* fix it — it returns `−1` on `[[2]]`, which
collides with the "impossible" sentinel.

**The variant with no counter at all, which cannot have this bug:**

```python
q = deque((r, c, 0) for r in range(R) for c in range(C) if grid[r][c] == 2)
fresh = sum(row.count(1) for row in grid)
t = 0
while q:
    r, c, t = q.popleft()
    for dr, dc in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] == 1:
            grid[nr][nc] = 2
            fresh -= 1
            q.append((nr, nc, t + 1))
return -1 if fresh else t
```

Because pops are in non-decreasing distance order (§4), the last popped `t` **is** the maximum
distance. If the queue starts empty, `t` stays 0 and `fresh` decides. Both versions verified against
all five cases above plus `[[0]]`.

**Prefer this one in the room.** No counter, no guard, no off-by-one to reason about — and it
generalises to problems where you need the distance per cell rather than just the maximum.

**Recognition.** *"All the X spread simultaneously"*, *"minimum distance to the nearest X"*,
*"how long until everything is Y"*. If the word **nearest** or **simultaneously** appears and there
is more than one starting point, seed them all. Problems: 994, 542 (01 Matrix), 1162 (As Far From
Land), 286 (Walls and Gates), 934 (Shortest Bridge — a DFS to find one island, then multi-source
BFS from all of its cells).

---

# 7. Bidirectional BFS

Search forward from the start and backward from the goal, alternate, stop when the frontiers touch.

**Why it helps.** BFS to depth `d` with branching factor `b` visits `O(b^d)`. Two searches meeting
in the middle visit `2·O(b^(d/2))`. That is a **square root**, not a constant factor.

```python
def bidi(begin, end, buckets):
    front, back = {begin}, {end}
    seen = {begin, end}
    d = 1
    while front and back:
        if len(front) > len(back):
            front, back = back, front       # always expand the smaller frontier
        nxt = set()
        for w in front:
            for i in range(len(w)):
                for nb in buckets[w[:i] + '*' + w[i+1:]]:
                    if nb in back:
                        return d + 1        # frontiers met
                    if nb not in seen:
                        seen.add(nb); nxt.add(nb)
        front = nxt
        d += 1
    return 0
```

Two details that are the whole implementation: **always expand the smaller frontier** (that's the
`if len(front) > len(back): swap`, and it is what makes it robust when the graph is lopsided), and
**check `nb in back` before adding to `seen`**, or you'll miss the meeting.

**Measured on Hamming graphs** (all length-L strings over an alphabet of size A; neighbours differ
in one position), start `aaa…` to end `ddd…`:

| graph | V | plain BFS expansions | bidirectional | ratio | wall clock |
|---|---|---|---|---|---|
| H(4,4) | 256 | 231 | 17 | 13.6× | 0.001s vs 0.000s |
| H(6,4) | 4,096 | 3,984 | 182 | 21.9× | 0.016s vs 0.007s |
| H(8,4) | 65,536 | 62,875 | 2,086 | **30.1×** | 0.609s vs 0.306s |

Note the gap between the two right-hand columns: 30× fewer node expansions but only **2× wall
clock**, because building the wildcard buckets is O(V·L) and both versions pay it. The asymptotic
win is real; the measured win is much smaller than the expansion count suggests.

## When it is *not* worth it — and LC 127 is the case

LC 127's constraints: `wordList.length ≤ 5000`, word length ≤ 10. Build the wildcard buckets once —

```python
buckets = defaultdict(list)
for w in words:
    for i in range(len(w)):
        buckets[w[:i] + '*' + w[i+1:]].append(w)
```

— and **plain BFS runs in 0.046 seconds at the maximum constraints.** Measured, 5,000 random
10-letter words. There is no time pressure whatsoever. Bidirectional BFS doubles the code, adds two
failure modes (forgetting the swap, checking membership in the wrong order) and buys nothing.

**The actual optimization LC 127 wants is the wildcard bucket, not bidirectional search.** Without
it, finding neighbours means comparing against every other word: O(V²·L) = 5000² × 10 = **2.5×10⁸**
character comparisons, which is the TLE. With it, building is O(V·L²) ≈ 5×10⁵ and lookups are O(1).
That's the real bottleneck-and-fix pair, and it's the one to narrate.

**Say this in the room:** *"Bidirectional BFS would take this from b^d to 2·b^(d/2). At n ≤ 5000
plain BFS is already fast enough once I bucket the wildcards, so I'll write the simple one and
mention bidirectional as the follow-up."* Naming it and declining it scores better than writing it
and getting the frontier swap wrong.

Where it *is* worth it: an implicit state space large enough that you can't enumerate it, with a
known goal state. LC 752 Open the Lock (10⁴ states) is the usual teaching example, and even there
plain BFS passes.

---

# 8. Topological sort

**Invariant (Kahn).** *A node is emitted only when its in-degree has reached 0, i.e. every
prerequisite has already been emitted. So the output is a valid order by construction; and a node
whose in-degree never reaches 0 is on or downstream of a cycle.*

## The edge direction — this is where you will get it wrong

LC 207 / 210 give `prerequisites[i] = [aᵢ, bᵢ]`, meaning **"to take course aᵢ you must first take
bᵢ."** So `b` happens first, and:

> **The arrow points the way time flows: `b → a`. In-degree accumulates on `a`.**

```python
for a, b in prerequisites:
    adj[b].append(a)        # b before a
    indeg[a] += 1
```

If you write `adj[a].append(b)` you have built the reversed graph.

## The input where the reversed graph still passes the length check

**It is every acyclic input. The length check cannot ever catch this, by construction.**

Reversing every edge of a graph preserves cycles exactly — a cycle `x→y→z→x` in G is the cycle
`x→z→y→x` in Gᴿ. So "G is a DAG" ⟺ "Gᴿ is a DAG", and `len(order) == n` is true for the reversed
graph precisely when it's true for the correct one.

**Measured over 4,000 random prerequisite sets: the length check disagreed between the correct and
reversed graph 0 times. On 2,057 of 2,057 acyclic inputs, the reversed order was invalid for LC 210.**

The smallest instance:

```
n = 2, prerequisites = [[1, 0]]        # take 0 before 1
    correct edges : order = [0, 1]   length 2 == n  ✅  valid ✅
    reversed edges: order = [1, 0]   length 2 == n  ✅  valid ❌
```

**The consequence you need to internalize: LC 207 (Course Schedule — "can you finish?") accepts the
reversed graph on every single input.** You can write 207 with your edges backwards, get Accepted,
feel confident, carry the identical code into 210, and fail — with a test case you can't reproduce
by reasoning about cycles, because there is no cycle.

**The five-second check, and do it every time:** run `n = 2, [[1, 0]]` in your head. The answer must
be `[0, 1]` — *the course with no prerequisites comes out first*. If you get `[1, 0]`, your edges
are backwards. This is the same discipline as `04-hashing-prefix-sums.md`'s "dry-run LC 560 with
`k = 0`": pick the one input that discriminates, not a big one.

## Kahn

```python
def kahn(n, prerequisites):
    adj = defaultdict(list)
    indeg = [0] * n
    for a, b in prerequisites:          # "b before a"
        adj[b].append(a)
        indeg[a] += 1

    q = deque(i for i in range(n) if indeg[i] == 0)
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == n else []      # [] means a cycle
```

O(V+E) time, O(V+E) space. **`len(order) < n` ⟺ a cycle exists** — that's the LC 207 answer, and it
costs nothing extra.

Three things people drop:

- **`indeg` must be sized `n`, not built from the edges.** A course with no prerequisites and no
  dependents appears in no edge; a `defaultdict` would never see it and the initial queue would miss
  it. `[0] * n` plus `range(n)` covers isolated nodes for free. (This is the same disease as LC 347's
  `range(len(nums))` bucket in `04-hashing-prefix-sums.md`: sizing a structure off the wrong quantity.)
- **Decrement, then test for zero.** Testing before decrementing pushes nothing, ever.
- **`deque`, not a list.** `list.pop(0)` is O(n) — `01-python.md`.

Using a **min-heap instead of the deque** gives the lexicographically smallest valid order in
O(V + E log V). That's LC 1203 / the standard follow-up; name it if they ask for "the smallest."

## The DFS alternative: postorder, reversed

```python
def topo_dfs(n, prerequisites):
    adj = defaultdict(list)
    for a, b in prerequisites:
        adj[b].append(a)
    color = [0] * n          # 0 white, 1 grey, 2 black
    out = []
    def dfs(u):
        color[u] = 1
        for v in adj[u]:
            if color[v] == 1: return False        # grey -> cycle
            if color[v] == 0 and not dfs(v): return False
        color[u] = 2
        out.append(u)                             # append on the way UP
        return True
    for i in range(n):
        if color[i] == 0 and not dfs(i):
            return []
    return out[::-1]                              # reverse the postorder
```

**Why reversing postorder works.** A node is appended only after every node reachable from it has
been appended. So in `out`, every node appears *before* its own prerequisites-of-prerequisites…
i.e. `out` is a valid order **backwards**. Reverse it.

Verified: Kahn and DFS-postorder agreed on cyclic-vs-acyclic and produced valid orders on
**3,000/3,000** random inputs (plus 2,000/2,000 in a second run).

**Which to write.** Kahn, for three reasons: it's iterative so no recursion-depth risk, the cycle
check is the free `len(order) != n`, and the in-degree-zero queue is easy to narrate. Know the DFS
version exists because it is the same three-colour machinery as §5 and because LC 269 Alien
Dictionary is sometimes taught that way — but write Kahn.

**Recognition.** *"prerequisites," "dependencies," "build order," "must come before," "install X
before Y," "return any valid ordering."* Problems: 207, 210, 269 (Alien Dictionary), 310 (Minimum
Height Trees — the same peeling loop but on an undirected graph, peeling degree-1 leaves), 1136,
2115.

---

# 9. Union-find (DSU)

**Invariant.** *Every node points toward the representative of its set; `find` returns that
representative, and two nodes are in the same set iff their representatives are identical.*

DSU answers **connectivity only** — never distance, never paths. That's the trade: `find` and
`union` are effectively O(1), but the structure has thrown away everything except "who is with whom."

```python
class DSU:
    def __init__(self, n):
        self.p = list(range(n))         # parent; every node its own root
        self.r = [0] * n                # rank = upper bound on tree height
        self.count = n                  # number of components, maintained for free

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]      # path halving
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                        # already together -> this edge closes a CYCLE
        if self.r[ra] < self.r[rb]:
            ra, rb = rb, ra                     # attach smaller rank under larger
        self.p[rb] = ra
        if self.r[ra] == self.r[rb]:
            self.r[ra] += 1
        self.count -= 1
        return True
```

**Write it iteratively, as above.** Recursive `find` with path compression is prettier and risks
`RecursionError` on a degenerate chain — and you already know from `05-trees.md` that
`setrecursionlimit` segfaults on 3.10.

Verified against a BFS component count on **3,000 random graphs, 0 mismatches.**

## The three things it gives you for free

| | |
|---|---|
| `self.count` | the number of connected components — LC 547, 323, 200-via-DSU |
| `union(...) is False` | this edge closes a cycle — LC 684 Redundant Connection, 261 |
| `find(a) == find(b)` | are these two connected — LC 1971 |

## The bug: unioning the nodes instead of the roots

```python
self.p[b] = a          # WRONG
self.p[rb] = ra        # right
```

**Why it breaks.** `p[b] = a` re-parents the *node* `b`. Everything else that was hanging off `b`'s
old root `rb` — its siblings, its cousins — stays under `rb`, which still points to itself. So you
have merged a *subtree*, not a *set*, while `count` was decremented as though you'd merged the whole
thing. **The count lies and `find` disagrees with it.**

**Counterexample: `n = 5`, edges `[(0,1), (0,2), (3,1), (2,1)]`.**

| | components | `find` for 0..4 |
|---|---|---|
| truth | **2** | — |
| correct DSU | 2 | `[0, 0, 0, 0, 4]` |
| **buggy DSU** | **1** | `[0, 0, 0, 3, 4]` — node 3 is its own root, but `count` says it was merged |

Measured: the buggy version gave the wrong component count on **460 / 4,000** random edge sets
(11.5%). Low enough to survive your hand tests, high enough to fail the judge.

**The mnemonic:** `find` returns a *root*. The only thing you are ever allowed to write into `p[]`
is a root. If a variable in your `union` body wasn't returned by `find`, it does not belong on
either side of the assignment.

## The α(n) claim, stated honestly

Measured, n = 200,000 with 199,999 random unions, average pointer hops per `find` over all nodes:

| optimizations | hops per find | time |
|---|---|---|
| neither | **454.50** | 5.80s |
| union by rank only | 4.61 | 0.29s |
| path compression only | 1.49 | 0.24s |
| **both** | **1.28** | 0.25s |

**What to say:** *"`find` and `union` are O(α(n)) amortized — inverse Ackermann, which is at most 4
for any n you can store, so effectively constant. Not literally O(1): a single `find` can be longer,
the bound is amortized over the sequence."*

Two things the table shows that are worth knowing:

- **Either optimization alone gets you most of the way.** Path compression alone (1.49) beats rank
  alone (4.61). If you're short on time in the room, write path compression and say you'd add rank.
- **454 hops without either is not a theoretical concern** — that's a 350× slowdown, measured.

## When DSU is the right answer instead of DFS/BFS

- **Edges arrive incrementally** and you must answer connectivity *between* arrivals. DFS would
  re-traverse from scratch each time; DSU is amortized constant. LC 684, 1319, 721.
- **The input is a raw edge list** and the question is only about grouping. No adjacency list needed.
- **You need the component count and nothing else.** LC 547, 323.

**When it is the wrong answer:** anything asking for a *distance* or a *path*. DSU does not know how
far apart two nodes are — it doesn't even know they were ever adjacent. If the word "shortest" or
"steps" appears, it's BFS.

---

# 10. What's cut, and how to name it

You are not learning these. **Freezing is the failure; naming the right algorithm and saying why you
won't write it in the remaining time is a recoverable round.** One sentence each — the tell in the
statement, then the pivot line.

### Dijkstra

**Tell:** edges have **different positive weights** — a cost, a time, a price, a probability per
edge — and the question asks for the cheapest/fastest path.

> *"This is Dijkstra: BFS where the FIFO queue is replaced by a min-heap keyed on total cost, because
> once edges have unequal weights, queue order is no longer distance order. O((V+E) log V)."*

The connection to say next, and it's the one that shows you understand §4 rather than memorized it:
**BFS is exactly Dijkstra on a graph where every edge weight is 1** — the FIFO queue *is* the
priority queue, for free, because insertion order already equals key order.

Problems it hides in: 743, 787, 1631, 778.

### 0-1 BFS

**Tell:** every edge costs **0 or 1** — and the phrasing is usually "you may remove/break/flip at
most k of something," or a grid where some moves are free.

> *"Two distinct weights means 0-1 BFS: a deque, `appendleft` for the 0-cost edge, `append` for the
> 1-cost edge. It's Dijkstra with the heap replaced by a deque, so it's back to O(V+E)."*

Problems: 1368, 2290, 934-variants.

### A*

**Tell:** the state space is **too large to enumerate** and you have a cheap lower bound on the
remaining distance (Manhattan distance on a grid, misplaced tiles on a puzzle).

> *"This is A*: Dijkstra with priority `g + h`, where `h` is an admissible heuristic — it never
> overestimates the remaining cost, which is what keeps the answer optimal."*

Problems: 773 Sliding Puzzle, 1091's follow-up.

### The other four, in one line each

| Algorithm | Tell |
|---|---|
| **Bellman-Ford** | **negative** edge weights, or "at most k stops" (LC 787) |
| **Floyd-Warshall** | **all-pairs** distances and V is small (≤ ~400) — three nested loops, O(V³) |
| **MST (Kruskal / Prim)** | "minimum cost to **connect all** points/nodes" (LC 1584, 1135). **Kruskal is sort + your DSU** — you can genuinely write this one |
| **Tarjan / bridges** | "critical connection," "removing this edge disconnects the graph" (LC 1192) |

**Kruskal is the exception worth an extra minute:** sort the edges by weight, `union` each one, keep
it if `union` returns `True`, stop after V−1 edges. That is §9 plus `sorted()`. If an MST problem
appears, you can actually solve it.

---

# 11. Complexity — and what V and E are for a grid

**BFS and DFS over an adjacency list are O(V + E) time and O(V) space.** Not O(V·E), not O(V²): each
node is expanded once, and each edge is examined once from each endpoint, so the two terms add.

**Stop saying O(n) for a grid.** On an m×n grid `n` is ambiguous — a side length? the cell count? —
and the interviewer cannot tell whether you know. Say the two quantities.

### The numbers, computed exactly

For an R×C grid:

| | V | E |
|---|---|---|
| 4-directional | `R·C` | `2RC − R − C` |
| 8-directional | `R·C` | `4RC − 3R − 3C + 2` |

Verified against a brute-force edge count:

| grid | V | E (4-dir) | E (8-dir) |
|---|---|---|---|
| 3×4 | 12 | 17 | 29 |
| 10×10 | 100 | 180 | 342 |
| 300×300 | 90,000 | 179,400 | 358,202 |

**So E < 2V for a 4-directional grid and E < 4V for an 8-directional one — E is Θ(V) either way,
and O(V+E) collapses to O(V) = O(m·n).**

### The sentence to say

> *"V is m·n, one node per cell. E is under 2mn, because every cell has at most four neighbours and
> each edge is shared by two cells. So BFS is O(V+E) = O(m·n), and the space is O(m·n) for the
> visited set."*

That's it. It is one sentence, it is exactly right, and it takes the ambiguity out.

### Space, precisely

- `visited` / `dist`: **Θ(mn)** — this is the dominant term, always.
- The queue: **O(mn)** worst case. On an open grid BFS'd from a corner the frontier is an
  anti-diagonal — measured peak **300** on a 300×300 grid — but multi-source BFS starts with every
  cell in the queue, so quote O(mn) and mention the diagonal only if pushed.
- Recursive DFS: O(mn) **stack** depth, which as §3 measured is a RecursionError past 1,024 cells.

### The two cases where it isn't O(V+E)

1. **Adjacency matrix input** — LC 547. Finding neighbours costs O(V) per node, so traversal is
   **O(V²)**, forced by the input format. Say "the input is a matrix" when you say the complexity.
2. **An expensive neighbour function** — word ladder. The graph traversal is O(V+E), but generating
   neighbours multiplies in. Naive: O(V²·L). Wildcard buckets: O(V·L²) to build, O(1) per lookup.
   **Quote the total, not just the traversal.**

---

# Traps, each with the counterexample that kills it

| # | Bug | Counterexample | Result |
|---|---|---|---|
| 1 | grid guard missing `0 <= nr` / `0 <= nc` | `[['1','0','1']]` (1×3) | 1 island, should be 2 — **no exception** |
| 2 | same, with a `seen` set of raw tuples | random 5×5 grids | `IndexError` on 66% of them |
| 3 | recursive DFS on a max-constraint grid | all-ones 32×32 (1,024 cells) | `RecursionError`; LC allows 300×300 |
| 4 | BFS distance written unguarded on dequeue | `0—1—2` (a 1×3 open grid) | `{0:2, 1:3, 2:2}`, all wrong |
| 5 | forgetting `dist = {src: 0}` | `0—1—2` from 0 | `{1:1, 0:2, 2:2}` — the source gets distance 2 |
| 6 | mark on dequeue (variant B) | dense graph, V=1500 | correct, **7.09× slower**; on a grid only 1.04× |
| 7 | undirected cycle check with no `parent` | one edge `0—1` | `True`, should be `False` |
| 8 | directed cycle check with a plain `visited` set | diamond `0→1→3`, `0→2→3` | `True` on a DAG |
| 9 | rotting-oranges counter with `while q:` | `[[2]]` | 1, should be 0 |
| 10 | same | `[[2,1,1],[1,1,0],[0,1,1]]` | 5, should be 4 |
| 11 | "fix" the off-by-one with `minutes - 1` | `[[2]]` | −1, collides with the impossible sentinel |
| 12 | topological edges reversed (`adj[a].append(b)`) | `n=2, [[1,0]]` | `[1,0]`; length check **passes**, order invalid |
| 13 | same, on LC 207 | **every input** | Accepted — the bug is invisible until 210 |
| 14 | `indeg` built from a defaultdict over edges | a course in no edge pair | isolated node never enters the queue |
| 15 | DSU `p[b] = a` instead of `p[rb] = ra` | `n=5, [(0,1),(0,2),(3,1),(2,1)]` | count 1, truth 2; `find` disagrees with `count` |
| 16 | DSU with no path compression **and** no rank | n = 200,000 | 454 hops per find vs 1.28 — 350× |
| 17 | `list.pop(0)` as the BFS queue | any large graph | O(n) per pop; measured 28× on trees |
| 18 | clone-graph map written **after** the recursive call | any cycle, e.g. `1-2-3-4-1` | `RecursionError` |
| 19 | 4-directional `DIRS` on LC 1091 | `[[0,1],[1,0]]` | −1, should be 2 |
| 20 | visited keyed on `(r, c)` when the state is `(r, c, k)` | any "break at most k walls" | prunes the path that uses a wall |

---

# Recognition — the decision procedure

Run this before writing anything.

1. **Is it even a graph?** Look for: a grid · a list of pairs · "connected" · "depends on" ·
   "neighbours" · a set of states with legal moves. If yes, answer the **four decisions** of §1 out
   loud before touching the keyboard.

2. **Shortest / minimum number of steps, all moves equal cost?** → **BFS**. One source, or seed all
   of them (§6). This is the single most common Amazon graph shape.

3. **Just "does a path exist" / "how many components" / "fill this region"?** → **DFS or BFS**,
   whichever you type faster — but on a grid, BFS or an explicit stack, because of §3's recursion
   limit.

4. **"Prerequisites," "build order," "must come before"?** → **topological sort** (Kahn). Empty
   output ⇒ cycle. Check your edge direction with `n=2, [[1,0]]`.

5. **A cycle question?** Directed ⇒ three colours (or Kahn's length check). Undirected ⇒ DFS with a
   parent argument, or DSU's `union → False`.

6. **Edges arriving incrementally, or "are these two connected," or a component count off a raw edge
   list?** → **union-find**.

7. **Weights are not all equal?** → §10. Name Dijkstra / 0-1 BFS / A*, say why, and pivot.

## BFS vs DFS in one line each

| | What it gives you | What it costs |
|---|---|---|
| **BFS** | the **shortest** unweighted path, and level structure | O(V) queue; on a grid the frontier, O(m+n) typical |
| **DFS** | reachability, components, cycles, postorder/topological structure | O(V) stack — **and on a grid that stack is the problem** |

**If the question says "shortest," "minimum steps," "fewest," or "nearest," it is BFS and DFS is
simply the wrong tool** — not slower, wrong. If it says "how many," "does it exist," "fill," or
"detect a cycle," either works.

---

# The exit test

Three items, all cold, no notes, no autocomplete. **Graphs is not done until all three pass.**

1. **Grid BFS from a blank editor in under five minutes**, no lookups — `DIRS`, bounds check in the
   right order, `seen` marked at push time, distance carried. Then, without looking anything up,
   state what a missing `0 <=` does and give the 1×3 counterexample.
2. **Kahn's algorithm cold** — including `indeg = [0] * n` rather than a defaultdict, and the
   `len(order) != n` cycle check. Then run `n=2, [[1,0]]` in your head and say which direction the
   edges go and why.
3. **The DSU class cold** — `find` with path halving (iterative), `union` by rank, `count`, and
   `union → False` as the cycle detector. Then say the α(n) sentence honestly.

If item 1 fails, redo §3 and §4. If item 2 fails, redo §8. If item 3 fails, redo §9.

**PART 2 (worked examples, Tier A and Tier B) follows on "go."**
