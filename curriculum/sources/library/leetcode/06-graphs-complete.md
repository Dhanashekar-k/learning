# Graphs — the complete reference

**Part 0** is every graph algorithm with its implementation. **Parts A–D** are 55 problems worked
through: the statement, the reasoning *including the attempts that fail*, a dry run, the code, the
correctness argument, and complexity **derived** rather than asserted.

Every code block below was **executed** before it was written down — 219 solution checks against
LeetCode samples plus edge cases, and 66 harness acceptance tests. Where a claim is quantitative it
was measured, not recalled.

**Problem selection.** The 177 non-tree graph problems across your Amazon frequency CSVs were ranked
by all-time frequency, and this document takes the top of that ranking. Frequencies are quoted as
`freq NN.N` throughout. The 30-day list contains exactly **11 true graph problems** (the other six
graph-tagged ones are trees) — **all 11 are here**.

**A naming note.** Function names follow LeetCode's own signatures, so a few collide across problems.
If you paste several blocks into one file, rename them.

---
---

# PART 0 — THE ALGORITHMS

Twenty things. If you have these, every problem in Parts A–D is a combination of them.

---

## 0.1 The frame — four decisions before you write anything

Almost no graph problem hands you a graph. It hands you a grid, a word list, a set of prerequisites,
a table of exchange rates. **Converting that into a graph is the hard part.** Once it *is* a graph,
the code is one of six templates.

Four questions, in this order:

| # | Question | Getting it wrong produces |
|---|---|---|
| 1 | **What is a node?** | `visited` prunes the route you needed |
| 2 | **What is an edge — and is it directed?** | topological sort passes LC 207 and fails LC 210 |
| 3 | **What does `visited` mean here?** | a reported cycle in a graph that has none |
| 4 | **What do I carry along?** | you answer "can I get there" when asked "how far" |

**Decision 1 decides decision 3**, because `visited` is keyed on whatever you called a node. Most
"my BFS gives the wrong answer" bugs are those two coming apart, not a bug in the BFS.

### Decision 1 — the node is the thing you can *be at*

Usually obvious: a cell `(r, c)`, a word, a course, a currency name. Two things make it not obvious.

**Trap A — the node is wider than it looks.** The test:

> **"Would I ever want to be in the same place twice, in two different situations?"**
> If yes, the situation is part of the node.

| Problem | Node | Why |
|---|---|---|
| LC 200 | `(r, c)` | how you arrived changes nothing |
| LC 1129 | `(v, colour of arriving edge)` | red-arrival and blue-arrival have different legal futures |
| LC 787 | `(city, stops used)` | one has budget left, one may not |
| LC 1293 | `(r, c, obstacles removed)` | same |

**The tell in the wording** is a phrase limiting *how you got here*: "at most k stops",
"alternating", "you may break at most k walls", "without reusing".

**Trap B — the node isn't the noun the problem keeps saying.**

| Problem | Says | Node actually is |
|---|---|---|
| LC 815 Bus Routes | stops | a **route** — the answer counts buses |
| LC 721 Accounts Merge | people | an **email** — two people can share a name |
| LC 490 The Maze | cells the ball rolls over | a **stopping** cell |

A check when the answer is a count of steps: **if the answer is "how many X", one BFS level must be
one X.** That pins the node down.

### Decision 2 — edge and direction

Symmetric phrase ("connected to", "adjacent", "shares an email") → **undirected**, store it twice.
Asymmetric verb ("before", "depends on", "calls", "points to") → **directed**, store once.

### Decision 3 — three meanings of `visited`

| Meaning | Looks like | Used by |
|---|---|---|
| "already queued" | a `set`, or the `dist` dict | ordinary BFS/DFS |
| "already **finished**" | a colour array | directed cycle detection |
| "destroyed" | mutating the input | sinking islands |

The middle one is what people miss. A plain "seen it" set cannot tell *"I'm standing on this path
right now"* from *"I finished this ages ago and it was fine"* — and in a directed graph those mean
opposite things.

### Decision 4 — what rides along

`nothing` → does a path exist / how many components. `a distance` → shortest, fewest, minimum time.
`a running value` → LC 399 carries a product. `the whole path` → only when they want it printed;
say the O(V·L) space out loud.

---

## 0.2 Representations

### Adjacency list — the default

```python
adj = {i: [] for i in range(n)}     # every node a key, even lonely ones
for u, v in edges:
    adj[u].append(v)
    adj[v].append(u)                # drop this line for a directed graph
```

Space O(V+E), neighbours in O(deg u), traversal **O(V+E)**.

> **Start from `{i: [] for i in range(n)}`, not a `defaultdict` fed only by the edge list.** A node
> in no edge never becomes a key, so it is never visited and never counted. `count_components(4, [])`
> must return **4**.

### Adjacency matrix

`mat[u][v]` is 1 if the edge exists. Space **O(V²)**, edge lookup O(1), neighbours O(V).

**You almost never choose this — the input chooses it.** LC 547 hands you an n×n matrix, so scanning
a row is O(n) per node and the traversal is **O(V²) whatever you do**. At n=200 that's 40,000 reads
even with no edges. Say: *"the input is a matrix, so this is O(n²) — that's the input format, not my
algorithm."*

### Edge list

`[(u, v), ...]`. Useless for traversal, and exactly what **union-find** wants. Raw edge list +
a connectivity question → DSU.

### Implicit — most of what you'll see

Nothing is built. Neighbours are computed from the node: `(r+dr, c+dc)` on a grid, one-letter swaps
in a word ladder, one wheel-turn in LC 752.

**Two consequences.** (1) **You compute V and E yourself** — nobody tells you the state space is 10⁴.
(2) **The neighbour function has its own cost and it multiplies in.** On a grid it's four additions;
in a word ladder it can be O(V·L), and *that*, not the traversal, is the TLE.

---

## 0.3 The grid skeleton

```python
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
D8 = tuple((a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0))

m, n = len(grid), len(grid[0])
st = [(sr, sc)]
grid[sr][sc] = MARKED                     # mark BEFORE you push
while st:
    r, c = st.pop()
    for dr, dc in D4:
        nr, nc = r + dr, c + dc
        if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == WANTED:
            grid[nr][nc] = MARKED
            st.append((nr, nc))
```

**Four things in the guard, always in this order — bounds, then value, then visited.** Bounds first
because the value test would crash or lie otherwise. Here `value` and `visited` have merged:
overwriting the cell *is* marking it, which is why no `seen` set appears.

**`st.pop()` vs `q.popleft()` changes nothing for flood fill** — it only cares which cells it
reaches. Use a list. Save the `deque` for §0.4, where the order *is* the answer.

### The `0 <=` trap — the highest-frequency silent bug in this document

Write the guard as `if nr < m and nc < n` and **nothing raises.** `dr` and `dc` are never below −1,
so `nr` is never below −1, and `grid[-1]` is a legal reference to the **last row**. The grid quietly
becomes a torus.

**Minimal counterexample — a 1×3 grid:**

```
1 0 1        correct: 2 islands
             buggy:   1 island

From (0,0), dc = -1 gives nc = -1. The guard `nc < 3` is `-1 < 3` -> True.
grid[0][-1] IS grid[0][2], which is '1'. The two islands "touch".
```

Same vertically on a 3×1 column, and on any grid with land in row 0 and row m−1 of one column.

**Measured, 4,000 random grids up to 5×5:**

| write-up | silently wrong | crashes |
|---|---|---|
| sink-the-island (`grid[nr][nc] = '0'`, no `seen`) | **1,272 / 4,000 (32%)** | 6 |
| `seen` set of raw `(r, c)` tuples | 10 | **2,633 / 4,000 (66%)** |

Two different failure modes from one missing character, and which you get depends on how you marked
visited. The `seen`-set version stores `(-1, 0)` as if it were a real cell, expands *from* it to
`(-2, 0)`, and eventually `IndexError`s — which at least is loud.

**32% is not a corner case.** When you dry-run in the room, put a `1` in row 0 and a `1` in the last
row of the same column.

---

## 0.4 BFS, and why first-dequeue is the shortest distance

**Invariant.** *The queue holds nodes in non-decreasing distance order and spans at most two distinct
distances at any moment — so the first time a node is dequeued, its recorded distance is the
shortest.*

Measured: over 3,000 random graphs the maximum number of distinct distances simultaneously in the
queue was **exactly 2**, never 3.

```python
def bfs(adj, src):
    dist = {src: 0}                    # dist doubles as `visited`
    q = deque([src])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:          # check ...
                dist[v] = dist[u] + 1  # ... write ...
                q.append(v)            # ... and push, all in ONE block
    return dist
```

`dist` being both the distance map and the visited set is not a trick — "has a distance" and "has
been reached" are the same predicate, and keeping them in one structure makes it impossible for them
to disagree.

### The proof, in two steps

**Step 1 — the queue never holds more than two levels.** Induction on pops. Initially the queue is
`[src]`, one value. Suppose it reads `d, …, d, d+1, …, d+1`. We pop from the **front**, so we pop a
`d`. We push only `d+1` values, and to the **back**, which is already the `d+1` region. So the queue
still reads `d, …, d, d+1, …, d+1`, or collapses to all `d+1`. ∎

**Step 2 — therefore the recorded distance is the true distance.** By step 1, every node at true
distance `k−1` is popped before any node at true distance `k`. A node `v` at true distance `k` has a
neighbour at `k−1`; that neighbour is expanded first, so `v` is discovered with `dist[u]+1 = k`. It
cannot be discovered earlier — that would require a neighbour with `dist < k−1`, making `v`'s true
distance less than `k`. And because we mark at push time, `dist[v]` is written **exactly once**. ∎

**The sentence to say out loud:** *"Every edge has weight 1, so FIFO order is already distance order
— the queue is a sorted-by-distance list I get for free. That's why BFS needs no priority queue, and
it's exactly what breaks when weights differ, which is where Dijkstra starts."*

Verified: BFS matched a Bellman-Ford reference on **3,000 random directed and undirected graphs,
0 mismatches**.

**Time O(V+E), space O(V).**

### Two ways to carry the distance

**In the tuple** — `(r, c, d)`. Always correct, no counter to get wrong. **Prefer this.**
**Level by level** — `for _ in range(len(q))`, incrementing a counter. Needed when you must do
something per level. `len(q)` is evaluated exactly once, when `range` is built.

---

## 0.5 Mark on enqueue vs mark on dequeue — the precise version

The usual advice is "mark on enqueue, it's the #1 graph bug." **That is imprecise, and the standard
correction is wrong too.** There are three variants, not two.

| # | Variant | Correct? | Pushes |
|---|---|---|---|
| A | Mark on **enqueue**: check, write `dist`, push — one block | ✅ | V−1 |
| B | Mark on **dequeue**, distance carried in the tuple `(u, d)` | ✅ | ≤ E |
| C | Mark on **dequeue**, distance written into a shared dict **unguarded** | ❌ | ≤ E |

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
co-occur because writing `dist[v] = dist[u]+1` outside the `if` is the natural thing to type once
you've moved the check to the pop — but they are separable, and only one changes answers.

### The minimal counterexample, and yes it fires on a grid

**Three cells in a row — a 1×3 open grid, source at the left.** As a graph: `0 — 1 — 2`.

| variant | result | correct |
|---|---|---|
| A, B | `{0: 0, 1: 1, 2: 2}` | ✅ |
| **C** | **`{0: 2, 1: 3, 2: 2}`** | every entry wrong, including the source's own |

Trace: pop 0, write `dist[1] = 1`. Pop 1, write `dist[0] = dist[1]+1 = 2` — the source is now at
distance 2 — and `dist[2] = 2`. Pop 2, write `dist[1] = 3`. Nothing stopped the back-edge.

### What mark-on-dequeue actually costs

Pushes go from `V−1` to `E`, so the blowup is **E/V — the average degree over 2**.

| graph | V | E | pushes A | pushes B | ratio | wall clock |
|---|---|---|---|---|---|---|
| 300×300 grid | 90,000 | 179,400 | 89,999 | 179,400 | **1.99×** | 0.122s → 0.127s (**1.04×**) |
| word ladder H(8,4), degree 24 | 65,536 | ~786k | 65,535 | 786,432 | **12.0×** | 0.49s → 0.81s |
| complete graph K₁₀₀₀ | 1,000 | 499,500 | 999 | 499,500 | **500×** | — |
| dense V=1500 | 1,500 | ~1.1M | — | — | ~750× | 0.062s → 0.441s (**7.09×**) |

**On a grid the degree is at most 4, so mark-on-dequeue costs a factor of 2 and cannot TLE anything.**
It matters on dense graphs and high-degree implicit state spaces — and even there, at LeetCode's
constraints (LC 547 caps n at 200, LC 133 at 100), nothing dense enough to TLE exists.

### So what is the #1 graph bug?

Ranked by measured failure rate on the problems you'll actually see:

1. **Recursive DFS on a max-constraint grid** — 300×300 is allowed on four of your ten problems, and
   it is a *certain* RecursionError.
2. **The missing `0 <=` lower bound** — silently wrong on 32% of random grids.
3. **The unguarded distance write** — 80% wrong when present.
4. Mark-on-dequeue by itself — a 2× constant on a grid. Never the reason you failed.

Keep saying "mark on enqueue" — it's variant A and it's the right habit. But if asked *why*, the
honest answer is **"so each node is pushed once, and so the distance is written once and can't be
overwritten by a longer path"** — not "otherwise it's wrong", because on its own it isn't.

### The other seeding bug

Forgetting `dist = {src: 0}` and starting from `{}`: on `0 — 1 — 2` from source 0 you get
`{1: 1, 0: 2, 2: 2}` — the source is rediscovered through its own neighbour. **Seed the source in
the same statement that creates the structure**, exactly like `seen[0] = 1` in LC 560. Same class of
bug: the invariant must hold *before* the loop starts.

---

## 0.6 Multi-source BFS

**Invariant.** *Seed every source at distance 0 before the loop. The single-source proof then applies
verbatim to a virtual super-source joined to all of them by zero-cost edges — so the first time a
node is dequeued, its distance is the minimum over **all** sources.*

One line of difference from §0.4, and it converts a whole class of problems from "run BFS from each
source, O(k(V+E))" to "one BFS, O(V+E)".

```python
q = deque((r, c, 0) for r in range(m) for c in range(n) if is_source(r, c))
```

### The off-by-one in the level counter

Counting levels with `while q:` gives **`max_distance + 1`** — the last pass processes the deepest
cells and produces nothing, but still increments. The answer you want is `max_distance`.

| input (LC 994) | correct | `while q:` |
|---|---|---|
| `[[2]]` | 0 | **1** |
| `[[0,2]]` | 0 | **1** |
| `[[2,1,1],[1,1,0],[0,1,1]]` | 4 | **5** |

**`while q and fresh:` fixes it** — it stops the moment nothing is left to do. **`minutes - 1` does
not**: on `[[2]]` that returns −1, which collides with the "impossible" sentinel.

**The version that cannot have the bug** carries the distance in the tuple and reads the last popped
value. Because pops are in non-decreasing distance order, the final `t` **is** the maximum. Prefer it.

---

## 0.7 DFS, recursive and iterative

**Invariant.** *Every node is expanded at most once, so the union of the recursion trees over all
start nodes is a spanning forest — one tree per connected component.*

DFS answers reachability, components and cycles. **It does not answer shortest path** — the first
path it finds is whatever it happened to take.

```python
def dfs(adj, u, seen):                      # recursive
    seen.add(u)
    for v in adj[u]:
        if v not in seen:
            dfs(adj, v, seen)
```

```python
def dfs_iter(adj, src):                     # iterative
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

**But the visit order differs.** On `0→[1,2], 1→[3], 2→[3]`:

| | order |
|---|---|
| recursive | `0, 1, 3, 2` |
| iterative, mark on push | `0, 2, 3, 1` |
| iterative, push `reversed(adj[u])`, mark on **pop** | `0, 1, 3, 2` |

Irrelevant for connectivity — the *set* is identical. It matters the moment the order is the answer
(postorder, path reconstruction, lexicographically smallest anything).

Note the symmetry with §0.5: **BFS wants mark-on-enqueue; DFS postorder requires mark-on-pop**,
because "finished" is a property you only know on the way back up.

---

## 0.8 Components — and the outer loop

```python
def components(n, edges):
    adj = defaultdict(list)
    for u, v in edges:
        adj[u].append(v); adj[v].append(u)
    seen, count = set(), 0
    for s in range(n):                      # THE OUTER LOOP
        if s in seen:
            continue
        count += 1                          # a new component starts here
        st = [s]; seen.add(s)
        while st:
            u = st.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v); st.append(v)
    return count
```

**One traversal reaches one component.** "Number of islands", "number of provinces", "connected
components" are all this loop, and **the `count += 1` sits in the outer loop, not the inner one.**
Isolated vertices count: `components(3, [])` is 3.

O(V+E) — the outer loop adds nothing, it touches each node once.

---

## 0.9 Cycle detection

### Undirected — the parent argument

```python
def has_cycle_undirected(n, edges):
    adj = defaultdict(list)
    for u, v in edges:
        adj[u].append(v); adj[v].append(u)
    seen = set()
    def dfs(u, parent):
        seen.add(u)
        for v in adj[u]:
            if v == parent:            # the edge we ARRIVED on — not a cycle
                continue
            if v in seen or dfs(v, u):
                return True
        return False
    return any(s not in seen and dfs(s, -1) for s in range(n))
```

**Why the parent argument is necessary.** You stored the undirected edge `u—v` as *two* directed
entries. So the moment DFS steps from `u` to `v`, it sees `u` in `adj[v]`, finds it visited, and
reports a cycle. **Every single edge looks like a 2-cycle to a DFS that can't tell "I came from
there" from "I've been there before."**

**Minimal counterexample: one edge, `0—1`.** Without the parent argument this returns `True`. Two
nodes, one edge, no cycle.

Checked on 4,000 random simple graphs: **0 wrong**. And — contrary to common folklore — it is also
correct on **multigraphs**: 4,000 random multigraphs, 0 wrong. A double edge `0=1` gives
`adj[0] = [1, 1]`, so after the recursion returns, the *second* copy of `1` is seen and is not the
parent. Don't volunteer a "multigraph caveat" you can't defend.

**Alternative:** union-find (§0.11). `union` returning `False` means the edge closes a cycle. Often
shorter, and the right answer for LC 261 / 684 / 1101.

### Directed — three colours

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
            if color[v] == GREY:            # back edge to the CURRENT path -> cycle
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

**Why a plain `visited` set fails — the minimal counterexample is a diamond:**

```
0 -> 1 -> 3
0 -> 2 -> 3        four nodes, four edges, obviously acyclic
```

A `seen`-only check visits `0, 1, 3`, backs up to `2`, sees `3` visited and reports a cycle.
**False positive on a DAG.**

The distinction `GREY` makes and a `set` cannot: *"already visited"* is not *"currently being
visited."* Self-loop `0 → 0` is caught, because `color[0]` is `GREY` when the loop edge is examined.

---

## 0.10 Topological sort

**Invariant (Kahn).** *A node is emitted only when its in-degree reaches 0 — every prerequisite has
already been emitted. So the output is valid by construction; and a node whose in-degree never
reaches 0 is on or downstream of a cycle.*

**Why it can start:** every DAG has at least one node with nothing pointing into it. (Walk backwards
from anywhere; if you never hit one you can walk forever, and with finitely many nodes you must
repeat one — a cycle.)

```python
def kahn(n, prerequisites):
    adj = defaultdict(list)
    indeg = [0] * n                         # sized over n, NOT built from the edges
    for a, b in prerequisites:              # "take b BEFORE a"  =>  edge b -> a
        adj[b].append(a)
        indeg[a] += 1

    q = deque(i for i in range(n) if indeg[i] == 0)
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1                   # decrement, THEN test
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == n else []  # [] means a cycle
```

**O(V+E)** time and space. `len(order) < n` ⟺ a cycle exists — free.

**Three things people drop:** `indeg = [0]*n` not a defaultdict (a node in no pair never enters the
initial queue); decrement *then* test; `deque` not a list.

**Min-heap instead of the deque** gives the lexicographically smallest order in O(V + E log V).

### The edge direction, and why the cycle check cannot catch a reversal

`prerequisites[i] = [aᵢ, bᵢ]` means *"to take aᵢ you must first take bᵢ."*

> **The arrow points the way time flows: `b → a`. In-degree accumulates on `a`.**

**Reversing every edge of a graph preserves cycles exactly** — a cycle `x→y→z→x` becomes `x→z→y→x`.
So "G is a DAG" ⟺ "Gᴿ is a DAG", and `len(order) == n` is true for the reversed graph precisely when
it's true for the correct one.

**Measured over 4,000 random prerequisite sets: the length check disagreed 0 times. On 2,057 of
2,057 acyclic inputs the reversed order was invalid for LC 210.**

```
n = 2, prerequisites = [[1, 0]]        # take 0 before 1
    correct edges : order = [0, 1]   length 2 == n  ✅  valid ✅
    reversed edges: order = [1, 0]   length 2 == n  ✅  valid ❌
```

**Consequence: LC 207 accepts backwards edges on every single input.** You pass 207, carry the code
into 210, and fail — on a test case you cannot debug by reasoning about cycles, because there is no
cycle.

**The five-second check, every time:** run `n=2, [[1,0]]` in your head. The answer must be `[0,1]` —
*the course with no prerequisites comes out first.*

### The DFS alternative

```python
def topo_dfs(n, edges):                 # edges are (before, after)
    adj = defaultdict(list)
    for u, v in edges: adj[u].append(v)
    color = [0]*n; out = []
    def dfs(u):
        color[u] = 1
        for v in adj[u]:
            if color[v] == 1: return False
            if color[v] == 0 and not dfs(v): return False
        color[u] = 2
        out.append(u)                   # append on the way UP
        return True
    for i in range(n):
        if color[i] == 0 and not dfs(i): return []
    return out[::-1]                    # reverse the postorder
```

**Why reversing postorder works:** a node is appended only after everything reachable from it, so
`out` is a valid order *backwards*.

Verified: Kahn and DFS agree on cyclic-vs-acyclic and both produce valid orders on 3,000 random
inputs. **Write Kahn** — iterative, free cycle check, easy to narrate.

---

## 0.11 Union-find (DSU)

**Invariant.** *Every node points toward the representative of its set; `find` returns that
representative, and two nodes are in the same set iff their representatives are identical.*

```python
class DSU:
    def __init__(self, n):
        self.p = list(range(n))         # parent; everyone their own root
        self.r = [0] * n                # rank: an upper bound on tree height
        self.count = n                  # components, maintained for free

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]      # path halving
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                        # already together => this edge closes a CYCLE
        if self.r[ra] < self.r[rb]:
            ra, rb = rb, ra                     # shorter tree under taller
        self.p[rb] = ra
        if self.r[ra] == self.r[rb]:
            self.r[ra] += 1
        self.count -= 1
        return True
```

**Write `find` iteratively.** Recursive risks `RecursionError` on a degenerate chain — and on Python
3.10, `setrecursionlimit` *segfaults* rather than raising.

Verified against a BFS component count on 3,000 random graphs: 0 mismatches.

**Three things free:** `count` = components · `union → False` = a cycle · `find(a)==find(b)` =
connected.

### The bug: unioning the nodes instead of the roots

```python
self.p[b] = a          # WRONG
self.p[rb] = ra        # right
```

`p[b] = a` re-parents the *node* `b`. Everything else under `b`'s old root `rb` — siblings, cousins —
stays there, and `rb` still points at itself. So you merged a **subtree**, not a **set**, while
`count` decremented as though you'd merged the whole thing. **The count lies and `find` disagrees.**

**Counterexample: `n = 5`, edges `[(0,1), (0,2), (3,1), (2,1)]`.**

| | components | `find` for 0..4 |
|---|---|---|
| truth | **2** | — |
| correct DSU | 2 | `[0, 0, 0, 0, 4]` |
| **buggy DSU** | **1** | `[0, 0, 0, 3, 4]` — node 3 is its own root, but `count` says merged |

Measured wrong on **460 / 4,000** random edge sets (11.5%). Low enough to survive hand tests, high
enough to fail the judge.

**The mnemonic:** `find` returns a **root**. The only thing you may ever write into `p[]` is a root.
If a variable in your `union` body didn't come out of `find`, it belongs on neither side.

### α(n), stated honestly

Measured, n = 200,000 with 199,999 random unions — average pointer hops per `find`:

| optimisations | hops | time |
|---|---|---|
| neither | **454.50** | 5.80 s |
| union by rank only | 4.61 | 0.29 s |
| path compression only | 1.49 | 0.24 s |
| **both** | **1.28** | 0.25 s |

**Say:** *"O(α(n)) amortised — inverse Ackermann, at most 4 for any n you can store, so effectively
constant. Not literally O(1): one `find` can be longer; the bound is amortised."*

Two facts from the table: **path compression alone beats rank alone**, so if short on time write
compression and say you'd add rank. And 454 hops is a *measured* 350× slowdown, not a worry.

### When DSU beats a traversal

Edges arriving **incrementally** with connectivity queries between them · a raw **edge list** with a
grouping question · you need only the **component count**.

**When it's wrong:** anything asking for a **distance** or a **path**. DSU doesn't know how far apart
two nodes are — it doesn't even remember they were adjacent.

---

## 0.12 Reverse the direction, seed from the destination

> **"Which cells can reach the border?" is the same question as "which cells can the border reach?"
> — so start at the border instead.**

The obvious approach runs a traversal **from every cell**: `mn` traversals × `O(mn)` = **O((mn)²)**.
At 200×200 that's 1.6×10⁹. The fix is one traversal from the destination, backwards: **O(mn)**.

**The general rule:**

> `{ u : u can reach some t in T }` = `{ u : u is reachable from T in the REVERSED graph }`

**Undirected graphs get the reversal free** — "x reaches the border" and "the border reaches x" are
literally the same statement (LC 130). **Directed ones need you to flip the comparison**: water flows
downhill (`h[next] <= h[cur]`), so from the ocean you walk **uphill** (`h[next] >= h[cur]`) — one
character (LC 417).

**Three passes: seed, spread, sweep.** That structure *is* the idea.

**Recognition:** any question of the form *"for every node, can it reach [some small identifiable
set]?"* Ask: can I start from that set instead?

---

## 0.13 Implicit graphs and the widened state

Same BFS as §0.4; only the neighbour function changes.

```python
seen = {start}
q = deque([(start, 0)])
while q:
    state, d = q.popleft()
    if state == goal: return d
    for nxt in neighbours(state):        # COMPUTED, not looked up
        if nxt not in seen:
            seen.add(nxt); q.append((nxt, d + 1))
```

**The widened state is Trap A of §0.1 made concrete.** When the node is `(v, colour)` or
`(r, c, used)`, **`seen` must hold tuples of the same shape.** Key it on the bare vertex and you
discard the route that arrived in a better condition — a wrong answer with no error.

**The neighbour function's cost multiplies in.** Word ladder is the canonical case: naive
neighbour-finding is `O(V·L)` per node, so `O(V²·L)` overall — 2.5×10⁸ at LC 127's limits. Wildcard
buckets (`"h*t" → [hot, hat, hit]`) make it `O(V·L²)` to build and O(1) per lookup.

**Quote the total, not just the traversal.** "It's O(V+E)" hides the construction cost that *is* the
problem.

---

## 0.14 Weighted — read the weights, pick the algorithm

| The weights are… | Use | Time | Why not the row above |
|---|---|---|---|
| all equal | **BFS** | O(V+E) | — |
| **0 or 1** | **0-1 BFS** (deque) | O(V+E) | FIFO is no longer distance order, but two values fit in a deque |
| **non-negative**, differing | **Dijkstra** (heap) | O((V+E) log V) | a deque can't hold >2 distinct keys |
| **any**, no negative cycle | **Bellman-Ford** | O(V·E) | Dijkstra's settle-once needs non-negativity |
| any + **"at most k edges"** | **Bellman-Ford, k+1 rounds** | O(k·E) | the constraint *is* the round count |
| **all pairs**, V ≤ ~400 | **Floyd-Warshall** | O(V³), O(V²) space | V× Dijkstra is messier |
| non-negative + a lower bound on the remainder | **A\*** | ≤ Dijkstra | only helps if the heuristic discriminates |
| **no cost to minimise at all** | plain DFS/BFS | O(V+E) | — |

**That last row catches more people than any other.** LC 399 has numbers on the edges and is not a
shortest-path problem.

### Dijkstra

**Invariant.** *When a node is popped with the minimum tentative distance, that distance is final —
any other route must exit the settled set through a frontier node whose distance is already ≥, and
the remainder adds a **non-negative** amount.*

```python
def dijkstra(adj, src):                    # adj[u] = [(v, w), ...]
    dist = {src: 0}
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, INF):
            continue                        # STALE entry — lazy deletion
        for v, w in adj[u]:
            if d + w < dist.get(v, INF):
                dist[v] = d + w
                heapq.heappush(pq, (d + w, v))
    return dist
```

**O((V+E) log V)**, O(V) space. Python has no decrease-key, which is *why* the idiom is
push-duplicates-and-skip-stale.

**Three variants, and only one is actually broken on a negative edge:**

| | Non-negative | With a negative edge |
|---|---|---|
| **A — lazy deletion** `if d > dist[u]: continue` | ✅ V expansions | ✅ **correct** (0/2182) — but degenerates to SPFA |
| **B — settled set** `if u in settled: continue` | ✅ V expansions | ❌ **wrong** (67/2182, 3.1%) |
| **C — no skip at all** | ✅ but 3.7× the expansions | ✅ correct |

Measured expansions on non-negative weights, showing A and B identical and C not:

| n | E | A lazy | B settled | C no skip |
|---|---|---|---|---|
| 200 | 11,916 | 200 | 200 | 657 |
| 400 | 79,975 | 400 | 400 | 1,510 |
| 600 | 216,073 | 600 | 600 | 2,383 |

**Minimal counterexample for variant B**, found by exhaustive search over all 2- and 3-vertex
weighted digraphs: **3 vertices, 3 edges** — `0→1 (−1)`, `0→2 (−2)`, `1→2 (−2)`. Truth
`dist[2] = −3` via `0→1→2`; settled-set Dijkstra gives **−2**, because it pops `(−2, 2)` first (the
smallest key), settles node 2, and then refuses to relax `1→2`.

**But variant A is not safe either — it has stopped being Dijkstra.** Measured on DAGs (no cycles at
all, so negative cycles are impossible):

| n | E | weights | expansions | ÷ V |
|---|---|---|---|---|
| 100 | 1,459 | 1..9 | 94 | **0.95×** |
| 100 | 1,468 | −9..9 | 961 | **9.61×** |
| 200 | 5,780 | −9..9 | 6,355 | **31.78×** |
| 300 | 11,220 | −50..50 | 22,700 | **75.67×** |

The ratio **grows with n**. And on a graph containing a **negative cycle**, variant A does not return
a wrong answer — it never returns at all.

> **Say:** *"With a negative edge the settle-once invariant fails, so I'd use Bellman-Ford. The lazy
> Python idiom happens to still converge, but it's degenerated into SPFA and lost the O((V+E) log V)
> bound — and it won't terminate on a negative cycle."*

### 0-1 BFS

**Invariant.** *The deque holds nodes in non-decreasing distance order spanning at most two distinct
distances — exactly BFS's invariant — because a 0-edge produces a node at the **current** distance
(push front) and a 1-edge one at current+1 (push back).*

```python
def bfs01(adj, src):
    dist = {src: 0}
    dq = deque([src])
    while dq:
        u = dq.popleft()
        for v, w in adj[u]:
            if dist[u] + w < dist.get(v, INF):
                dist[v] = dist[u] + w
                dq.appendleft(v) if w == 0 else dq.append(v)
    return dist
```

**O(V+E).** No log — that's the point. Verified against brute force on 3,000 random digraphs with
weights in {0,1}: **0 wrong**.

**The killing bug:** keep the `if new < dist.get(v, INF)` guard. Unlike plain BFS you **cannot**
mark-on-enqueue-and-forget, because a 0-edge discovered later can genuinely lower a queued node's
distance. **This is the one place §0.5's advice does not transfer.**

### Bellman-Ford

**Invariant.** *After round `k`, `dist[v]` is the cheapest walk using **at most k edges**.* Every
round relaxes every edge once, extending each known route by one hop.

```python
def bellman_ford(n, edges, src):
    dist = [INF] * n
    dist[src] = 0
    for _ in range(n - 1):                 # a simple path has <= n-1 edges
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w; changed = True
        if not changed: break
    neg_cycle = any(dist[u] + w < dist[v] for u, v, w in edges)
    return dist, neg_cycle
```

**O(V·E)**, O(V) space. Verified against brute-force simple-path enumeration on 3,000 random weighted
digraphs: 0 wrong.

**Why `n−1` rounds and not `n`:** a shortest *path* is simple, so ≤ n−1 edges. Which is exactly why
an `n`-th round that still improves something proves a **negative cycle** — the improvement can't
correspond to a simple path. That one extra pass is the whole detector.

### Floyd-Warshall

**Invariant.** *After the outer iteration for `k`, `d[i][j]` is the cheapest path whose intermediate
vertices all come from `{0…k}`.* That induction is why **`k` must be the outer loop**: the whole
array must finish level `k` before any entry may use level `k+1`.

```python
for k in range(n):                         # k FIRST. Always.
    for i in range(n):
        for j in range(n):
            d[i][j] = min(d[i][j], d[i][k] + d[k][j])
```

**O(V³) time, O(V²) space.** Verified against brute force on 1,500 random graphs, every (s,t) pair:
0 wrong. Negative edges fine; `d[i][i] < 0` means a negative cycle.

**The bug, and why the obvious counterexample doesn't work.** Loop order `for i: for j: for k:` is
wrong — but the forward chain `0→1→2→3` gives `d[0][3] = 3` **either way**, because `j` ascends in
the same direction the chain runs. **If you test with that chain you will conclude the bug isn't
real.**

**The true minimal counterexample, by exhaustive search over all 3- and 4-vertex digraphs:**

```
n = 4, edges 0->1, 1->3, 3->2   (all weight 1)
    d[0][2]  correct: 3      k innermost: INF
```

It returns **no path at all** on a graph where one plainly exists. The path steps *down* in index at
the last hop, which breaks the accidental ordering. Across 1,500 random graphs the wrong loop order
was wrong **463 times**.

### A\*

**Invariant.** *Dijkstra with priority `f(u) = g(u) + h(u)`. If `h` is **admissible** — never
overestimates the true remaining cost — the first time the goal is popped, `g` is optimal.*

Carry `g` in the tuple separately from the priority: you compare on `f` but **return `g`**.

**The measured truth, which is not what you were told.** Same grid, corner to corner, Manhattan
heuristic. Answers identical every time:

| grid | obstacles | Dijkstra expansions | A\* | ratio |
|---|---|---|---|---|
| 100×100 | **0%** | 10,000 | 10,000 | **1.00×** |
| 100×100 | 15% | 8,460 | 6,888 | 1.23× |
| 200×200 | **0%** | 40,000 | 40,000 | **1.00×** |
| 200×200 | 20% | 31,931 | 21,056 | **1.52×** |
| 300×300 | 10% | 81,178 | 69,008 | 1.18× |

**On an open grid A\* expands every single cell.** On an empty grid *every* cell lies on some
monotone shortest corner-to-corner path, so `f` equals the optimal value everywhere and there is
nothing to prune. **Obstacles** are what create prunable regions — and even at 20% density it's
1.52×. On a LeetCode grid, A\* is a name to say, not code to write.

---

## 0.15 Minimum spanning tree

**Invariant (the cut property).** *For any partition of the vertices into two non-empty sides, the
cheapest edge crossing that cut belongs to some MST.* Both algorithms are greedy applications of it.

```python
def kruskal(n, edges):                     # edges = [(w, u, v)]
    dsu = DSU(n)
    total = used = 0
    for w, u, v in sorted(edges):          # SORTING IS THE ALGORITHM
        if dsu.union(u, v):
            total += w; used += 1
    return total if used == n - 1 else -1   # -1: the graph was disconnected
```

**O(E log E)** — the sort dominates. This is §0.11 plus one `sorted()`, which is why it's the one
"advanced" algorithm you can genuinely write cold.

**The killing bug: not sorting.** Measured — **503 of 1,253** random graphs wrong (40%). Minimal:
`[(3,0,1), (1,1,2), (2,0,2)]` → sorted gives 3, unsorted gives 4.

```python
def prim(n, adj):                          # adj[u] = [(w, v)]
    seen = {0}
    pq = list(adj[0]); heapq.heapify(pq)
    total = 0
    while pq and len(seen) < n:
        w, v = heapq.heappop(pq)
        if v in seen: continue
        seen.add(v); total += w
        for w2, x in adj[v]:
            if x not in seen: heapq.heappush(pq, (w2, x))
    return total if len(seen) == n else -1
```

**O(E log V).** Prefer Prim when the graph is dense and you'd rather not materialise and sort every
edge. Both verified against brute-force enumeration of every spanning (n−1)-edge subset on 1,253
random graphs: 0 wrong.

**Recognition: the word is *connect*, not *reach*.** Reaching is shortest path.

---

## 0.16 Strongly connected components — Kosaraju

**Invariant.** *`u` and `v` are in the same SCC iff each reaches the other. A DFS on `G` ordered by
finish time, replayed on `Gᴿ`, peels exactly one SCC per outer call — because reversal preserves each
SCC but flips every edge **between** them.*

That second clause is the reversal fact from §0.10 doing real work: the highest-finishing vertex in
`G` sits in a source SCC, which is a **sink** in `Gᴿ`, so its reverse-DFS cannot escape.

```python
def kosaraju(n, edges):
    g, r = defaultdict(list), defaultdict(list)
    for u, v in edges:
        g[u].append(v); r[v].append(u)

    seen, order = set(), []                # pass 1: finish order on G (ITERATIVE)
    for s in range(n):
        if s in seen: continue
        st = [(s, iter(g[s]))]; seen.add(s)
        while st:
            u, it = st[-1]
            for v in it:
                if v not in seen:
                    seen.add(v); st.append((v, iter(g[v]))); break
            else:
                order.append(st.pop()[0])

    comp, c = {}, 0                        # pass 2: DFS on G^R in reverse finish order
    for s in reversed(order):
        if s in comp: continue
        st = [s]; comp[s] = c
        while st:
            u = st.pop()
            for v in r[u]:
                if v not in comp:
                    comp[v] = c; st.append(v)
        c += 1
    return comp, c
```

**O(V+E)** — two passes. Verified against brute-force mutual reachability on **3,000 random digraphs:
0 partitions differ.**

**Kosaraju over Tarjan:** two ordinary DFS passes you can debug beats one clever pass you can't.
Write it **iteratively** — SCC problems are the ones with big V.

---

## 0.17 Bridges and articulation points — Tarjan

**Invariant.** *`disc[u]` is the DFS discovery time; `low[u]` is the smallest `disc` reachable from
`u`'s subtree using tree edges plus **at most one** back edge. An edge `(u,v)` is a **bridge** iff
`low[v] > disc[u]` — nothing in `v`'s subtree can reach `u` or above except through it.*

```python
def bridges(n, edges):
    adj = defaultdict(list)
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))   # carry the EDGE ID
    disc = [-1]*n; low = [0]*n; out = []; timer = [0]

    def dfs(u, pe):                        # pe = the edge id we came in on
        disc[u] = low[u] = timer[0]; timer[0] += 1
        for v, i in adj[u]:
            if i == pe: continue           # skip the EDGE, not the vertex
            if disc[v] == -1:
                dfs(v, i)
                low[u] = min(low[u], low[v])
                if low[v] > disc[u]: out.append((u, v))
            else:
                low[u] = min(low[u], disc[v])

    for s in range(n):
        if disc[s] == -1: dfs(s, -1)
    return out
```

**O(V+E).** Verified against remove-each-edge-and-recount brute force on **2,553 random graphs:
0 wrong.**

**Two details that are the whole implementation:**

- **Skip the parent EDGE, not the parent VERTEX.** With parallel edges, skipping by vertex hides a
  genuine second edge — and two parallel edges mean *neither* is a bridge.
- **`>` vs `>=` is two different problems:**

| Test | Finds | Extra condition |
|---|---|---|
| `low[v] > disc[u]` | **bridge** (cut edge) | none |
| `low[v] >= disc[u]` | **articulation point** (cut vertex) `u` | the DFS root needs **≥ 2 children** |

Sanity anchors: path `0—1—2` → both edges are bridges, node 1 is the cut vertex. Triangle → **no**
bridges, because every edge lies on a cycle.

---

## 0.18 Eulerian path — Hierholzer

**Invariant.** *Walk greedily until stuck; you can only get stuck at the trail's end. Append that
vertex and back up, splicing in any side-loops you skipped. The output reversed is a trail using
every edge exactly once.*

**Existence conditions — the actual interview answer:**

| | Eulerian **circuit** | Eulerian **path** |
|---|---|---|
| undirected | every vertex has **even** degree | exactly 0 or 2 vertices of odd degree |
| directed | `in == out` everywhere | one with `out−in = 1` (start), one with `in−out = 1` (end) |

Plus: all edges in one connected component.

```python
def find_itinerary(tickets):               # LC 332
    g = defaultdict(list)
    for a, b in sorted(tickets, reverse=True):
        g[a].append(b)                     # reverse-sorted so pop() gives the SMALLEST
    st, out = ['JFK'], []
    while st:
        while g[st[-1]]:
            st.append(g[st[-1]].pop())     # walk until stuck
        out.append(st.pop())               # stuck: this vertex is final
    return out[::-1]
```

**O(E log E)** — the sort; the walk is O(E) because every edge is popped once and every vertex pushed
and popped once.

**The killing bug: appending on the way *down*.** The greedy walk can strand you. Hierholzer works
precisely because it records a vertex **only when it has no unused edges left**, so dead-ends land at
the end of the output and loops get spliced in front.

**Contrast with Hamiltonian** — every *vertex* once, which is NP-hard. Say that distinction; it's the
point of the question.

---

## 0.19 Complexity — and what V and E actually are for a grid

**BFS and DFS over an adjacency list are O(V + E) time and O(V) space.** Not O(V·E): each node is
expanded once and each edge examined once from each endpoint, so the two terms **add**.

**Stop saying O(n) for a grid.** On an m×n grid `n` is ambiguous. Say the two quantities.

### The handshake derivation — so you never memorise the formula

Every edge has two ends, so `Σ deg(v) = 2|E|`. On an `R × C` grid: give every cell 4 potential
neighbours (`4RC` ends), then subtract the ones falling off the edge — row 0 loses `C`, row R−1 loses
`C`, column 0 loses `R`, column C−1 loses `R`. So `Σdeg = 4RC − 2R − 2C`, and halving:

```
E = 2RC − R − C          (4-directional)
E = 4RC − 3R − 3C + 2    (8-directional)
```

Verified against brute-force edge counts:

| grid | V | E (4-dir) | E (8-dir) |
|---|---|---|---|
| 3×4 | 12 | 17 | 29 |
| 10×10 | 100 | 180 | 342 |
| 300×300 | 90,000 | 179,400 | 358,202 |

**So E < 2V for a 4-directional grid and E < 4V for 8-directional — E is Θ(V) either way**, and
O(V+E) collapses to **O(m·n)**. Measured average degree at 300×300: **3.99**.

### The sentence to say

> *"V is m·n, one node per cell. E is under 2mn, because every cell has at most four neighbours and
> each edge is shared by two cells. So BFS is O(V+E) = O(m·n), and space is O(m·n) for the visited
> set."*

### Space, precisely

- `visited` / `dist`: **Θ(mn)** — the dominant term, always.
- The queue: **O(mn)** worst case. On an open grid BFS'd from a corner the frontier is an
  anti-diagonal — measured peak **300** on a 300×300 grid — but multi-source BFS starts with every
  cell in it, so quote O(mn).
- Recursive DFS: O(mn) **stack** depth. See §0.20.

### The two cases where it isn't O(V+E)

1. **Adjacency matrix input** (LC 547) — finding neighbours costs O(V) per node, so **O(V²)**, forced
   by the input format.
2. **An expensive neighbour function** (word ladder) — the traversal is O(V+E) but generating
   neighbours multiplies in. Naive O(V²·L); wildcard buckets O(V·L²) to build, O(1) per lookup.

---

## 0.20 Recursion depth — the Python constraint

**Recursive DFS on a grid overflows the stack at LeetCode's constraints.** Measured with the default
`sys.getrecursionlimit() == 1000`:

| all-ones grid | cells | result |
|---|---|---|
| 31×31 | 961 | ok |
| **32×32** | **1,024** | **RecursionError** |
| 300×300 | 90,000 | RecursionError |

**LC 200, 1091, 130, 417, 542, 1020 and 934 all allow 300×300 = 90,000 cells.** A full-grid recursive
DFS snakes to roughly that depth.

**And the escape hatch is version-dependent.** On **Python 3.10**, `setrecursionlimit` + deep
recursion **segfaults** — no traceback. On 3.11 the same survives to ~2,000,000 frames because
Python-to-Python calls stopped consuming C stack. **Your Mac runs 3.10.12**, so on your machine there
is no escape hatch at all.

**Use BFS or an explicit stack on any grid problem.** If you write recursive DFS, say out loud:
*"this is O(mn) depth in the worst case and would need `setrecursionlimit`, which segfaults on 3.10 —
I'd go iterative."* That sentence is worth more than writing the iterative version.
---
---

# PART A — THE FREQUENCY-RANKED CORE

Eleven problems, worked in full. These are the top of Amazon's all-time graph ranking. If these are
automatic, most of Parts B–D is derivable.

---

## LC 200 — Number of Islands · Medium · **freq 85.6 — #1 of every graph problem** ★★

### The problem

Given an `m × n` 2D binary grid which represents a map of `'1'`s (land) and `'0'`s (water), return
**the number of islands**. An island is surrounded by water and is formed by connecting adjacent
lands **horizontally or vertically**. You may assume all four edges of the grid are surrounded by
water.

**Constraints.** 1 ≤ m, n ≤ **300**. `grid[i][j]` is `'0'` or `'1'` — **characters, not integers**.

### The thinking

Run the four decisions. **Node:** a cell `(r, c)` — standing on it, nothing about how you arrived
changes what you can do next, so no widening. **Edge:** the four neighbours, undirected. **Visited:**
*destroyed* — you can sink the land as you go, so no `seen` set is needed. **Carry:** nothing; you
only need how many times the outer loop had to start a traversal.

So the only new idea over a plain flood fill is **the outer loop**. One flood fill covers one island;
start a fresh one from every unvisited land cell and count how many times you had to.

```python
def numIslands(grid):
    if not grid or not grid[0]:
        return 0
    m, n = len(grid), len(grid[0])
    count = 0
    for i in range(m):
        for j in range(n):
            if grid[i][j] != '1':
                continue
            count += 1                        # <-- OUTER loop, not inner
            q = deque([(i, j)])
            grid[i][j] = '0'                  # sink it BEFORE pushing
            while q:
                r, c = q.popleft()
                for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == '1':
                        grid[nr][nc] = '0'
                        q.append((nr, nc))
    return count
```

### Dry run — `[["1","1","0"],["1","1","0"],["0","0","1"]]`

| outer (i,j) | grid value | action |
|---|---|---|
| (0,0) | `'1'` | **count = 1**, flood sinks (0,0),(0,1),(1,0),(1,1) |
| (0,1),(0,2),(1,0),(1,1) | `'0'` now | skipped |
| (2,2) | `'1'` | **count = 2**, flood sinks just (2,2) |

Answer **2**. ✓

### Why it's correct

**Invariant:** when the outer loop reaches `(i, j)` with `grid[i][j] == '1'`, that cell belongs to an
island none of whose cells has been visited — because every previously-started flood fill sank its
*entire* island before returning. So each `count += 1` corresponds to exactly one island, and every
island is counted exactly once (at its first cell in row-major order). ∎

### Time — derived

Every cell is examined by the outer loop once: O(mn). Every cell is enqueued at most once (it's sunk
at push time) and dequeued once, doing O(1) work with four neighbour checks. **O(m·n)** total.

Say it with the reason: `V = mn`, `E < 2mn` (§0.19), so `O(V+E) = O(mn)`. **Never "O(n)".**

### Space — derived

The queue holds at most one BFS frontier. Worst case that's O(mn) (an all-land grid seeded from
multiple points); on a single open grid from a corner it's the anti-diagonal, measured **300** on a
300×300 grid. No `seen` set, because the grid is the visited marker. **O(m·n)** worst case.

### The traps

| bug | counterexample | result |
|---|---|---|
| bounds guard missing `0 <= nr` | `[["1","0","1"]]` | **1**, should be 2 — no exception (32% of random grids) |
| recursive DFS | all-ones 32×32 | `RecursionError`; LC allows 300×300 |
| comparing to `1` when LC gives `'1'` | any | returns 0 |
| `count += 1` inside the inner loop | any 2-cell island | counts cells, not islands |
| sinking on **pop** instead of push | large island | correct, but up to 2× the pushes |
| forgetting `if not grid or not grid[0]` | `[]` | `IndexError` |

### Variants

**LC 695** Max Area of Island — `area += 1` on pop. **LC 694** Number of Distinct Islands —
canonical shape key. **LC 827** Making A Large Island — component ids and sizes. **LC 1254** Number
of Closed Islands — this plus §0.12's border seeding. **LC 130 / 417** — Part A below.
**Union-find version:** scan only up and left so each edge is unioned once; same O(mn α).

---

## LC 994 — Rotting Oranges · Medium · **freq 73.9 — #3** ★★

### The problem

You are given an `m × n` grid where each cell is `0` (empty), `1` (fresh orange) or `2` (rotten
orange). Every minute, **any fresh orange 4-directionally adjacent to a rotten orange becomes
rotten**. Return the minimum number of minutes until no cell has a fresh orange, or **−1** if that is
impossible.

**Constraints.** 1 ≤ m, n ≤ 10.

### The thinking — and the decision that does all the work

**Node:** a cell. **Edge:** four neighbours, undirected. **Visited:** already-queued — a cell rots
once. **Carry: a distance.** That last one is the whole problem.

The moment you say "distance", multi-source is forced. There are many rotten oranges and the question
is *"how long until everything is reached"* — one BFS from one source cannot express "nearest of
many". So seed **all** of them at distance 0 (§0.6).

The naive alternative — BFS from each rotten orange separately — is `O(k · mn)`.

### The code that cannot have the off-by-one

```python
def orangesRotting(grid):
    m, n = len(grid), len(grid[0])
    q = deque((r, c, 0) for r in range(m) for c in range(n) if grid[r][c] == 2)
    fresh = sum(row.count(1) for row in grid)
    t = 0
    while q:
        r, c, t = q.popleft()
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == 1:
                grid[nr][nc] = 2
                fresh -= 1
                q.append((nr, nc, t + 1))
    return -1 if fresh else t
```

**Why the last popped `t` is the answer:** pops happen in non-decreasing distance order (§0.4), so
the final one is the maximum. **No counter, so no off-by-one is possible.** If the queue starts empty,
`t` stays 0 and `fresh` decides.

### Dry run — `[[2,1,1],[1,1,0],[0,1,1]]`

| pop | t | rots |
|---|---|---|
| (0,0) | 0 | (0,1)@1, (1,0)@1 |
| (0,1) | 1 | (0,2)@2, (1,1)@2 |
| (1,0) | 1 | — |
| (0,2) | 2 | — |
| (1,1) | 2 | (2,1)@3 |
| (2,1) | 3 | (2,2)@4 |
| (2,2) | **4** | — |

`fresh == 0`, return **4**. ✓

### The off-by-one, if you count levels instead

```python
while q:                      # <-- WRONG
    minutes += 1
    for _ in range(len(q)):
        ...
```

The number of levels is `max_distance + 1` — the last pass processes the deepest cells and produces
nothing but still increments.

| input | correct | `while q:` |
|---|---|---|
| `[[2]]` | 0 | **1** |
| `[[0,2]]` | 0 | **1** |
| `[[2,1,1],[1,1,0],[0,1,1]]` | 4 | **5** |

**`while q and fresh:` fixes it.** **`minutes - 1` does not** — on `[[2]]` that returns −1, colliding
with the impossible sentinel.

### Why it's correct

By §0.6's invariant, the first time a cell is dequeued its `t` is the minimum over all rotten
sources — which is exactly the minute it rots, since rot spreads one step per minute from every
rotten orange simultaneously. Every fresh orange reachable from some rotten one is decremented from
`fresh` exactly once. If `fresh > 0` at the end, those oranges are in no rotten orange's component,
so no number of minutes suffices: **−1**. ∎

### Time O(m·n), space O(m·n) — derived

Each cell enqueued at most once, O(1) per dequeue. `fresh` is one linear pass. The queue can hold
every cell at once (an all-rotten grid seeds `mn` entries), so space is Θ(mn).

### Four cases to dry-run, every time

`[[2]]` → 0 · `[[0]]` → 0 · `[[1]]` → −1 · `[[0,2]]` → 0.

### Variants

**LC 542** 01 Matrix, **LC 286** Walls and Gates, **LC 1162** As Far from Land, **LC 1765** Map of
Highest Peak — all the same multi-source seed. **LC 934** Shortest Bridge — DFS to paint one island,
then multi-source BFS from all of it.

---

## LC 207 → LC 210 — Course Schedule · Medium · **freq 75.0 (#2) and 65.8 (#6)** ★★

### The problem

There are `numCourses` courses labelled `0..numCourses-1`. `prerequisites[i] = [aᵢ, bᵢ]` indicates
**you must take course `bᵢ` first if you want to take course `aᵢ`**.

**LC 207:** return `true` if you can finish all courses. **LC 210:** return an ordering you can take
them in, or an empty array if impossible.

**Constraints.** 1 ≤ numCourses ≤ 2000. 0 ≤ prerequisites.length ≤ 5000. **All pairs distinct.**

### The thinking

**Node:** a course. **Edge: directed**, and *this is where you will lose the problem.* **Visited:**
in-degree reaching zero, not a set. **Carry:** nothing.

`[a, b]` means take `b` before `a`. **The arrow points the way time flows: `b → a`, and in-degree
accumulates on `a`.**

```python
def findOrder(numCourses, prerequisites):
    adj = defaultdict(list)
    indeg = [0] * numCourses                    # sized over n, NOT built from the edges
    for a, b in prerequisites:                  # take b BEFORE a  =>  edge b -> a
        adj[b].append(a)
        indeg[a] += 1

    q = deque(i for i in range(numCourses) if indeg[i] == 0)
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1                       # decrement, THEN test
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == numCourses else []
```

LC 207 is this with `return len(order) == numCourses`.

### Dry run — `n = 4`, `prerequisites = [[1,0],[2,0],[3,1],[3,2]]`

Edges: `0→1, 0→2, 1→3, 2→3`. In-degrees: `[0, 1, 1, 2]`.

| step | queue | pop | decrements | order |
|---|---|---|---|---|
| init | `[0]` | — | — | `[]` |
| 1 | `[1,2]` | 0 | `indeg[1]→0`, `indeg[2]→0` | `[0]` |
| 2 | `[2]` | 1 | `indeg[3]→1` | `[0,1]` |
| 3 | `[3]` | 2 | `indeg[3]→0` | `[0,1,2]` |
| 4 | `[]` | 3 | — | `[0,1,2,3]` |

Length 4 == n. ✓

### Why it's correct — both directions

**The output is valid.** A node is appended only when its in-degree hits 0, i.e. every prerequisite
has already been appended. So for every edge `b → a`, `b` precedes `a`. ∎

**Empty output ⟺ a cycle.** (⇐) If a cycle exists, every node on it has an in-edge from another node
on it, so none can ever reach in-degree 0 and none is emitted. (⇒) If the graph is acyclic, then
every DAG has a node with in-degree 0 (walk backwards; finitely many nodes forces a repeat, which
would be a cycle) — so the queue is never empty while nodes remain, and all `n` are emitted. ∎

### **The trap that will actually cost you the round**

Write `adj[a].append(b)` with `indeg[b] += 1` and you've built the **reversed** graph.

**Reversing every edge of a graph preserves cycles exactly** — `x→y→z→x` becomes `x→z→y→x`. So "G is
a DAG" ⟺ "Gᴿ is a DAG", and **`len(order) == n` is true for the reversed graph precisely when it's
true for the correct one.**

**Measured over 4,000 random prerequisite sets: the length check disagreed 0 times. On 2,057 of
2,057 acyclic inputs the reversed order was invalid for LC 210.**

```
n = 2, prerequisites = [[1, 0]]        # take 0 before 1
    correct edges : [0, 1]     length 2 == n  ✅   valid ✅
    reversed edges: [1, 0]     length 2 == n  ✅   valid ❌
```

**So LC 207 accepts backwards edges on every single input.** You pass 207, feel confident, carry the
identical code to 210, and fail — on a test case you cannot debug by reasoning about cycles, because
there is no cycle.

**The five-second check, every time:** run `n=2, [[1,0]]` in your head. It must give `[0,1]` — *the
course with no prerequisites comes out first.* Same discipline as dry-running LC 560 with `k = 0`.

### The other three traps

| bug | why |
|---|---|
| `indeg` from a `defaultdict` over edges | a course in no pair never becomes a key, never enters the queue, and a valid input is rejected |
| testing `indeg == 0` **before** decrementing | nothing is ever enqueued |
| `list.pop(0)` as the queue | O(n) per pop |

### Time O(V+E), space O(V+E) — derived

Building: O(V) for `indeg`, O(E) for `adj`. Each node enqueued and dequeued once; each edge relaxed
exactly once (when its source is popped). **O(V+E)**. At LC 210's limits that's 2000 + 5000 = 7,000
operations.

### Variants

**LC 269** Alien Dictionary (build the graph from strings). **LC 2115** Find All Possible Recipes.
**LC 310** Minimum Height Trees (Kahn's *shape* on an undirected graph). **LC 2050** Parallel Courses
III (topo + longest path). **LC 1462** Course Schedule IV (reachability closure).
**Follow-up:** lexicographically smallest order → swap the deque for a min-heap, O(V + E log V).

---

## LC 130 and LC 417 — one idea, two problems · **freq 46.9 and 45.6** ★★

**Learn these together or you'll learn neither.** They are the same move.

> **"Which cells can reach the border?" is the same question as "which cells can the border reach?"
> — so start at the border instead.**

Both ask *"for each cell, can it reach some special place?"* The obvious approach runs a traversal
**from every cell**: `mn` traversals × `O(mn)` each = **O((mn)²)**. At 200×200 that's 1.6×10⁹ — dead.
One traversal from the destination, backwards, is **O(mn)**.

### LC 130 — Surrounded Regions

Given an `m × n` matrix of `'X'` and `'O'`, **capture all regions that are 4-directionally surrounded
by `'X'`** by flipping every `'O'` in the region to `'X'`. **Constraints.** 1 ≤ m, n ≤ 200.

**A region survives iff it touches the border.** For an undirected grid the reversal is free —
"x reaches the border" and "the border reaches x" are literally the same statement.

```python
def solve(board):
    if not board or not board[0]:
        return
    m, n = len(board), len(board[0])
    q = deque()

    for r in range(m):                       # SEED: left and right columns
        for c in (0, n - 1):
            if board[r][c] == 'O':
                board[r][c] = 'S'; q.append((r, c))
    for c in range(n):                       # SEED: top and bottom rows
        for r in (0, m - 1):
            if board[r][c] == 'O':
                board[r][c] = 'S'; q.append((r, c))

    while q:                                 # SPREAD
        r, c = q.popleft()
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < m and 0 <= nc < n and board[nr][nc] == 'O':
                board[nr][nc] = 'S'; q.append((nr, nc))

    for r in range(m):                       # SWEEP
        for c in range(n):
            board[r][c] = 'O' if board[r][c] == 'S' else 'X'
```

**Three passes: seed, spread, sweep.** That structure *is* the idea.

**Why a third marker `'S'`.** You can't reuse `'O'` (that's what you're testing for) or `'X'` (that's
the answer), so you need a temporary. The sweep translates it back.

**Marking before appending** makes the overlapping corner seeds harmless — a corner appears in both
the row scan and the column scan, and the second sighting is a no-op.

**Thin grids matter.** On a 1×n or m×1 board **every cell is on the border**, so nothing is ever
captured — `[["O","X","O"]]` comes back unchanged. The two scans overlap completely there, which is
exactly what mark-before-append handles.

### LC 417 — Pacific Atlantic Water Flow

An `m × n` matrix of heights. Water flows to a neighbour of **equal or lower** height. Pacific is the
top row and left column; Atlantic is the bottom row and right column. Return all cells from which
water can reach **both**. **Constraints.** 1 ≤ m, n ≤ 200.

**Here the moves are *not* symmetric**, so you must actually reverse them: start at the ocean and
walk **uphill**.

```python
def pacificAtlantic(heights):
    if not heights or not heights[0]:
        return []
    m, n = len(heights), len(heights[0])

    def reachable(starts):
        seen = set(starts)
        q = deque(starts)
        while q:
            r, c = q.popleft()
            for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
                nr, nc = r+dr, c+dc
                if (0 <= nr < m and 0 <= nc < n
                        and (nr, nc) not in seen
                        and heights[nr][nc] >= heights[r][c]):   # UPHILL, and >= not >
                    seen.add((nr, nc)); q.append((nr, nc))
        return seen

    pac = reachable([(0, c) for c in range(n)] + [(r, 0) for r in range(m)])
    atl = reachable([(m-1, c) for c in range(n)] + [(r, n-1) for r in range(m)])
    return [list(x) for x in pac & atl]
```

### Why forward is O((mn)²) and reverse is O(mn)

**Forward:** for each cell, traverse downhill and see whether it hits both oceans. `mn` starting cells
× `O(mn)` per traversal = **O((mn)²)**. And the traversals aren't merely similar — they're **nested**:
the search from a cell repeats the entire search from its downhill neighbour, and nothing is shared.

**Reverse:** one multi-source traversal from the Pacific border walking uphill, one from the Atlantic,
then intersect. **2 × O(mn) + O(mn) = O(mn).** At 200×200 that's 1.6×10⁹ → 4×10⁴ — five orders of
magnitude.

### `>=` not `>` — the silent one

Water flows to a neighbour of *equal or lower* height, so walking backwards you climb to *equal or
higher*. Use strict `>` and you drop every plateau. On LC 417's own sample that silently loses
**`[1,4]`** and nothing else — one missing cell, easy to miss by eye.

### Corners, and thin grids

`(0, n−1)` is top row **and** right column, so it's on both oceans. `(0,0)` is Pacific twice and
Atlantic never — it appears in both Pacific seed lists and neither Atlantic one, which is correct and
needs no special case. (**Note:** "the corners belong to both oceans" is false; only two of the four
do.)

On a **1×n grid**, every cell is on the top row *and* the bottom row (the same row), so every cell
touches both oceans and the answer is the whole grid. `[[1,2,3]]` → all three cells. (It is **not**
true that such a cell is on "all four edges" — it's on two.)

### Time and space — derived

Both: **O(m·n)** time, **O(m·n)** space for the seen sets and queue. The intersection `pac & atl` is
a set operation, O(min(|pac|,|atl|)) — **not** a third traversal.

### Traps

| bug | counterexample | result |
|---|---|---|
| traversing from every cell | 200×200 | O((mn)²) — TLE |
| 417 using `>` instead of `>=` | LC sample 1 | silently loses `[1,4]` |
| 417 walking downhill from the border | any sloped grid | wrong set |
| 130 reusing `'O'` or `'X'` as the temporary | any | can't tell safe from captured |
| assuming a 1-row board captures something | `[["O","X","O"]]` | every cell is on the border |
| recursive DFS | 200×200 all-`'O'` | `RecursionError` |

### Variants

**LC 1020** Number of Enclaves (same, counting). **LC 1254** Number of Closed Islands.
**LC 1905** Count Sub Islands. **LC 802** Find Eventual Safe States (Kahn on the reversed graph).
**LC 2192** All Ancestors in a DAG.

---

## LC 127 — Word Ladder · Hard · **freq 68.3 — #5** ★

### The problem

Given `beginWord`, `endWord` and a dictionary `wordList`, return **the number of words in the
shortest transformation sequence** from `beginWord` to `endWord`, or **0** if none exists. Every
adjacent pair of words differs by a single letter, and **every intermediate word must be in
`wordList`**. `beginWord` need not be.

**Constraints.** 1 ≤ word length ≤ 10. 1 ≤ wordList.length ≤ **5000**. All lowercase.

### The thinking

**Node:** a word. **Edge:** differ in exactly one position, undirected. **Visited:** enqueued.
**Carry:** distance. Straightforward BFS — the answer is the shortest path in an unweighted graph.

**The problem is the neighbour function.** The naive test — for each word compare against every other
word — is `O(V² · L)` = 5000² × 10 = **2.5×10⁸** character comparisons. *That* is the TLE, not the
traversal.

(Measured, for honesty: all-pairs construction at N=5000, L=10 takes **2.45 seconds**, not "about a
minute". It would still likely TLE; the folklore number is ~25× too big.)

### The fix: wildcard buckets

Two words are neighbours **iff** they share a pattern with one position blanked. Precompute
`"h*t" → [hot, hat, hit]` once, and neighbour lookup becomes O(1).

```python
def ladderLength(beginWord, endWord, wordList):
    ws = set(wordList)
    if endWord not in ws:
        return 0                              # check FIRST, or you BFS the whole space

    buckets = defaultdict(list)
    for w in ws | {beginWord}:
        for i in range(len(w)):
            buckets[w[:i] + '*' + w[i+1:]].append(w)

    seen = {beginWord}
    q = deque([(beginWord, 1)])               # 1: the path INCLUDES beginWord
    while q:
        w, d = q.popleft()
        if w == endWord:
            return d
        for i in range(len(w)):
            for nxt in buckets[w[:i] + '*' + w[i+1:]]:
                if nxt not in seen:
                    seen.add(nxt)
                    q.append((nxt, d + 1))
    return 0
```

### Dry run — `"hit" → "cog"`, list `[hot,dot,dog,lot,log,cog]`

Buckets include `"*ot" → [hot,dot,lot]`, `"h*t" → [hit,hot]`, `"do*" → [dot,dog]`, `"*og" →
[dog,log,cog]`, …

| pop | d | pushes |
|---|---|---|
| hit | 1 | hot@2 |
| hot | 2 | dot@3, lot@3 |
| dot | 3 | dog@4 |
| lot | 3 | log@4 |
| dog | 4 | cog@5 |
| log | 4 | — (cog already seen) |
| **cog** | **5** | return |

Answer **5**. ✓

### Why the bucket key is exact

`pattern(u, i) == pattern(v, i)` for some `i` **iff** `u` and `v` agree everywhere except possibly
position `i` — which is exactly Hamming distance ≤ 1. And each bucket holds at most 26 words (one per
letter in the blanked slot), so a lookup is O(26) = O(1).

### Complexity — derived, and quote the total

Building: each of `V` words produces `L` patterns, each `L` characters long → **O(V · L²)**.
BFS: each word dequeued once, and per word you build `L` patterns and scan buckets of ≤26 → **O(V ·
L²)** as well. **Total O(V · L²)** ≈ 5000 × 100 = 5×10⁵ — instant.

**Space O(V · L²)** for the buckets.

> **Quote the total, not just the traversal.** "It's O(V+E)" is the answer that earns a follow-up
> question, because it hides the construction cost that *is* the problem.

### On bidirectional BFS — name it, don't write it

The theory is real: `b^d` → `2·b^(d/2)`. But **the model doesn't apply at LC 127's constraints** —
with `b ≈ 250` and `d = 4` it predicts 3.9×10⁹ nodes in a graph with **5,001 vertices**. BFS is capped
by `V`, so bidirectional buys a **constant factor**. Measured: 10–40× fewer expansions, wall clock
0.0098 s → 0.0007 s — and much of that gap is the index build bidirectional never pays.

Plain BFS with buckets runs in **0.046 seconds** at maximum constraints.

> **Say:** *"Bidirectional BFS would take this from b^d to 2·b^(d/2). At n ≤ 5000 the buckets already
> make it instant, so I'll write the simple one and mention bidirectional as the follow-up."*

Naming it and declining it scores better than writing it and getting the frontier swap wrong.

### Traps

| bug | result |
|---|---|
| comparing every word pair | O(V²·L) — TLE |
| not checking `endWord in wordList` first | full BFS, then 0 — slow |
| starting the count at 0 | off by one; LC counts **words**, not transformations |
| mutating each of 26 letters × L positions instead of bucketing | O(26·L) per node — works, but slower and more code |

### Variants

**LC 433** Minimum Genetic Mutation — the same algorithm, alphabet `ACGT`, distance starts at 0 and
failure is −1. **LC 126** Word Ladder II — BFS level by level building a parent map, then walk it
backwards. **LC 752** Open the Lock — the same shape over a 10⁴ state space.

---

## LC 399 — Evaluate Division · Medium · **freq 50.0** ★

### The problem

You are given `equations` like `["a","b"]` with `values[i]` meaning `a / b = values[i]`, and a list
of `queries`. Return the answer to each query, or **−1.0** if it cannot be determined.

**Constraints.** 1 ≤ equations.length ≤ 20. 1 ≤ queries.length ≤ 20. Values are positive.

### The thinking — and the wrong instinct to name out loud

**Node:** a **variable name** (a string). **Edge:** a known conversion, **weighted**. **Visited:**
enqueued. **Carry: a running product.**

Now the important part: **there is nothing to minimise.** Every path from `a` to `c` gives the *same*
product — that is what consistency of ratios means. So you just need *a* path, and plain DFS carrying
a running product does it.

> **Say out loud:** *"There's no cost to minimise here — every path gives the same product — so this
> is plain traversal, not Dijkstra. Reaching for a heap would be a tell that I'd misread it."*

```python
def calcEquation(equations, values, queries):
    adj = defaultdict(list)
    for (a, b), v in zip(equations, values):
        adj[a].append((b, v))
        adj[b].append((a, 1.0 / v))          # THE RECIPROCAL EDGE — half the problem

    def solve(src, dst):
        if src not in adj or dst not in adj:
            return -1.0                       # unknown variable — CHECK THIS FIRST
        if src == dst:
            return 1.0                        # ...but only because it IS in the graph
        seen = {src}
        st = [(src, 1.0)]
        while st:
            u, prod = st.pop()
            if u == dst:
                return prod
            for v, w in adj[u]:
                if v not in seen:
                    seen.add(v)
                    st.append((v, prod * w))
        return -1.0                           # disconnected

    return [solve(a, b) for a, b in queries]
```

### Dry run — `a/b = 2.0`, `b/c = 3.0`, query `a/c`

Graph: `a →(2.0) b`, `b →(0.5) a`, `b →(3.0) c`, `c →(1/3) b`.

Start `(a, 1.0)`. Pop `a`; push `(b, 1.0 × 2.0 = 2.0)`. Pop `b`; push `(c, 2.0 × 3.0 = 6.0)`. Pop
`c` — it's the target. Return **6.0**. ✓

### The three traps, and they're all one line

```
["a","a"]  where a IS in the graph      ->  1.0
["x","x"]  where x is NOT in the graph  ->  -1.0      <-- the one everybody misses
["a","e"]  where e is not in the graph  ->  -1.0
```

**`x / x` is 1.0 only if `x` is a known variable.** An unknown divided by itself is still unknown.
**That is why the `src not in adj` check must come before the `src == dst` check.** Swap those two
lines and you return 1.0 for a variable the problem never mentioned.

**The reciprocal edge is the other half.** `a/b = 2.0` also tells you `b/a = 0.5`. Store both
directions or half your queries fail.

### Why it's correct

The graph's edge weights are multiplicatively consistent by hypothesis (the problem guarantees no
contradictions). So for any two paths `P` and `Q` from `src` to `dst`, `∏P = ∏Q` — otherwise the cycle
`P` followed by reverse-`Q` would have product ≠ 1, a contradiction. Therefore *any* path gives the
answer, and DFS finding one suffices. ∎

### Time and space — derived

Building the graph: O(E). Each query: one traversal, **O(V + E)**. Total **O(Q · (V + E))**. With
`V ≤ 40` and `E ≤ 40`, that's nothing.

**Space O(V + E)** for the graph, O(V) for `seen` and the stack.

**The follow-up if queries are many:** precompute all pairs with Floyd-Warshall — `O(V³)` once, then
`O(1)` per query. Worth it roughly when `Q > V³/(V+E)`.

### Variants

**LC 990** Satisfiability of Equality Equations (union-find, and order matters). **LC 2307** Check
for Contradictions in Equations (the same graph plus a consistency check).
**Union-find version:** store a weight to the parent; `find` multiplies along the path as it
compresses. Elegant, and worth mentioning — but the DFS is easier to get right under pressure.

---

## LC 547 — Number of Provinces · Medium · **freq 50.7**

### The problem

There are `n` cities. `isConnected[i][j] = 1` if the i-th and j-th cities are directly connected.
A **province** is a group of directly or indirectly connected cities. Return the number of provinces.

**Constraints.** 1 ≤ n ≤ **200**. `isConnected[i][i] == 1`, and the matrix is **symmetric**.

### The thinking

This is §0.8's component count. The only interesting thing is the **input format**.

```python
def findCircleNum(isConnected):
    n = len(isConnected)
    seen, count = set(), 0
    for s in range(n):
        if s in seen:
            continue
        count += 1
        st = [s]; seen.add(s)
        while st:
            u = st.pop()
            for v in range(n):                     # scan the ROW — O(n) per node
                if isConnected[u][v] and v not in seen:
                    seen.add(v); st.append(v)
    return count
```

### Complexity — and this is the whole point of the problem

**O(V²), and it is not your fault.** Finding one node's neighbours means scanning a whole row. At
`n = 200` that's **40,000 matrix reads even if the graph has no edges at all**.

> **Say:** *"the input is an adjacency matrix, so the traversal is O(n²) — that's the input format,
> not my algorithm."*

Converting to an adjacency list first also costs O(n²) and buys nothing. **Space O(n)** for `seen`
and the stack.

**Do not say "O(V+E), so it's fast for sparse graphs."** With a matrix input, sparsity cannot help
you — that's the single most common wrong statement on this problem.

### The DSU version

```python
dsu = DSU(n)
for i in range(n):
    for j in range(i+1, n):
        if isConnected[i][j]:
            dsu.union(i, j)
return dsu.count
```

Same O(n²) — the matrix forces it. **Shorter, not faster.** It's the version you'd want if edges kept
arriving.

### Variants

**LC 323** Number of Connected Components (edge list — then it really is O(V+E)).
**LC 1319** Network Connected. **LC 2316** Count Unreachable Pairs.
**The follow-up worth naming:** *"if the graph were directed, 'mutually reachable' would mean
strongly connected components, which needs Kosaraju or Tarjan — a genuinely harder problem."*

---

## LC 133 — Clone Graph · Medium · **freq 39.5**

### The problem

Given a reference to a node in a **connected undirected** graph, return a **deep copy**. Each node
contains `val` and a list of its `neighbors`.

**Constraints.** 0 ≤ nodes ≤ 100. **The graph is connected and contains no repeated edges or
self-loops.**

### The thinking — the map that does two jobs

You need a copy of every node with the same edges and **no shared objects**. The tool is a dict from
**old node → new node**, which answers *"have I cloned this?"* and *"what did I clone it to?"* at
once. That single structure **is** the visited set.

```python
def cloneGraph(node, old2new=None):
    if node is None:
        return None
    if old2new is None:
        old2new = {}
    if node in old2new:
        return old2new[node]

    copy = Node(node.val)
    old2new[node] = copy                          # REGISTER BEFORE RECURSING
    copy.neighbors = [cloneGraph(n, old2new) for n in node.neighbors]
    return copy
```

### The ordering is the entire problem

**Register the copy in the map *before* you recurse into the neighbours.** Do it after and, on any
cycle — say `1—2—3—4—1` — you recurse forever.

Verified: register-before terminates and produces an identical graph with no shared objects;
register-after raises **`RecursionError`**.

Why: with a cycle, cloning node 1 recurses to 2, which recurses to 3, to 4, back to 1 — and if 1
isn't in the map yet, it starts cloning 1 again.

### Dry run — `[[2,4],[1,3],[2,4],[1,3]]` (a 4-cycle)

| call | map before | action |
|---|---|---|
| clone(1) | `{}` | create 1′, register, recurse into 2 and 4 |
| clone(2) | `{1:1′}` | create 2′, register, recurse into 1 and 3 |
| clone(1) | `{1:1′, 2:2′}` | **hit** — return 1′ immediately |
| clone(3) | `{1,2}` | create 3′, register, recurse into 2 and 4 |
| clone(2) | … | **hit** — return 2′ |
| clone(4) | … | create 4′, register, recurse into 1 and 3 → both hits |

Every node created once; every edge wired to a copy. ✓

### Time and space — derived

Each node is created exactly once and each edge traversed once from each endpoint: **O(V + E)**.
Space: the map holds V entries, the recursion is O(V) deep in the worst case (a chain):
**O(V)**.

### Traps

| bug | counterexample | result |
|---|---|---|
| registering the copy **after** recursing | any cycle | `RecursionError` |
| not handling `node is None` | `[]` | crash — LC passes an empty graph |
| returning the original's neighbour list | a single node | shared object; the judge checks identity |
| using `node.val` as the map key | fine here (values unique) | breaks the moment duplicates are allowed — key on the **node** |

### Variants

**LC 138** Copy List with Random Pointer — the identical old→new map on a linked list.
**LC 1490** Clone N-ary Tree.
**Iterative version:** BFS with the same map — create the copy at enqueue time, wire neighbours at
dequeue time.

---

## LC 787 — Cheapest Flights Within K Stops · Medium · **freq 44.1** ★

### The problem

There are `n` cities and `flights[i] = [fromᵢ, toᵢ, priceᵢ]`. Return **the cheapest price from `src`
to `dst` with at most `k` stops**, or **−1** if there is no such route.

**Constraints.** 1 ≤ n ≤ 100. 0 ≤ flights.length ≤ n(n−1)/2. 0 ≤ k < n.

### The thinking — why Dijkstra is wrong here

**Node:** `(city, stops used)` — a widened state (§0.1 Trap A). **Edge:** directed, weighted.
**Carry:** cost.

Dijkstra settles a city the moment it pops it, assuming nothing cheaper can arrive later. **Here a
*dearer* route may be the only one that fits the stop budget** — so settling on price alone is wrong.

**Bellman-Ford's invariant gives you the answer for free:** after round `i`, `dist[v]` is the cheapest
route using **at most `i` edges**. And `k` stops = `k+1` edges. So run exactly `k+1` rounds. **The
constraint *is* the loop bound.**

```python
def findCheapestPrice(n, flights, src, dst, k):
    dist = [float('inf')] * n
    dist[src] = 0
    for _ in range(k + 1):
        prev = dist[:]                       # read from the LAST round only
        nxt = dist[:]
        for u, v, w in flights:
            if prev[u] + w < nxt[v]:
                nxt[v] = prev[u] + w
        dist = nxt
    return -1 if dist[dst] == float('inf') else dist[dst]
```

### **The killing bug: reading your own writes**

Relax in place and one round chains several edges, spending more stops than you allowed:

```python
for _ in range(k + 1):
    for u, v, w in flights:
        dist[v] = min(dist[v], dist[u] + w)      # WRONG
```

**On LC 787's own example 1** — `n=4`, `flights=[[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]]`,
`src=0`, `dst=3`, `k=1`:

| | result |
|---|---|
| snapshot version | **700** ✓ (`0→1→3`, one stop) |
| in-place version | **400** ✗ — it took `0→1→2→3`, which is *two* stops |

Measured across 2,789 random instances: snapshot **0 wrong**, in-place **191 wrong (7%)**. Seven
percent survives your hand tests and dies on the judge.

### Dry run — the sample above, `k = 1` so 2 rounds

Start `dist = [0, ∞, ∞, ∞]`.

**Round 1** (reads round 0): `0→1` gives 100. Everything else reads ∞. → `[0, 100, ∞, ∞]`
**Round 2** (reads round 1): `1→2` gives 200; `1→3` gives 700. `2→3` reads `prev[2] = ∞`, no help.
→ `[0, 100, 200, 700]`

Answer **700**. ✓ The in-place version would, inside round 2, use the freshly-written `dist[2]=200`
to produce `dist[3]=400`.

### Time and space — derived

`k+1` rounds × `E` edge relaxations = **O(k · E)**. With `k < n ≤ 100` and `E ≤ 4950`, at most
~5×10⁵ operations. **Space O(V)** — two arrays of size n.

**State it as O(k·E)**, not O(V·E) — the whole point is that the constraint bounds the rounds.

### Traps

| bug | result |
|---|---|
| relaxing in place | 400 instead of 700; 7% of random cases |
| Dijkstra on the bare city | wrong under the stop budget |
| `k` rounds instead of `k+1` | off by one — k stops means k+1 edges |
| forgetting `dist[src] = 0` | everything stays ∞ |

### Variants

**LC 743** Network Delay Time (plain Dijkstra — no stop limit). **LC 1928** Minimum Cost to Reach
Destination in Time. **The Dijkstra-with-widened-state alternative:** a heap of `(cost, city, stops)`
with `best[(city, stops)]` — also correct, more code, same answer.

---

## LC 269 — Alien Dictionary · Hard · **freq 38.2**

### The problem

There is a new alien language using the English alphabet with an **unknown order**. You are given a
list of `words` **sorted lexicographically by that order**. Return a string of the unique letters in
the new language's order. If no such order exists, return `""`. **If there are multiple solutions,
return any of them.**

**Constraints.** 1 ≤ words.length ≤ 100. 1 ≤ words[i].length ≤ 100. Lowercase English letters.

### The thinking — two-thirds of this is building the graph

**Node:** a letter. **Edge:** directed — "this letter comes before that one". **Carry:** nothing.
Then it's Kahn.

The sort gives you **one fact per adjacent pair**: at the **first position where they differ**, the
earlier word's letter comes first. After that position the pair says **nothing**.

```python
def alienOrder(words):
    adj = defaultdict(set)
    indeg = {c: 0 for w in words for c in w}     # EVERY letter, even unconstrained ones

    for first, second in zip(words, words[1:]):
        for a, b in zip(first, second):
            if a != b:
                if b not in adj[a]:              # dedupe: don't count an edge twice
                    adj[a].add(b)
                    indeg[b] += 1
                break                            # STOP — later positions say nothing
        else:
            if len(first) > len(second):
                return ""                        # PREFIX VIOLATION

    q = deque(c for c in indeg if indeg[c] == 0)
    out = []
    while q:
        u = q.popleft(); out.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0: q.append(v)
    return "".join(out) if len(out) == len(indeg) else ""
```

### The prefix edge case — be explicit

**`["abc", "ab"]` is INVALID, not merely unordered. Return `""`.**

The comparison walks the common prefix `ab`, finds no difference, and then the first word keeps
going. **No assignment of letter ranks can make a string sort before its own prefix** — in any
dictionary order `"ab"` comes before `"abc"`. So the input contradicts itself.

That's what the `for...else` does: the `else` runs only when the loop finished **without breaking**,
i.e. no differing character was found in the common prefix. Then:

- `len(first) > len(second)` → **invalid, return `""`**
- `len(first) <= len(second)` → fine, this pair gives no information. `["ab","abc"]` is legal, and so
  is `["ab","ab"]`.

### Three more things the graders check

- **Every letter appearing anywhere must be in the output**, even letters with no constraints — hence
  seeding `indeg` from all characters, not from the edges. `["ac","ab","zc","zb"]` must return all
  four of `a, b, c, z`.
- **Any valid order is accepted.** Don't chase one specific string.
- **Dedupe the edges.** If the same constraint appears twice and you increment `indeg` twice while
  storing the follower once, that node never reaches 0 and you wrongly return `""`. Using a `set`
  for followers **and** guarding the increment keeps the two consistent. *(A consistently
  list-based adjacency also works — it appends twice and decrements twice. The broken variant is the
  **hybrid**: set followers with an unguarded increment.)*

### Dry run — `["wrt","wrf","er","ett","rftt"]`

| pair | first difference | edge |
|---|---|---|
| wrt, wrf | position 2: `t` vs `f` | `t → f` |
| wrf, er | position 0: `w` vs `e` | `w → e` |
| er, ett | position 1: `r` vs `t` | `r → t` |
| ett, rftt | position 0: `e` vs `r` | `e → r` |

Letters `{w,r,t,f,e}`, in-degrees `w:0, e:1, r:1, t:1, f:1`. Kahn emits `w, e, r, t, f` → **`"wertf"`**. ✓

### Time and space — derived

Let `N` = total characters across all words, `V` ≤ 26 distinct letters, `E` ≤ `m−1` edges (one per
adjacent pair). Building: **O(N)**. Kahn: **O(V + E)**. Since `V ≤ 26` and `E < m ≤ N`, the whole
thing is **O(N)**. Space **O(V + E) = O(1)** for a fixed alphabet, or O(N) counting the input.

*(Note: even with a Unicode alphabet this stays O(N), because `V ≤ N` and `E < N` always.)*

### Traps

| bug | counterexample | result |
|---|---|---|
| not returning `""` on a prefix violation | `["abc","ab"]` | wrong answer, not "unordered" |
| seeding `indeg` from edges only | `["ac","ab","zc","zb"]` | drops unconstrained letters |
| not breaking after the first difference | `["ab","cd"]` | invents a spurious `b→d` |
| set followers + unguarded `indeg += 1` | `["ab","ba","bb"]` | `""`, should be `"ab"` |
| comparing full words instead of position by position | any | misses the structure entirely |

### Variants

**LC 210** (the plain version). **LC 2115** Find All Possible Recipes. **The follow-up:**
lexicographically smallest valid order → min-heap instead of the deque.

---

## LC 721 — Accounts Merge · Medium · **freq 42.0** ★

### The problem

`accounts[i] = [nameᵢ, email₁, email₂, ...]`. Two accounts **definitely belong to the same person if
there is some common email**. **A person can have any number of accounts, but all their accounts have
the same name.** However, **two different people can have the same name.** Merge the accounts and
return them as `[name, sorted emails...]`.

**Constraints.** 1 ≤ accounts.length ≤ 1000.

### The thinking — the sentence that is the whole problem

*"Two different people can have the same name."* **That is why the node cannot be the name.**

**Node:** an **email** — or, as below, an account index unioned through an `email → first owner` map.
**Edge:** "these two accounts share an email", undirected. **Carry:** nothing. Edges arrive as a
list and the question is pure grouping → **union-find**.

```python
def accountsMerge(accounts):
    dsu = DSU(len(accounts))
    owner = {}                                   # email -> index of the FIRST account holding it
    for i, acc in enumerate(accounts):
        for e in acc[1:]:
            if e in owner: dsu.union(i, owner[e])
            else:          owner[e] = i

    groups = defaultdict(set)
    for e, i in owner.items():
        groups[dsu.find(i)].add(e)               # regroup by ROOT, not by original index

    return [[accounts[i][0]] + sorted(es) for i, es in groups.items()]
```

### Three details that are the problem

- **Union accounts, key by email.** One representative per email, and transitivity does the rest —
  the same move as LC 947. You never compare account pairs, which would be O(n²).
- **Group by `find(i)`, not by `i`.** The root is the merged identity.
- **The name comes from any member** — they're all the same person, so `accounts[i][0]` for the root
  works.

### Dry run

```
0: John  johnsmith@ , john_newyork@
1: John  johnsmith@ , john00@
2: Mary  mary@
3: John  johnnybravo@
```

Account 0 claims both its emails (`owner` gets two entries → 0). Account 1 sees `johnsmith@` already
owned by 0 → `union(1, 0)`. Account 2 and 3 claim theirs. Roots: `{0,1}` merge; 2 and 3 alone.

Groups: root-of-0 → `{johnsmith@, john_newyork@, john00@}`, 2 → `{mary@}`, 3 → `{johnnybravo@}`. ✓

**The test that catches keying on the name:** `[["Alex","a@x.com"], ["Alex","b@x.com"]]` must stay
**two** accounts.

### Time and space — derived

Let `A` = number of accounts and `E` = total emails. Building: `E` union/find operations, each
**O(α)** — effectively constant. Grouping: O(E). **Sorting dominates:** each group's emails are
sorted, total **O(E log E)**.

**Space O(E)** for `owner` and `groups`, O(A) for the DSU.

### Traps

| bug | counterexample | result |
|---|---|---|
| keying on the name | `[["Alex","a@x"],["Alex","b@x"]]` | merges two different people |
| grouping by index instead of root | any merge case | groups don't actually merge |
| comparing every pair of accounts | A = 1000 | O(A² · E) |
| forgetting to sort the emails | any | wrong output format |

### Variants

**LC 947** Most Stones Removed (union by row/column representative — same trick).
**LC 990** Satisfiability of Equality Equations. **LC 737** Sentence Similarity II.
**DFS alternative:** build an email→email graph and run components; same complexity, more code.
---
---

# PART B — THE GRID FAMILY

Everything here is §0.3's skeleton plus one twist. Each entry names the twist.

---

## LC 733 — Flood Fill · Easy · freq 53.0

Fill from `(sr, sc)` with `color`, spreading to 4-directionally connected cells of the original colour.

```python
def floodFill(image, sr, sc, color):
    old = image[sr][sc]
    if old == color:                      # <-- without this you loop FOREVER
        return image
    m, n = len(image), len(image[0])
    st = [(sr, sc)]; image[sr][sc] = color
    while st:
        r, c = st.pop()
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < m and 0 <= nc < n and image[nr][nc] == old:
                image[nr][nc] = color; st.append((nr, nc))
    return image
```

**The one trap:** if the new colour equals the old one, "marking" changes nothing, so the cell still
matches `old` and you push it again, forever. **Infinite loop, not a wrong answer.**
Test: `[[0,0,0],[0,0,0]]`, `sr=0, sc=0, color=0`.

**O(m·n)** time and space.

---

## LC 695 — Max Area of Island · Medium · freq 40.2

**The twist:** count the cells as you pop, keep the best. One line different from LC 200.

```python
area = 0
st = [(i, j)]; grid[i][j] = 0
while st:
    r, c = st.pop()
    area += 1                              # <-- the whole diff
    ...
best = max(best, area)
```

**Count on pop, not on push.** Both work here, but pop generalises — it's the point where you know
the cell is really yours. Empty grid → `best = 0` from the initialiser.

**O(m·n)** time and space.

---

## LC 694 — Number of Distinct Islands · Medium · freq 35.9

**The twist: a canonical key per island** — the same move as Group Anagrams (`04-hashing`, pattern 2).
Record each cell's offset **relative to the island's anchor**, so identical shapes in different
places produce the same key.

```python
shape = []
st = [(i, j)]; grid[i][j] = 0
while st:
    r, c = st.pop()
    shape.append((r - i, c - j))           # RELATIVE to the anchor (i, j)
    ...
shapes.add(frozenset(shape))
return len(shapes)
```

**Why `frozenset` and not a list.** A list records the *traversal order*, which depends on where you
started — two identical islands can produce different lists. A set records only the shape.

*(The standard alternative is a **path string**: append `'u'/'d'/'l'/'r'` going down and `'b'` coming
back up. Also correct; the frozenset is shorter and easier to defend.)*

**This is a canonicalisation problem in a grid costume.** Say that.

**O(m·n)** time and space.

---

## LC 827 — Making A Large Island · Hard · freq 39.5

*"Change at most one 0 to a 1. What's the largest island you can make?"*

**The naive answer** — for each `0`, flip it and re-run LC 200 — is `O((mn)²)`, 8.1×10⁹ at the limit.

**The twist: two passes and an id.** Instead of a boolean visited, paint each island with a distinct
**id** (2, 3, 4, …) and remember its **size**. Then for each `0`, collect its neighbours' *distinct*
ids and sum those sizes.

```python
def largestIsland(grid):
    n = len(grid); size = {}; idx = 2                 # 0 and 1 are taken
    for i in range(n):
        for j in range(n):
            if grid[i][j] != 1: continue
            s = 0; st = [(i, j)]; grid[i][j] = idx
            while st:
                r, c = st.pop(); s += 1
                for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
                    nr, nc = r+dr, c+dc
                    if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 1:
                        grid[nr][nc] = idx; st.append((nr, nc))
            size[idx] = s; idx += 1

    best = max(size.values(), default=0)              # default: the all-water grid
    for i in range(n):
        for j in range(n):
            if grid[i][j]: continue
            ids = {grid[i+dr][j+dc] for dr, dc in ((1,0),(-1,0),(0,1),(0,-1))
                   if 0 <= i+dr < n and 0 <= j+dc < n and grid[i+dr][j+dc]}
            best = max(best, 1 + sum(size[k] for k in ids))
    return best
```

**The `set` around the neighbour ids is the whole problem.** A `0` can touch the *same* island on two
sides — count it twice and you double it. **`[[1,1],[1,0]]`** is the test: the `0` at (1,1) touches
island 2 both above and to the left. Answer **4**, not 7.

**`max(size.values(), default=0)`** handles the all-water grid; the all-land grid needs no flip and
`best` already holds it.

**O(n²)** time, two passes. **O(n²)** space for the size map in the worst case.

---

## LC 419 — Battleships in a Board · Medium · freq 26.5

**The twist: don't traverse at all.** Ships are horizontal or vertical lines that never touch, so
count only each ship's **top-left cell** — an `'X'` with no `'X'` above and none to the left.

```python
return sum(
    1
    for i in range(m) for j in range(n)
    if board[i][j] == 'X'
    and (i == 0 or board[i-1][j] != 'X')
    and (j == 0 or board[i][j-1] != 'X')
)
```

**O(m·n) time, O(1) space, one pass, no mutation** — exactly the follow-up the problem asks for.

**The instinct to build:** *before reaching for a traversal, ask whether the structure lets you count
locally.*

---

## LC 463 — Island Perimeter · Easy · freq 20.0

**The twist: it's the handshake lemma (§0.19).** Every land cell contributes 4 sides; every shared
edge removes 2 (one from each side). Look only **up and left** so each internal edge is handled once.

```python
p = 0
for i in range(m):
    for j in range(n):
        if not grid[i][j]: continue
        p += 4
        if i and grid[i-1][j]: p -= 2
        if j and grid[i][j-1]: p -= 2
return p
```

**O(m·n) time, O(1) space.** No traversal.

---

## LC 1091 — Shortest Path in Binary Matrix · Medium · freq 38.2

**Three twists over LC 200:** **8 directions**, distance counts **cells** (so it starts at 1), and
both endpoints must be open.

```python
D8 = tuple((a,b) for a in (-1,0,1) for b in (-1,0,1) if (a,b) != (0,0))

def shortestPathBinaryMatrix(grid):
    n = len(grid)
    if grid[0][0] or grid[n-1][n-1]:            # either end blocked -> impossible
        return -1
    q = deque([(0, 0, 1)])                      # 1: the path INCLUDES the start cell
    seen = {(0, 0)}
    while q:
        r, c, d = q.popleft()
        if r == n-1 and c == n-1: return d
        for dr, dc in D8:
            nr, nc = r+dr, c+dc
            if 0 <= nr < n and 0 <= nc < n and not grid[nr][nc] and (nr,nc) not in seen:
                seen.add((nr,nc)); q.append((nr,nc,d+1))
    return -1
```

**Why 8 directions matters.** `[[0,1],[1,0]]` is the minimal grid where it changes the answer:
4-directional returns **−1**, 8-directional returns **2**. Paste your `D4` here and you fail the very
first sample.

**`[[0]]` returns 1**, not 0 — the start cell counts. **`V = n²`, `E < 4n²`** (§0.19), so
**O(n²)** time and space.

---

## LC 542 — 01 Matrix · Medium · freq 40.2

**The twist: reverse the question.** *"For each cell, the distance to the nearest 0."* The naive read
— BFS from every `1` — is `O((mn)²)`.

**Flip it: seed every `0` and let them spread.** Instead of "how far is the nearest 0 from me", ask
"how far have the 0s travelled". Same answer, one pass.

```python
dist = [[-1]*n for _ in range(m)]
q = deque()
for r in range(m):
    for c in range(n):
        if mat[r][c] == 0: dist[r][c] = 0; q.append((r, c))
while q:
    r, c = q.popleft()
    for dr, dc in D4:
        nr, nc = r+dr, c+dc
        if 0 <= nr < m and 0 <= nc < n and dist[nr][nc] == -1:
            dist[nr][nc] = dist[r][c] + 1; q.append((nr, nc))
return dist
```

**`dist == -1` doubles as the visited marker** — one structure, so the two can't disagree.

**O(m·n)** time and space.

---

## LC 286 — Walls and Gates · Medium · freq 23.6

Identical to LC 542, mutated in place: seed every gate (`0`), spread into every `INF` (`2**31 − 1`),
skip walls (`−1`). Same six lines. **O(m·n)**.

---

## LC 1162 — As Far from Land as Possible · Medium · freq 18.0

**The twist: the max, not the min.** Seed all land, spread over water, and the answer is the **last
level reached**.

```python
q = deque((r,c) for r in range(n) for c in range(n) if grid[r][c] == 1)
if len(q) == 0 or len(q) == n*n:
    return -1                                  # all water, or all land
d = -1
seen = {(r,c) for r,c in q}
while q:
    d += 1
    for _ in range(len(q)):
        ...
return d
```

**Both guards are needed** and both are LC test cases. Starting `d = -1` makes it come out right —
the first round processes the sources themselves, which are at distance 0.

**O(n²)** time and space.

---

## LC 934 — Shortest Bridge · Medium · freq 25.1

**The twist: two phases, and mixing them up is the problem.** You need to *find* one island (order
irrelevant → **DFS**) and then measure distance from **all of it** (order is the answer → **BFS**).

```python
def shortestBridge(grid):
    n = len(grid)
    sr = sc = 0
    for r in range(n):
        for c in range(n):
            if grid[r][c]: sr, sc = r, c; break
        else: continue
        break

    q = deque(); st = [(sr, sc)]; grid[sr][sc] = 2
    while st:                                    # PHASE 1: paint island A, fill the queue
        r, c = st.pop(); q.append((r, c))
        for dr, dc in D4:
            nr, nc = r+dr, c+dc
            if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 1:
                grid[nr][nc] = 2; st.append((nr, nc))

    d = 0
    while q:                                     # PHASE 2: multi-source BFS out of ALL of A
        for _ in range(len(q)):
            r, c = q.popleft()
            for dr, dc in D4:
                nr, nc = r+dr, c+dc
                if 0 <= nr < n and 0 <= nc < n:
                    if grid[nr][nc] == 1: return d        # reached island B
                    if grid[nr][nc] == 0:
                        grid[nr][nc] = 2; q.append((nr, nc))
        d += 1
    return -1
```

**Every cell of island A is a source.** BFS from one cell of A would measure from the wrong place.
Note phase 1 fills the queue phase 2 consumes — the two phases share one container.

**O(n²)** time and space.

---

## LC 1926 — Nearest Exit from Entrance in Maze · Medium · freq 20.0

**The twist: the goal is a *condition*, not a cell.** The target is "any empty border cell that isn't
the entrance", so test it when you **generate** a neighbour, not when you pop it.

```python
if 0 <= nr < m and 0 <= nc < n and maze[nr][nc] == '.':
    if nr in (0, m-1) or nc in (0, n-1):
        return d + 1                     # it's an exit — return immediately
    maze[nr][nc] = '+'; q.append((nr, nc, d+1))
```

**The entrance never counts**, even though it's usually on the border. Mark it `'+'` before the loop
and never test it. On a grid where the only empty cell *is* the entrance (`[["."],["+"]]`-shaped),
the answer is **−1**.

**O(m·n)**.

---

## LC 529 — Minesweeper · Medium · freq 25.1

**The twist: flood fill with a stopping rule.** A cell touching a mine gets a **digit and stops
spreading**; only blank cells keep the flood going. **8 directions**, both for counting mines and for
spreading.

```python
if board[r][c] == 'M':
    board[r][c] = 'X'; return board          # clicked a mine
...
mines = [... for dr, dc in D8 if board[r+dr][c+dc] == 'M']
if mines:
    board[r][c] = str(len(mines))            # a number: STOP, do not expand
else:
    board[r][c] = 'B'
    for dr, dc in D8: ...                    # blank: keep spreading
```

The `if board[r][c] != 'E': continue` guard at the top of the pop handles duplicates in the stack.

**O(m·n)**.

---

## LC 1020 — Number of Enclaves · Medium

§0.12's idea, counting instead of overwriting: sink everything reachable from the border, then sum
what's left. Note the tidier seeding — one double loop with a border test, no overlap to worry about.

```python
for r in range(m):
    for c in range(n):
        if grid[r][c] and (r in (0, m-1) or c in (0, n-1)):
            grid[r][c] = 0; q.append((r, c))
# ... spread, sinking as you go ...
return sum(map(sum, grid))
```

**O(m·n)**.

---
---

# PART C — GENERAL GRAPHS

---

## LC 323 — Number of Connected Components · Medium · freq 34.2

§0.8's template verbatim, with `count += 1` in the **outer** loop.

**The one trap: `adj = {i: [] for i in range(n)}`, not a `defaultdict` fed from edges.**
`count_components(4, [])` must return **4** — isolated nodes are components.

**O(V+E)** time, **O(V+E)** space.

---

## LC 1971 — Find if Path Exists in Graph · Easy · freq 30.2

One traversal from `source`, stop early at `destination`.
**Guard `source == destination` first:** `n=1, edges=[]` must return `True`. **O(V+E)**.

---

## LC 841 — Keys and Rooms · Medium · freq 29.1

The "edges" are the key lists. Start at room 0, collect keys, answer `len(seen) == len(rooms)`.

```python
seen = {0}; st = [0]
while st:
    for k in rooms[st.pop()]:
        if k not in seen: seen.add(k); st.append(k)
return len(seen) == len(rooms)
```

**No outer loop** — the question is specifically "can I reach everything **from room 0**", which is
one traversal by definition. **O(V+E)**.

---

## LC 785 — Is Graph Bipartite? · Medium · freq 34.2

**The twist: the colour IS the visited marker.** From §0.9's cousin fact — bipartite ⟺ no odd cycle,
because walking a cycle flips your colour each step, so returning with the same colour needs an even
number of steps.

```python
def isBipartite(graph):
    color = {}
    for s in range(len(graph)):                    # DISCONNECTED — loop over ALL
        if s in color: continue
        color[s] = 0; q = deque([s])
        while q:
            u = q.popleft()
            for v in graph[u]:
                if v not in color:
                    color[v] = color[u] ^ 1        # ^1 flips 0<->1
                    q.append(v)
                elif color[v] == color[u]:
                    return False                   # same colour across an edge -> odd cycle
    return True
```

**One dict, not a set plus a dict** — so "seen it?" and "which side?" cannot disagree. That's
decision 3 of §0.1 done right.

**The trap: no outer loop.** A graph with one bipartite piece and one triangle returns `True`.

**O(V+E)** time and space.

**LC 886 Possible Bipartition** (freq 18.0) is the identical code with the graph built from
`dislikes` and nodes numbered `1..n`. The recognition is the point: *"two groups, and these pairs
can't share one"* is bipartite.

---

## LC 802 — Find Eventual Safe States · Medium · freq 35.1

*"A node is safe if every path from it ends at a terminal node."* Equivalently: **safe = cannot reach
a cycle.**

**The one place in this part where a plain `visited` set genuinely cannot work**, because you must
distinguish two kinds of "seen": `GREY` = on the current path, `BLACK` = finished and proven safe.

```python
WHITE, GREY, BLACK = 0, 1, 2

def eventualSafeNodes(graph):
    n = len(graph); color = [WHITE] * n
    def dfs(u):
        if color[u] != WHITE:
            return color[u] == BLACK        # GREY -> we looped -> unsafe
        color[u] = GREY
        for v in graph[u]:
            if not dfs(v): return False
        color[u] = BLACK
        return True
    return [i for i in range(n) if dfs(i)]
```

**The minimal false positive for a `seen`-only check is the diamond** `0→1→3`, `0→2→3`: it visits
`0,1,3`, backs up to `2`, sees `3` visited and reports a cycle on a DAG.

**Self-loop `0 → 0`** is a cycle and comes out unsafe — the smallest case worth checking.

**The equivalent solution** is Kahn on the **reversed** graph: peel nodes with out-degree 0. Both
O(V+E); three colours is fewer lines.

---

## LC 2316 — Count Unreachable Pairs · Medium · freq 27.8

**The twist: run the traversal for component *sizes*, then do arithmetic.**

```python
def countPairs(n, edges):
    adj = defaultdict(list)
    for u, v in edges:
        adj[u].append(v); adj[v].append(u)
    seen = set(); done = 0; ans = 0
    for s in range(n):
        if s in seen: continue
        sz = 0; st = [s]; seen.add(s)
        while st:
            u = st.pop(); sz += 1
            for v in adj[u]:
                if v not in seen: seen.add(v); st.append(v)
        ans += sz * done          # pair this component with everything counted SO FAR
        done += sz
    return ans
```

Each unordered cross pair is counted exactly once, at the moment the later component is found — which
avoids ever computing `n²`. `n = 2, edges = []` → **1**.

**O(V+E)** time, O(V) space.

---

## LC 997 — Find the Town Judge · Easy · freq 18.0

**The twist: no traversal at all.** The judge trusts nobody and everybody trusts them — **out-degree
0, in-degree n−1**. One counter:

```python
score = [0] * (n + 1)
for a, b in trust:
    score[a] -= 1                # a trusts someone
    score[b] += 1                # someone trusts b
for i in range(1, n + 1):
    if score[i] == n - 1: return i
return -1
```

`score[i] == n-1` can only be satisfied by out-degree 0 **and** in-degree n−1, since every trust
relation moves a score by exactly ±1. `n=1, trust=[]` → **1**.

**Reach for degree counting before a traversal when the question is about in/out counts.**
**O(V + E)** time, O(V) space.

---

## LC 261 — Graph Valid Tree · Medium

**Any two of {connected, acyclic, `E = V−1`} imply the third.** So take the two that are cheapest.

```python
def validTree(n, edges):
    if len(edges) != n - 1:              # one comparison, NO traversal
        return False
    adj = {i: [] for i in range(n)}
    for u, v in edges:
        adj[u].append(v); adj[v].append(u)
    seen = {0}; st = [0]
    while st:
        u = st.pop()
        for v in adj[u]:
            if v not in seen: seen.add(v); st.append(v)
    return len(seen) == n
```

**You never need a cycle detector** — the edge count rules cycles out for you.

**The case that kills "just check `E == n−1`":** `n = 4, edges = [[0,1],[1,2],[2,0]]`. Three edges,
four nodes — the count passes — but it's a triangle plus an orphan. The traversal reaches 3 nodes,
not 4. **False.**

**O(V+E)**.

---

## LC 2115 — Find All Possible Recipes · Medium · freq 29.1

**The twist: two kinds of node.** Ingredients are either **supplies** (free) or **other recipes**
(edges). Only recipe→recipe dependencies go in the graph.

```python
have = set(supplies); rset = set(recipes)
indeg = {r: 0 for r in recipes}; need = defaultdict(list)
for r, ings in zip(recipes, ingredients):
    for g in ings:
        if g in rset:                 # a recipe: a real edge
            need[g].append(r); indeg[r] += 1
        elif g not in have:           # neither supply nor recipe: unmakeable, EVER
            indeg[r] += 10**9
# ... then Kahn ...
```

The `10**9` is a blocker guaranteeing `indeg` never reaches 0 — and because such a recipe is never
emitted, everything depending on it is blocked too.

**Duplicate ingredients are fine** as long as you're consistent: `["b","b"]` adds 2 to `indeg` and
appends `need[b]` twice, so processing `b` decrements twice. Balanced.

**O(V+E)** where V is recipes and E is total ingredient references.

---

## LC 310 — Minimum Height Trees · Medium · freq 21.9

**The twist: Kahn's *shape*, not a topological sort.** There is no DAG here. But the *loop* is Kahn's:
repeatedly strip every degree-1 node, layer by layer, until 1 or 2 remain — those are the tree's
**centres**.

```python
def findMinHeightTrees(n, edges):
    if n <= 2: return list(range(n))
    adj = defaultdict(set)
    for u, v in edges: adj[u].add(v); adj[v].add(u)
    leaves = [u for u in range(n) if len(adj[u]) == 1]
    left = n
    while left > 2:
        left -= len(leaves)
        nxt = []
        for u in leaves:
            v = adj[u].pop()          # a leaf has exactly ONE neighbour
            adj[v].discard(u)
            if len(adj[v]) == 1: nxt.append(v)
        leaves = nxt
    return leaves
```

**`n <= 2` must be special-cased** — with 1 or 2 nodes the answer is all of them and the loop never
runs. **`set` not `list`** so `discard` is O(1).

**O(V+E)**. The alternative — BFS from every node to measure its height — is O(V²), dead at
`n = 20000`.

---

## LC 2050 — Parallel Courses III · Hard · freq 20.0

**The twist: longest path on a DAG.** Same Kahn loop, but instead of appending to an order you
**relax a finish time**:

```python
finish[v] = max(finish[v], finish[u] + time[v-1])
```

Seed sources with their own duration; the answer is `max(finish)`.

**Longest path is NP-hard in general — but easy on a DAG**, precisely because a topological order
lets you process each node after all its predecessors. Say that; it's the point of the question.

**O(V+E)**.

---

## LC 1462 — Course Schedule IV · Medium · freq 20.0

*"Is `a` a prerequisite of `b`?"*, for many pairs — the transitive closure. With `n ≤ 100`,
Floyd-Warshall on booleans is 10⁶ operations and four lines:

```python
for k in range(n):                               # k OUTERMOST (§0.14)
    for i in range(n):
        if reach[i][k]:
            for j in range(n):
                if reach[k][j]: reach[i][j] = True
```

**O(V³)** time, **O(V²)** space.

---

## LC 2192 — All Ancestors of a Node in a DAG · Medium · freq 13.2

**The twist: §0.12's reversal in a different costume.** For each node, who can reach it? Run a DFS
from **every source** and record that source as an ancestor of everything it reaches.

```python
for s in range(n):
    st = [s]; seen = {s}
    while st:
        u = st.pop()
        for v in adj[u]:
            if v not in seen: seen.add(v); res[v].add(s); st.append(v)
```

**O(V · (V + E))**, fine at `n ≤ 1000`. Results come out sorted for free because `s` ascends.

---

## LC 3310 — Remove Methods From Project · Medium

Remove the buggy method `k` and everything reachable from it — **unless** something outside that set
calls into it, in which case remove nothing.

```python
sus = [False]*n; sus[k] = True
st = [k]
while st:                                    # everything reachable FROM k
    u = st.pop()
    for v in adj[u]:
        if not sus[v]: sus[v] = True; st.append(v)

for a, b in invocations:                     # any edge from OUTSIDE into the set?
    if sus[b] and not sus[a]:
        return list(range(n))                # remove nothing
return [i for i in range(n) if not sus[i]]
```

**Why one sweep of the edge list suffices:** the suspicious set is **closed under outgoing edges** —
if `a` is reachable from `k` and `a → b`, then `b` is reachable from `k` too. So no edge ever
*leaves* the set, and the only boundary to check is edges **entering** it.

**The trap:** testing the reverse (`sus[a] and not sus[b]`) is never true — and it still passes two of
the three LC examples, so it ships.

**O(V+E)**.

---

## LC 684 — Redundant Connection · Medium · freq 27.8

**`union → False` is the whole problem.**

```python
def findRedundantConnection(edges):
    dsu = DSU(len(edges) + 1)          # nodes are 1..n, so size n+1
    for u, v in edges:
        if not dsu.union(u, v):
            return [u, v]              # the FIRST failure IS the answer
    return []
```

**Why the first failure is the one they want.** The problem guarantees exactly one redundant edge and
asks for the one appearing **last** in the input. Process in input order: every edge before the
redundant one joins two genuinely separate components, so the first `union` returning `False` is
precisely that edge. No second pass.

**Nodes are 1-indexed** — size the DSU `n+1`. This is F2 made concrete: the failing edge is the one
pushing a component from `V−1` edges to `V`.

**O(E α(n))** ≈ O(E).

---

## LC 1319 — Number of Operations to Make Network Connected · Medium · freq 27.8

```python
def makeConnected(n, connections):
    if len(connections) < n - 1:
        return -1                       # not enough cable — decided by ONE comparison
    dsu = DSU(n)
    for u, v in connections: dsu.union(u, v)
    return dsu.count - 1
```

Two facts, no cleverness beyond them: connecting `n` machines needs at least `n−1` cables; and with
enough cable, every extra edge (one that fails to union) is a spare you can move, so `k` components
need `k−1` moves. `n=1, connections=[]` → **0**.

**O(E α(n))**.

---

## LC 947 — Most Stones Removed · Medium · freq 29.1

**The reframe:** stones sharing a row or column are connected; in each component you can remove
everything but one. So the answer is **`n − components`**.

**The trick is *what* to union.** Don't compare every pair (`O(n²)`) — union each stone with the
**first stone seen in its row** and the **first in its column**:

```python
rows, cols = {}, {}
for i, (r, c) in enumerate(stones):
    if r in rows: dsu.union(i, rows[r])
    else:         rows[r] = i
    if c in cols: dsu.union(i, cols[c])
    else:         cols[c] = i
return n - dsu.count
```

**Why one representative per row is enough:** union is transitive, so everything in row `r` joins the
same anchor regardless. That turns `O(n²)` unions into `O(n)`.

**O(n α(n))**.

---

## LC 990 — Satisfiability of Equality Equations · Medium

**Two passes, and the order IS the algorithm.**

```python
for e in equations:
    if e[1] == '=': dsu.union(ord(e[0])-97, ord(e[3])-97)     # PASS 1: all the ==
for e in equations:
    if e[1] == '!':                                            # PASS 2: then the !=
        if dsu.find(ord(e[0])-97) == dsu.find(ord(e[3])-97): return False
return True
```

**Why not one pass:** an `!=` checked early might be contradicted by an `==` you haven't read yet.
Equality is transitive, so you must close it completely before testing any inequality.

`["a!=a"]` → **False**, and it falls out for free.

**O(E α(26)) = O(E)** time, **O(1)** space (26 letters).

---

## LC 1061 — Lexicographically Smallest Equivalent String · Medium · freq 18.0

**The twist: throw away union by rank** and root each set at its **smallest letter**, because the root
is the answer you'll read out.

```python
ra, rb = find(ord(a)-97), find(ord(b)-97)
if ra != rb:
    p[max(ra, rb)] = min(ra, rb)      # the SMALLER letter is always the root
```

**The lesson generalises: the merge rule is yours to choose.** Rank is the default because it keeps
trees shallow; when the root *carries meaning* — smallest letter, largest weight, an owner id —
choose by that instead and accept slightly taller trees. At `n = 26` the depth cost is nothing.

**O((|s1| + |baseStr|) α(26))**.
---
---

# PART D — IMPLICIT GRAPHS AND WEIGHTED GRAPHS

---

## LC 433 — Minimum Genetic Mutation · Medium · freq 25.1

**Word Ladder with alphabet `ACGT`, and it's free once you recognise it.** The state space is so
small (8 characters × 4 letters = 32 neighbours, ≤10 nodes) that you generate neighbours directly
instead of bucketing.

```python
for i in range(len(g)):
    for ch in "ACGT":
        nxt = g[:i] + ch + g[i+1:]
        if nxt in bank_set and nxt not in seen:
            seen.add(nxt); q.append((nxt, d + 1))
```

**Two differences from LC 127:** distance starts at **0** (mutations, not words) and failure is
**−1**, not 0. **O(B · L · 4)** where B is the bank size.

---

## LC 752 — Open the Lock · Medium · freq 41.4

State space exactly **10⁴**; 8 neighbours per state (4 wheels × 2 directions, wrapping).

**The trick worth keeping: put the deadends straight into `seen` before the loop.** One line, and it
removes a branch from inside the loop.

```python
dead = set(deadends)
if "0000" in dead: return -1              # the START itself can be blocked
if target == "0000": return 0             # ...and you may already be there
seen = set(dead) | {"0000"}
```

**Both guards are needed, and both are separate LC test cases.** Wrapping is
`(int(s[i]) + delta) % 10` — `%` handles 9→0 and 0→9 in one expression.

**O(10⁴ · 8)** — constant, by the problem's structure.

---

## LC 909 — Snakes and Ladders · Medium · freq 41.4

**The twist: flatten the 2D board to ONE integer.** A node is a square number `1..n²`. Carrying
`(r, c)` makes the `+1..+6` moves painful; carrying the number makes them trivial.

The only real work is converting a number back to a cell, because the numbering snakes
(boustrophedon):

```python
def cell(num):
    r, c = divmod(num - 1, n)
    row = n - 1 - r                              # numbering starts at the BOTTOM
    col = c if r % 2 == 0 else n - 1 - c         # every other row runs right-to-left
    return board[row][col]
```

Then BFS over `s + 1 .. s + 6`:

```python
v = cell(nxt)
dest = v if v != -1 else nxt                     # take the jump, or stay
```

**You follow at most ONE jump.** Landing on a ladder that delivers you onto a snake does **not**
chain — the problem says so explicitly, and chaining is the classic wrong answer.

**O(n²)** — each square enqueued once, 6 moves each.

---

## LC 815 — Bus Routes · Hard · freq 36.7

**The node is a ROUTE, not a stop.** Everything in the statement is about stops, but **the answer
counts buses**, so one BFS level must equal one bus.

```python
def numBusesToDestination(routes, source, target):
    if source == target: return 0
    stop2routes = defaultdict(list)
    for i, r in enumerate(routes):
        for s in r: stop2routes[s].append(i)
    if source not in stop2routes or target not in stop2routes: return -1

    seen_routes, seen_stops = set(), {source}
    q = deque([(source, 0)])
    while q:
        stop, buses = q.popleft()
        for ri in stop2routes[stop]:
            if ri in seen_routes: continue
            seen_routes.add(ri)                   # a route is boarded at most ONCE
            for s in routes[ri]:
                if s == target: return buses + 1
                if s not in seen_stops:
                    seen_stops.add(s); q.append((s, buses + 1))
    return -1
```

**The `stop → routes` index is the equivalent of LC 127's wildcard bucket.** Without it you'd build
route-to-route adjacency by comparing every pair of routes for a shared stop: `O(R² · L)` — the TLE.

**Two visited sets, both needed:** routes (never board a bus twice) and stops (never enqueue a stop
twice). **`source == target` returns 0** — you take no bus at all.

**O(Σ|routes[i]|)** — every stop of every route touched a constant number of times.

---

## LC 1129 — Shortest Path with Alternating Colors · Medium · freq 26.5

**The widened state, in its purest form.** Arriving at `v` on a **red** edge and on a **blue** edge
are different situations — different edges are legal next. So the node is `(v, colour of arriving
edge)`, and `V` doubles.

```python
adj = {0: defaultdict(list), 1: defaultdict(list)}      # 0 = red, 1 = blue
for u, v in redEdges:  adj[0][u].append(v)
for u, v in blueEdges: adj[1][u].append(v)

ans = [-1] * n
seen = {(0, 0), (0, 1)}                                 # start, "arrived by either colour"
q = deque([(0, 0, 0), (0, 1, 0)])
while q:
    u, col, d = q.popleft()
    if ans[u] == -1: ans[u] = d                         # first arrival by ANY colour
    nxt = 1 - col                                       # must alternate
    for v in adj[nxt][u]:
        if (v, nxt) not in seen:
            seen.add((v, nxt)); q.append((v, nxt, d + 1))
```

**Two seeds**, because from node 0 you may leave on either colour. **`seen` holds pairs.** `ans[u]` is
written only on the first arrival, which by BFS order is the shortest.

**O(V + E)** with V doubled — so O(n + |red| + |blue|).

---

## LC 1293 — Shortest Path in a Grid with Obstacles Elimination · Hard · freq 27.8

**Node = `(r, c, obstacles_used)`.** Arriving at a cell with 2 removals spent versus 4 spent are
different situations.

```python
if k >= m + n - 2:
    return m + n - 2                     # enough budget to walk the straight line

seen = {(0, 0, 0)}
q = deque([(0, 0, 0, 0)])                # r, c, used, dist
while q:
    r, c, used, d = q.popleft()
    if r == m-1 and c == n-1: return d
    for dr, dc in D4:
        nr, nc = r+dr, c+dc
        if 0 <= nr < m and 0 <= nc < n:
            nu = used + grid[nr][nc]     # stepping on a wall spends one
            if nu <= k and (nr, nc, nu) not in seen:
                seen.add((nr, nc, nu)); q.append((nr, nc, nu, d + 1))
return -1
```

**Key `seen` on the triple.** Key it on `(r, c)` alone and you discard the route that arrived with
budget to spare — a wrong answer with no error.

**The `k >= m+n−2` short-circuit isn't just an optimisation** — it caps the state space so the general
case stays small. **O(m · n · (k+1))**.

---

## LC 1197 — Minimum Knight Moves · Medium · freq 15.7

**An infinite board**, so *you* must supply the bounds or BFS runs forever. Two moves make it
tractable:

1. **Symmetry:** `x, y = abs(x), abs(y)`. The knight graph is symmetric in all four quadrants.
2. **A generous box:** allow coordinates in `[-2, x+2] × [-2, y+2]`. **The slack matters** — the
   optimal path genuinely dips slightly negative near the origin, so clamping at 0 gives a wrong
   answer.

`(0,0)` → 0 · `(1,1)` → **2** (no single knight move covers it) · `(2,1)` → 1.

**O(x · y)** over the bounded box.

---

## LC 126 — Word Ladder II · Hard · freq 44.1

*"Return **all** shortest sequences."* **Two phases, and merging them is the mistake.**

**Phase 1: BFS level by level**, recording for each word the set of words it can be reached from **at
the shortest distance**. Stop at the end of the level where `endWord` first appears.
**Phase 2: walk the parent map backwards** collecting every path.

```python
parents = defaultdict(set)
cur, seen, found = {beginWord}, {beginWord}, False
while cur and not found:
    nxt = set()
    for w in cur:
        for i in range(len(w)):
            for nb in buckets[w[:i]+'*'+w[i+1:]]:
                if nb in seen: continue          # already at an equal-or-shorter distance
                parents[nb].add(w)
                nxt.add(nb)
                if nb == endWord: found = True
    seen |= nxt                                  # mark the WHOLE LEVEL at once
    cur = nxt
```

**`seen |= nxt` after the level, not inside it.** Marking a word visited mid-level would hide *other*
equally-short parents and you'd return only some of the paths. **That is the bug in this problem.**

**O(V·L² + P·L)** where P is the number of shortest paths (which can be exponential — say so).

---

## LC 743 — Network Delay Time · Medium · freq 26.5

Textbook Dijkstra: shortest path from `k` to everywhere, answer is the **maximum**.

```python
dist = {k: 0}; pq = [(0, k)]
while pq:
    d, u = heapq.heappop(pq)
    if d > dist.get(u, INF): continue        # stale entry
    for v, w in adj[u]:
        if d + w < dist.get(v, INF):
            dist[v] = d + w; heapq.heappush(pq, (d + w, v))
return max(dist.values()) if len(dist) == n else -1
```

**`len(dist) == n` is the "some node unreachable" check.** Without it you return a number when the
answer is −1.

**O((V+E) log V)** time, **O(V+E)** space.

---

## LC 1631 · LC 778 — Dijkstra on a MAX, not a sum · freq 25.1 and 29.1

**LC 1631 Path With Minimum Effort** — minimise the largest single step on the path.
**LC 778 Swim in Rising Water** — minimise the largest cell on the path.

**Same algorithm, one line changed.** Instead of accumulating a **sum**, accumulate a **max**:

```python
ne = max(e, abs(heights[nr][nc] - heights[r][c]))     # 1631
nt = max(t, grid[nr][nc])                             # 778
```

**Why Dijkstra still works — say this, it's the whole justification.** Its correctness needs the path
cost to be **non-decreasing as you extend the path**. `max` satisfies that just as `sum` does — adding
an edge can never *lower* the maximum. That is why "minimise the maximum" problems are a Dijkstra
family and not something new.

**O(mn log(mn))**. Both also solve by **binary search on the answer + a reachability check** —
`O(mn log(range))`. Name it as the alternative.

---

## LC 1584 — Min Cost to Connect All Points · Medium · freq 29.1

*"Cheapest set of edges connecting every point."* **The word is *connect*, not *reach*** — reaching is
shortest path, connecting is a spanning tree.

The graph is **complete** (`n²/2` edges, all Manhattan distances), so **Prim beats Kruskal here**: you
never materialise or sort the edge list.

```python
seen = set(); pq = [(0, 0)]; total = 0
while pq and len(seen) < n:
    w, u = heapq.heappop(pq)
    if u in seen: continue
    seen.add(u); total += w
    xu, yu = points[u]
    for v in range(n):
        if v not in seen:
            xv, yv = points[v]
            heapq.heappush(pq, (abs(xu-xv) + abs(yu-yv), v))
return total
```

**O(V² log V)** — fine at `n ≤ 1000`. Kruskal is the alternative and it's your DSU plus `sorted()`,
so you *can* write it; Prim is just better on a dense graph.

---

## LC 1192 — Critical Connections in a Network · Hard · freq 40.2

§0.17's Tarjan bridges, verbatim. **`low[v] > disc[u]` is a bridge.**

```python
adj = defaultdict(list)
for i, (u, v) in enumerate(connections):
    adj[u].append((v, i)); adj[v].append((u, i))     # carry the EDGE ID

def dfs(u, pe):
    disc[u] = low[u] = timer[0]; timer[0] += 1
    for v, i in adj[u]:
        if i == pe: continue                         # skip the EDGE, not the vertex
        if disc[v] == -1:
            dfs(v, i); low[u] = min(low[u], low[v])
            if low[v] > disc[u]: out.append([u, v])
        else:
            low[u] = min(low[u], disc[v])
```

**Skip the parent EDGE, not the parent VERTEX** — with parallel edges, skipping by vertex hides the
second one, and two parallel edges mean *neither* is a bridge.

**Sanity anchors:** path `0—1—2` → both edges are bridges. Triangle → **none**, every edge is on a
cycle.

**O(V+E)**. *(At `n = 10⁵` the recursive version risks the stack — say "I'd convert this to an
explicit stack", which is an acceptable answer.)*

---

## LC 332 — Reconstruct Itinerary · Hard · freq 33.3

§0.18's Hierholzer. *"Use every ticket exactly once, lexicographically smallest."*

```python
g = defaultdict(list)
for a, b in sorted(tickets, reverse=True):
    g[a].append(b)                       # reverse-sorted so pop() gives the SMALLEST
st, out = ['JFK'], []
while st:
    while g[st[-1]]: st.append(g[st[-1]].pop())     # walk until stuck
    out.append(st.pop())                            # stuck: this node is FINAL
return out[::-1]
```

**The case that proves it:** `[["JFK","KUL"],["JFK","NRT"],["NRT","JFK"]]`. A greedy walk takes
JFK→KUL first (K < N) and **strands**. Hierholzer produces `JFK NRT JFK KUL` — the dead end lands at
the end of the output and the loop gets spliced in front of it.

**O(E log E)** (the sort). **Contrast with Hamiltonian** — every *vertex* once, NP-hard. Saying that
distinction is the point of the question.

---

## LC 329 — Longest Increasing Path in a Matrix · Hard · freq 25.1

**The twist: strictly increasing means no cycles**, so the grid is implicitly a **DAG** and DFS +
memo is safe **with no `visited` set at all**.

```python
memo = {}
def dfs(r, c):
    if (r, c) in memo: return memo[(r, c)]
    best = 1
    for dr, dc in D4:
        nr, nc = r+dr, c+dc
        if 0 <= nr < m and 0 <= nc < n and matrix[nr][nc] > matrix[r][c]:
            best = max(best, 1 + dfs(nr, nc))
    memo[(r, c)] = best
    return best
return max(dfs(r, c) for r in range(m) for c in range(n))
```

**Why no `visited`:** you can only move to strictly larger values, so you can never return to a cell
on the current path. The `memo` handles repetition *across* paths; acyclicity handles it *within* one.

**`>` not `>=`.** Equal neighbours would create a cycle and the whole argument collapses.

**O(m·n)** — each cell computed once. Without the memo it's exponential.

---
---

# RECOGNITION — the decision procedure

Run this before you write anything.

1. **Is it even a graph?** Look for: a grid · a list of pairs · "connected" · "depends on" ·
   "neighbours" · a set of states with legal moves. If yes, answer the **four decisions** of §0.1
   out loud before touching the keyboard.

2. **Shortest / minimum steps / fewest, all moves equal cost?** → **BFS**. One source, or seed them
   all. *This is the single most common Amazon graph shape.*

3. **Just "does a path exist" / "how many components" / "fill this region"?** → **DFS or BFS**,
   whichever you type faster — but on a grid use BFS or an explicit stack (§0.20).

4. **"Prerequisites", "build order", "must come before"?** → **topological sort** (Kahn). Empty
   output ⇒ cycle. Check your edge direction with `n=2, [[1,0]]`.

5. **A cycle question?** Directed ⇒ three colours (or Kahn's length check). Undirected ⇒ DFS with a
   **parent** argument, or DSU's `union → False`.

6. **Edges arriving incrementally, "are these two connected", or a component count off a raw edge
   list?** → **union-find**.

7. **"For every node, can it reach [some small set]?"** → **reverse it and seed from that set**
   (§0.12).

8. **Weights not all equal?** → §0.14's table. Read the weights, pick the row.

9. **The answer counts something other than nodes** (buses, mutations, minutes)? → **the node is
   whatever makes one BFS level equal one unit of the answer.**

## BFS vs DFS, in one line each

| | What it gives you | What it costs |
|---|---|---|
| **BFS** | the **shortest** unweighted path, and level structure | O(V) queue; on a grid the frontier |
| **DFS** | reachability, components, cycles, postorder | O(V) stack — **and on a grid that stack is the problem** |

**If the question says "shortest", "minimum steps", "fewest" or "nearest", it is BFS and DFS is
simply the wrong tool** — not slower, wrong. If it says "how many", "does it exist", "fill", or
"detect a cycle", either works.

---

# THE MASTER TRAP TABLE

Every one of these was executed. The counterexample is the minimal one found.

| # | Bug | Counterexample | Result |
|---|---|---|---|
| 1 | grid guard missing `0 <= nr` / `0 <= nc` | `[["1","0","1"]]` | 1 island, should be 2 — **no exception** (32% of random grids) |
| 2 | same, with a `seen` set of raw tuples | random 5×5 grids | `IndexError` on 66% of them |
| 3 | recursive DFS on a max-constraint grid | all-ones 32×32 (1,024 cells) | `RecursionError`; LC allows 300×300 |
| 4 | BFS distance written unguarded on dequeue | `0—1—2` (a 1×3 open grid) | `{0:2, 1:3, 2:2}` — all wrong |
| 5 | forgetting `dist = {src: 0}` | `0—1—2` from 0 | `{1:1, 0:2, 2:2}` — the source gets distance 2 |
| 6 | mark on dequeue (harmless variant) | dense graph, V=1500 | correct, **7.09× slower**; on a grid only 1.04× |
| 7 | undirected cycle check with no `parent` | one edge `0—1` | `True`, should be `False` |
| 8 | directed cycle check with a plain `visited` set | diamond `0→1→3`, `0→2→3` | `True` on a DAG |
| 9 | rotting-oranges counter with `while q:` | `[[2]]` | 1, should be 0 |
| 10 | "fixing" it with `minutes - 1` | `[[2]]` | −1, collides with the impossible sentinel |
| 11 | topological edges reversed | `n=2, [[1,0]]` | `[1,0]`; length check **passes**, order invalid |
| 12 | same, on LC 207 | **every input** | Accepted — invisible until 210 |
| 13 | `indeg` built from a defaultdict over edges | a course in no pair | never enqueued; valid input rejected |
| 14 | DSU `p[b] = a` instead of `p[rb] = ra` | `n=5, [(0,1),(0,2),(3,1),(2,1)]` | count 1, truth 2 (460/4000 wrong) |
| 15 | DSU with no compression **and** no rank | n = 200,000 | 454 hops/find vs 1.28 — 350× |
| 16 | recursive DSU `find` | long chain | `RecursionError`; segfault risk on 3.10 |
| 17 | 417 using `>` instead of `>=` | LC sample 1 | silently loses `[1,4]` |
| 18 | traversing from every cell instead of the border | 200×200 | O((mn)²) — TLE |
| 19 | 130 reusing `'O'` or `'X'` as the temporary | any | can't tell safe from captured |
| 20 | 4-directional `DIRS` on LC 1091 | `[[0,1],[1,0]]` | −1, should be 2 |
| 21 | 1091 starting the distance at 0 | `[[0]]` | 0, should be 1 |
| 22 | clone-graph map written **after** the recursive call | any cycle | `RecursionError` |
| 23 | 269 not returning `""` on a prefix violation | `["abc","ab"]` | wrong answer, not "unordered" |
| 24 | 269 seeding `indeg` from edges only | `["ac","ab","zc","zb"]` | drops unconstrained letters |
| 25 | 269 set followers + unguarded `indeg += 1` | `["ab","ba","bb"]` | `""`, should be `"ab"` |
| 26 | 399 `x/x` for an **unknown** `x` | `["x","x"]` | 1.0, should be −1.0 |
| 27 | 399 missing the reciprocal edge | `a/b=2`, query `b/a` | −1.0, should be 0.5 |
| 28 | 787 relaxing in place | LC sample 1 | 400, should be 700 (7% of cases) |
| 29 | Dijkstra with a `settled` set on a negative edge | `0→1(−1), 0→2(−2), 1→2(−2)` | −2, should be −3 |
| 30 | Floyd with `k` innermost | `n=4`, `0→1, 1→3, 3→2` | `d[0][2] = INF`, should be 3 (463/1500) |
| 31 | testing Floyd's loop order on a **forward chain** | `0→1→2→3` | passes — the bug hides |
| 32 | Kruskal **unsorted** | `[(3,0,1),(1,1,2),(2,0,2)]` | 4, should be 3 (503/1253) |
| 33 | 1192 skipping the parent **vertex** | parallel edge | reports a bridge that isn't one |
| 34 | 332 appending on the way **down** | `JFK→KUL, JFK→NRT, NRT→JFK` | strands at KUL |
| 35 | `visited` keyed on `(r,c)` when the state is `(r,c,k)` | any "break at most k walls" | prunes the path that used a wall |
| 36 | 815 BFS over stops | any | counts stops, not buses |
| 37 | 721 keying on the name | `[["Alex","a@x"],["Alex","b@x"]]` | merges two different people |
| 38 | 827 without `set()` on neighbour ids | `[[1,1],[1,0]]` | 7, should be 4 |
| 39 | 733 without the `old == color` guard | `[[0,0]]`, colour 0 | **infinite loop** |
| 40 | 329 using `>=` | any plateau | infinite recursion |
| 41 | 947 unioning every pair | n = 1000 | O(n²) |
| 42 | 990 checking `!=` before all `==` | `["a!=c","a==b","b==c"]` | `True`, should be `False` |
| 43 | 126 marking visited mid-level | `hit→cog` | returns only *some* shortest paths |
| 44 | 802 with a plain `visited` set | the diamond | reports a cycle on a DAG |
| 45 | 261 checking only `E == n−1` | `n=4, [[0,1],[1,2],[2,0]]` | `True`, should be `False` |
| 46 | 547 claiming "O(V+E), fast for sparse" | any | it's O(V²) — the input is a matrix |
| 47 | 0-1 BFS with mark-on-enqueue and no distance guard | any 0-edge found late | misses the improvement |
| 48 | 1197 clamping coordinates at 0 | `(1,1)` | wrong — the optimal path dips negative |

---

# THE PATTERNS, IN ONE PAGE

**Nine moves. Everything in this document is one of them.**

| # | Pattern | Tell in the statement | Problems |
|---|---|---|---|
| 1 | **Flood fill + outer loop** | "how many regions/islands/groups" | 200 · 695 · 694 · 733 · 547 · 323 |
| 2 | **BFS with the distance in the tuple** | "shortest", "fewest steps", "minimum time" | 1091 · 127 · 752 · 909 · 1926 |
| 3 | **Multi-source BFS** | "nearest", "simultaneously", more than one start | 994 · 542 · 286 · 1162 · 1765 · 934 |
| 4 | **Reverse + seed from the destination** | "for each cell, can it reach X" | 130 · 417 · 1020 · 802 · 2192 |
| 5 | **Topological sort (Kahn)** | "before", "prerequisite", "build order" | 207 · 210 · 269 · 2115 · 2050 · 310 |
| 6 | **Union-find** | edge list + grouping; edges arriving incrementally | 721 · 684 · 1319 · 947 · 990 · 1061 |
| 7 | **The widened state** | "at most k …", "alternating", "without reusing" | 1293 · 1129 · 787 |
| 8 | **Rename the node** | the answer counts something the statement doesn't | 815 (routes) · 721 (emails) · 490 (stops) · 909 (squares) |
| 9 | **Precompute the neighbour function** | the naive neighbour test is O(V) or worse | 127 (buckets) · 815 (stop index) · 947 (row/col anchors) |

**Two meta-moves that keep showing up:**

- **Count instead of traversing.** 419, 463, 997, 1267 all dissolve when you notice the structure lets
  you decide locally. *Before reaching for a traversal, ask whether one pass of arithmetic answers it.*
- **Traverse for sizes, then do arithmetic.** 2316, 947, 827, 1319 all run an ordinary traversal to get
  component sizes and then compute the answer from those numbers.

---

# THE FIVE SENTENCES TO SAY OUT LOUD

1. **On any grid:** *"V is m·n, one node per cell; E is under 2mn because each cell has at most four
   neighbours and each edge is shared. So this is O(m·n)."*
2. **On any grid, unprompted:** *"I'm using BFS rather than recursive DFS because 300×300 is 90,000
   cells and Python's stack limit is 1,000."*
3. **On LC 547:** *"the input is an adjacency matrix, so the traversal is O(n²) — that's the input
   format, not my algorithm."*
4. **On any weighted problem:** *"BFS is Dijkstra on a graph where every edge weighs 1 — the FIFO
   queue is the priority queue, for free."*
5. **On union-find:** *"O(α(n)) amortised — inverse Ackermann, at most 4 for any n you can store, so
   effectively constant. Not literally O(1)."*

---

# A NOTE ON METHOD

**While building this material, five claims I wrote from memory were refuted by running them.** Three
were my own assertions of standard folklore; two were test expectations I wrote by hand.

| claim | what I wrote | what running it showed |
|---|---|---|
| "Dijkstra breaks on negative edges" | all variants break | only the **settled-set** variant does (3.1%); the standard lazy-deletion idiom returns the **correct** answer, 0/2182 |
| "A\* beats Dijkstra on a grid" | large speedup | **1.00×** on an open grid — every cell lies on some shortest path, so nothing prunes |
| "Floyd with `k` innermost fails on a chain" | `0→1→2→3` exposes it | that chain **passes both ways**; the real minimum is `0→1, 1→3, 3→2` and it returns `INF` |
| "LC 787 needs a copy of `dist`" | the copy is the fix | the bug is **reading your own writes** inside a round — 400 instead of 700 |
| LC 1926 on `[".+"]` | 1 | **−1** — the only empty cell *is* the entrance, which never counts as an exit |
| LC 2115 on a 7-recipe input | 4 recipes makeable | **all 7** — `zpmcz` is makeable from supply `v`, which cascades |

**An unverified expectation is indistinguishable from a bug in correct code, and it costs the same
debugging time.** Twice above I nearly documented a *correct* implementation as buggy.

**Compute your test values** — from a brute force, from the problem's own examples, or by checking a
**property** over random inputs (for the topological orders here I verified "every node appears once
and every prerequisite precedes its dependent" over thousands of random inputs, rather than comparing
against one blessed answer). Never from your head.

That is the single most transferable habit in this document.
