# Graphs — Stage 1: Foundations

**Read this before `gblock0.py`.** Two sittings:

- **1A — the ideas and the words** (~30 min). What a graph is, the vocabulary, and six facts you'll
  keep using.
- **1B — the algorithms, refreshed** (~45 min). Dijkstra and friends, one card each.

No traversal algorithms here — BFS, DFS, topological sort and union-find live in `06-graphs.md`.

*(Everything below was checked by brute force before it was written down. I've kept the numbers out
of the way; there's a short appendix at the end if you want them.)*

---
---

# ═══════════════════ STAGE 1A — the ideas ═══════════════════

## 1. What a graph is

**A graph is a set of things, plus a set of pairs saying which of them are connected.**

That's it. Written down: `G = (V, E)`. `V` is the things (**vertices**, or **nodes**). `E` is the
pairs (**edges**).

Notice what the definition *doesn't* mention: no positions, no drawing, no distances, no shape. A
graph is not a picture. These two drawings are the **same graph**, because they have the same
vertices and the same pairs:

```
   0───1          0
   │   │           \        V = {0, 1, 2, 3}
   │   │            1───3   E = { 0-1, 0-3, 1-2, 2-3 }
   3───2           /
                  2
```

**Why this matters more than it sounds.** Because a graph is *only* "things + which pairs are
connected", lots of problems that don't look alike are secretly the same object:

| The problem gives you | The things | The connected pairs |
|---|---|---|
| a grid of land and water | each cell | cells next to each other |
| a list of words | each word | words differing in one letter |
| courses and prerequisites | each course | "you must take B before A" |
| exchange rates `a/b = 2.0` | each currency name | a known conversion |

None of these hand you a graph. You *decide* what the things are and what counts as connected. That
decision is the actual work, and it's what Block 0 drills.

---

## 2. The words

Grouped by what they're about, with a small example each.

### The two ingredients

**Vertex** (or **node**) — one of the things. In code it's just a dict key: `0`, `'cat'`, `(2, 3)`.

**Edge** — one connected pair, written `(u, v)`.

### Words about edges

**Undirected** — the connection goes both ways. "Alice is friends with Bob" means Bob is friends
with Alice. In code you must remember to store it **twice**:

```python
adj[u].append(v)
adj[v].append(u)      # forgetting this line is a very common bug
```

**Directed** — one way only. "You must take Calculus before Physics" doesn't mean the reverse. You
store it once.

**Weighted** — each edge carries a number: a cost, a distance, a price, a ratio. Stored as
`adj[u].append((v, weight))`.

**Self-loop** — an edge from a node to itself, `(0, 0)`. Rare in practice; when it exists, it counts
as a cycle.

**Simple graph** — no self-loops, no repeated edges. This is what almost every problem gives you,
and what you should assume unless told otherwise.

**Multigraph** — repeated edges allowed. Two separate flights from JFK to LAX are two edges.

### Words about how connected a node is

**Adjacent / neighbour** — `u` and `v` are adjacent if there's an edge between them. `v` is a
neighbour of `u`. In code: `v in adj[u]`.

**Degree**, written `deg(u)` — how many edge-ends touch `u`. Usually just `len(adj[u])`.

```
   0───1        deg(0) = 2       (edges to 1 and 3)
   │   │        deg(1) = 2
   3───2        every node here has degree 2
```

This is the most useful number in the whole topic — see section 4.

**In-degree / out-degree** — for directed graphs: how many edges arrive at a node vs leave it. This
is the entire basis of topological sort.

### Words about getting around

**Path** — a sequence of nodes where each is adjacent to the next, **with no repeats**. `0 → 1 → 2`
is a path.

**Walk** — the same, but repeats *are* allowed. `0 → 1 → 0 → 1` is a walk, not a path.

> This distinction is worth twenty seconds. If you've ever worried that BFS might loop forever
> around a cycle — the `visited` set is exactly the thing that turns walks into paths. That's what
> it's *for*. Not speed.

**Cycle** — a path that gets back to where it started (length 3 or more, in an undirected simple
graph). The triangle `0 → 1 → 2 → 0` is a cycle.

**Acyclic** — has no cycles at all.

**Connected** — you can get from any node to any other node.

**Connected component** — one self-contained connected piece. This graph has **three**:

```
   0───1      3───4      5
                              {0,1,2}   {3,4}   {5}
   \  /
    2                    a lone node with no edges is still a component
```

That last point causes real bugs. A node that appears in *no* edge still exists, still counts, and
must still be in your adjacency dict.

### Words for whole graphs

**Tree** — connected, undirected, and acyclic. (More in section 5.)

**Forest** — acyclic but maybe not connected: a collection of trees.

**DAG** — **D**irected **A**cyclic **G**raph. What prerequisites and build orders are.

**Bipartite** — the nodes can be split into two groups so that every edge goes *between* the groups,
never inside one. Think "two teams, and you only play the other team."

**Sparse / dense** — sparse means few edges (`E` roughly proportional to `V`); dense means lots
(`E` near `V²`). Grids and trees are sparse. This is the only thing that decides section 3.

---

## 3. How you store a graph in Python

Three options. In practice you almost always want the first.

### Adjacency list — the default

A dict from each node to its list of neighbours.

```python
adj = {i: [] for i in range(n)}     # every node gets a key, even lonely ones
for u, v in edges:
    adj[u].append(v)
    adj[v].append(u)                # drop this line if the graph is directed
```

Space `O(V+E)`. Getting a node's neighbours is instant. Traversal is `O(V+E)`.

> **Start from `{i: [] for i in range(n)}`, not from a `defaultdict` fed only by the edge list.**
> A node in no edge would never become a key, so you'd never visit it and never count it. This is
> the bug behind "why does my component count come out one short?"

### Adjacency matrix

An `n × n` table where `mat[u][v]` is 1 if the edge exists. Space `O(V²)`.

You rarely *choose* this — the input chooses it for you. LC 547 hands you an `n × n` matrix, so
finding one node's neighbours means scanning a whole row, and the traversal is `O(V²)` no matter
what you do. That's worth saying out loud: *"the input is a matrix, so this is O(n²) — that's the
input format, not my algorithm."*

### Edge list

Just `[(u, v), ...]`. Useless for traversal (you can't ask "who are u's neighbours?" without
scanning everything), but it's exactly what **union-find** wants. So: raw edge list + a question
about connectivity → reach for DSU.

### And often: no storage at all

For a grid, you never build anything. The neighbours of `(r, c)` are computed on the spot as
`(r+dr, c+dc)`. Same for a word ladder, or a puzzle's states. These are called **implicit** graphs
and they're most of what you'll see.

---

## 4. One counting trick: the handshake lemma

> **Add up every node's degree and you get twice the number of edges.**
>
> `Σ deg(v) = 2·|E|`

Why: every edge has two ends, and each end adds 1 to somebody's degree. So counting ends counts
every edge twice.

```
   0───1     degrees: 2 + 2 + 2 + 2 = 8
   │   │     edges:   4
   3───2     8 = 2 × 4  ✓
```

**Here's why it earns its place.** It lets you work out how many edges a grid has, in your head,
instead of memorising a formula:

> An `R × C` grid has `R·C` cells. Give every cell 4 potential neighbours → `4RC` ends. Now take
> away the ones that fall off the edge: the top row has no neighbour above (`C` lost), the bottom
> row none below (`C`), the left column none to the left (`R`), the right column none to the right
> (`R`). So `Σdeg = 4RC − 2R − 2C`, and halving gives:
>
> ```
> E = 2RC − R − C
> ```

Try it on a 3×4 grid: `4·12 − 6 − 8 = 34`, so `E = 17`. Count them by hand and you get 17.

**The takeaway you actually use in an interview:** a big grid's average degree is close to 4, so
`E` is a bit under `2V`. Which means `O(V+E)` for a grid is just **`O(m·n)`** — the number of cells.

---

## 5. Six facts you'll keep using

Each one is short, and each one is the reason some algorithm works.

### F1 — Three ways to say "tree", and they're the same

For an undirected graph, **any two of these three imply the third**:

- it's connected
- it has no cycles
- it has exactly `V − 1` edges

So a tree is any two of them. Handy because **counting edges is free and traversing isn't**.

> **Where you use it:** LC 261 "Graph Valid Tree" is nothing but this. Check `len(edges) == n - 1`
> first — one comparison, and it rejects most wrong inputs instantly. Then do one traversal to
> confirm you reached all `n`. You never need a cycle detector.

### F2 — If a piece has as many edges as nodes, it has a cycle

A connected piece with `V` nodes needs `V − 1` edges to hold together. Any edge beyond that closes
a loop.

> **Where you use it:** this is *why* union-find detects cycles. When `union(u, v)` finds `u` and
> `v` already share a root, that edge is the one pushing the component past `V − 1`.

### F3 — In a forest, `components = V − E`

Each tree in the forest uses `Vᵢ − 1` edges. Add up `k` of them and you've used `V − k` edges.

> **Where you use it:** LC 1319 "Make Network Connected". You need at least `n − 1` cables total, so
> if there are fewer, return `-1` immediately. Otherwise the answer is `components − 1`.

### F4 — Every DAG has at least one node with nothing pointing into it

Suppose not — every node has an incoming edge. Then walk backwards forever. With finitely many
nodes you must eventually revisit one, and that's a cycle. Contradiction.

> **Where you use it:** this is the *only* reason Kahn's algorithm can start. Its first queue is
> guaranteed non-empty on a DAG. And the converse is the cycle check: the only way to run out of
> zero-in-degree nodes before emitting all `n` is for a cycle to be blocking the rest.

### F5 — Flipping every edge doesn't create or destroy cycles

If `x → y → z → x` is a cycle in your graph, then `x → z → y → x` is a cycle in the flipped one.
Reversal turns cycles into cycles, both ways.

> **Where you use it — and this one is nasty.** In `06-graphs.md` §8 you'll see that if you build
> your topological graph with the edges backwards, the `len(order) != n` cycle check **cannot
> possibly catch it**, because a backwards DAG is still a DAG. That's not a quirk — F5 is the
> reason. It's why LC 207 accepts backwards edges on every single input, and you only find out on
> LC 210.

### F6 — Bipartite means "no odd-length cycle"

Walking around a cycle flips your colour at every step. To get back to where you started with the
same colour, you need an even number of steps. So an odd cycle makes 2-colouring impossible, and
that's the only thing that does.

> **Where you use it:** LC 785. And it gives you the sentence to say: *"I'll 2-colour it with BFS;
> a conflict means an odd cycle, which is exactly what stops a graph being bipartite."*

---

## 6. A tree is a graph — here's what changes

You already know tree DFS and BFS. Going to graphs, this is the entire list of what you add:

| A tree gives you | A graph doesn't | So you add |
|---|---|---|
| exactly one route to each node | many routes, or none | **a `visited` set** |
| child pointers only go down | edges go both ways | **store both directions** |
| everything hangs off one root | may be in separate pieces | **an outer loop over all nodes** |
| no cycles, ever | cycles are normal | **cycle detection** (or just `visited`) |
| exactly `V − 1` edges | up to `V(V−1)/2` | care about sparse vs dense |
| depth ≤ height | depth can be every node | **BFS or an explicit stack on grids** |

**The one sentence:** *a tree DFS needs no `visited` set only because there's exactly one route to
every node.*

Worth noticing: "trees have no cycles" is the tempting answer there, but it's not the right one — a
**forest** has no cycles either, and a forest DFS still needs the outer loop. The property doing the
work is *one route to each node*.

**You've already done this once.** In trees, LC 863 ("all nodes at distance K") had you build a
parent map and then BFS. The moment you added parent pointers, edges went both ways, the tree became
a graph, and a `visited` set appeared. Same move, every problem from here on.

---

## 7. Six warm-ups

`python3 gwarmups.py`. Each one carries a fact from above. Three are one-liners.

| # | Function | Carries |
|---|---|---|
| 1 | `degree(adj, u)` | what adjacency means |
| 2 | `edge_count(adj)` | the handshake lemma — `sum(deg) // 2` |
| 3 | `build_adj(n, edges)` | both directions, **and lonely nodes still get a key** |
| 4 | `component_of(adj, s)` | one traversal = one component |
| 5 | `is_tree(n, edges)` | F1 — count edges before you traverse |
| 6 | `is_bipartite(adj)` | F6 — the colour *is* the visited marker |

Numbers 3 and 6 carry the two bugs that will follow you all day: **a node in no edge still exists**,
and **the graph might be in several pieces**. The test cases are built to catch exactly those.

---

## 8. Ten questions

Cold, no scrolling up. Aim for 8.

1. A graph has 10 nodes and every node has degree 3. How many edges?
2. `n = 5`, `edges = [[0,1],[1,2]]`. How many connected components?
3. Most edges a simple undirected graph on `n` nodes can have?
4. `n = 6` and there are 6 edges. Could it be a tree? One line.
5. A 4×5 grid, 4 directions. What are `V` and `E`? Work `E` out, don't recall it.
6. Why is Kahn's first queue never empty on a DAG?
7. You flip every edge of a directed graph. Does the number of cycles change? The number of pieces?
8. For a 300×300 grid, which is bigger — `V` or `E`? By roughly how much?
9. You build an adjacency list from the edge list alone with a `defaultdict`. What breaks?
10. A tree DFS needs no `visited` set. What property of trees is that relying on?

### Answers

1. **15.** `Σdeg = 10 × 3 = 30 = 2E`.
2. **3** — `{0,1,2}`, `{3}`, `{4}`. Lonely nodes count.
3. **`n(n−1)/2`** — every pair, once.
4. **No.** A tree on 6 nodes has exactly 5 edges (F1); 6 edges means a cycle (F2). No traversal
   needed.
5. `V = 20`. `Σdeg = 4·20 − 2·4 − 2·5 = 62`, so `E = 31`.
6. **F4** — if every node had something pointing into it you could walk backwards forever, and with
   finitely many nodes that forces a repeat, i.e. a cycle.
7. **Neither changes** (F5). Which is exactly why the topological-sort length check can't catch
   reversed edges.
8. **`E`**, by about **2×** — `V = 90,000` and `E = 179,400`.
9. Any node appearing in **no edge** never becomes a key, so it's never visited and never counted.
10. **There's exactly one route between any two nodes.** ("No cycles" is a consequence, not the
    property — a forest has no cycles and still needs the outer loop.)

**Done with 1A when:** 8/10 here, and all six warm-ups passing.
---
---

# ═════════════ STAGE 1B — the algorithms, refresher ═════════════

You've written these before. This is a jog, not a lesson. Per algorithm: what it
does · the code · when to reach for it · the one gotcha · the cost.

**None of this is needed for your 30-day list** — `06-graphs.md` covers all 11 of
its graph problems. This is for the "what if the edges had weights?" follow-up.

---

## The frame — group 1 is one algorithm with different containers

Every shortest-path algorithm below is BFS with the queue swapped out:

| Weights | Container | Algorithm |
|---|---|---|
| all the same | FIFO queue | **BFS** |
| 0 or 1 | **deque** | **0-1 BFS** |
| any, non-negative | **min-heap** | **Dijkstra** |
| non-negative + a good guess | min-heap keyed on `cost + guess` | **A\*** |
| negative allowed | *no container* — just relax every edge, V−1 times | **Bellman-Ford** |
| all pairs, small V | *no container* — a V×V table | **Floyd-Warshall** |

That's the whole first group. Pick the row by looking at the weights.

Group 2 (MST, SCC, bridges, Euler) isn't about distance at all — it's about
structure: what connects, what's mutual, what's critical, what's traversable.

---

# Group 1 — shortest path

## Dijkstra

**Does:** cheapest path from one source, when weights differ but are all ≥ 0.

```python
def dijkstra(adj, src):                    # adj[u] = [(v, w), ...]
    dist = {src: 0}
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, INF):
            continue                        # stale copy, skip it
        for v, w in adj[u]:
            if d + w < dist.get(v, INF):
                dist[v] = d + w
                heapq.heappush(pq, (d + w, v))
    return dist
```

**Use when:** each edge has a cost — a price, a time, a distance.
**Gotcha:** Python has no decrease-key, so you push duplicates and skip stale
ones. Without that `continue` it still works, just does ~4× the expansions.
**Negative edge anywhere → use Bellman-Ford instead.**
**Cost:** O((V+E) log V).

---

## 0-1 BFS

**Does:** Dijkstra's job when the only weights are 0 and 1 — without the heap.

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

**Use when:** "you may break at most k walls", "moving is free, flipping costs 1".
Two costs only.
**Gotcha:** keep the `if ... < dist.get(v, INF)` guard. This is the one place
where "mark on enqueue and forget" from `06-graphs.md` does **not** apply — a
0-edge found later can genuinely improve a node you already queued.
**Cost:** O(V+E). No log — that's the point.

---

## Bellman-Ford

**Does:** shortest path when weights can be negative. No priority queue at all —
just relax every edge, V−1 times.

```python
def bellman_ford(n, edges, src):           # edges = [(u, v, w)]
    dist = [INF] * n
    dist[src] = 0
    for _ in range(n - 1):
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    neg_cycle = any(dist[u] + w < dist[v] for u, v, w in edges)
    return dist, neg_cycle
```

**Why V−1 rounds:** a shortest path is simple, so it has at most V−1 edges, and
each round extends every known route by one hop. **One more round that still
improves something proves a negative cycle** — that's the free detector.

**Use when:** negative weights, *or* any hard limit on the number of edges.
**Cost:** O(V·E).

### The variant that actually shows up — LC 787, "at most k stops"

k stops = k+1 edges, and by the rule above that's just **k+1 rounds**.

```python
def find_cheapest_price(n, flights, src, dst, k):
    dist = [INF] * n
    dist[src] = 0
    for _ in range(k + 1):
        prev = dist[:]                     # read from LAST round only
        nxt  = dist[:]
        for u, v, w in flights:
            if prev[u] + w < nxt[v]:
                nxt[v] = prev[u] + w
        dist = nxt
    return -1 if dist[dst] == INF else dist[dst]
```

**Gotcha — the one that bites everybody:** if you relax in place
(`dist[v] = min(dist[v], dist[u] + w)`), one round chains several edges and
spends more stops than you allowed. On LC 787's own example 1 that returns
**400 instead of 700**. Read from a copy of the previous round.

---

## Floyd-Warshall

**Does:** shortest path between *every* pair, in three nested loops.

```python
d = [[INF] * n for _ in range(n)]
for i in range(n):
    d[i][i] = 0
for u, v, w in edges:
    d[u][v] = min(d[u][v], w)

for k in range(n):                         # k FIRST — always
    for i in range(n):
        for j in range(n):
            d[i][j] = min(d[i][j], d[i][k] + d[k][j])
```

**Use when:** you need the whole distance matrix and V is small (≤ ~400).
**Gotcha:** `k` must be the **outermost** loop. Put it innermost and you read
values before they're finished — it returns `INF` for paths that plainly exist.
Mnemonic: *k is "which intermediates am I allowed to use so far", so the whole
table has to finish one level before anything uses the next.*
**Cost:** O(V³) time, O(V²) space. Negative edges fine; `d[i][i] < 0` means a
negative cycle.

---

## A\*

**Does:** Dijkstra, but the heap is keyed on `cost so far + a guess at what's left`.

```python
h = lambda p: abs(p[0] - t[0]) + abs(p[1] - t[1])   # Manhattan, on a grid
pq = [(h(s), 0, s)]
# ... same loop as Dijkstra, but push (g + h(v), g, v) and compare on g
```

**Use when:** the state space is far too big to enumerate and you have a cheap
lower bound on the remainder — sliding puzzles, map routing.
**Gotcha:** the guess must never *over*estimate (that's "admissible"), or the
answer stops being optimal. And return `g`, not the priority `g + h`.
**Reality check:** on a LeetCode grid it buys almost nothing — measured 1.0–1.5×
fewer expansions. It's a name to say, not code to write.
**Cost:** worst case the same as Dijkstra.

---

# Group 2 — structure

## Kruskal — minimum spanning tree

**Does:** cheapest set of edges that connects everything. **This is your DSU plus
`sorted()`** — the only one of these you can genuinely write cold today.

```python
def kruskal(n, edges):                     # edges = [(w, u, v)]
    dsu = DSU(n)
    total = used = 0
    for w, u, v in sorted(edges):          # sorting IS the algorithm
        if dsu.union(u, v):                # False = already joined, skip
            total += w
            used += 1
    return total if used == n - 1 else -1   # -1 = graph was disconnected
```

**Use when:** "minimum cost to **connect all** the points/nodes". The word is
*connect*, not *reach* — reaching is shortest path.
**Gotcha:** forget the `sorted()` and it's wrong ~40% of the time. Also check
`used == n-1`, or a disconnected graph silently returns a forest's weight.
**Cost:** O(E log E) — the sort dominates.

## Prim — the same job, growing one blob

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

**Prefer Prim** when the graph is dense and you'd rather not materialise and sort
every edge. **Cost:** O(E log V).

---

## Kosaraju — strongly connected components

**Does:** groups nodes that can all reach each other, in a *directed* graph.

Two DFS passes: one on `G` recording finish order, one on the **reversed** graph
in reverse finish order. Each outer call in pass 2 peels exactly one component.

```python
# pass 1: DFS on G, append u to `order` when u is finished
# pass 2: for s in reversed(order): DFS on G_reversed; everything you reach is one SCC
```

**Why it works, in one line:** reversing the edges keeps each component intact
but flips the arrows *between* components — so a reverse-DFS can't leak out.
**Use when:** "mutually reachable", "collapse the cycles then treat it as a DAG".
**Gotcha:** write it **iteratively** — SCC problems are the ones with big V.
Kosaraju over Tarjan: two plain DFS passes you can debug beats one clever one.
**Cost:** O(V+E).

---

## Tarjan — bridges (critical edges)

**Does:** finds edges whose removal disconnects the graph.

`disc[u]` = when DFS found u. `low[u]` = the earliest `disc` reachable from u's
subtree using at most one back edge. Then:

```
low[v] >  disc[u]   ->  edge (u,v) is a BRIDGE
low[v] >= disc[u]   ->  u is an ARTICULATION POINT (root needs 2+ children)
```

**Use when:** "critical connection", "single point of failure" (LC 1192).
**Gotcha:** skip the parent **edge**, not the parent **vertex** — carry the edge
id. With a doubled edge, skipping by vertex reports a bridge that isn't one.
**Sanity:** path `0—1—2` → both edges are bridges. Triangle → none.
**Cost:** O(V+E).

---

## Hierholzer — Eulerian path

**Does:** a trail using **every edge exactly once**.

```python
def find_itinerary(tickets):               # LC 332
    g = defaultdict(list)
    for a, b in sorted(tickets, reverse=True):
        g[a].append(b)                     # reverse sort so pop() gives smallest
    st, out = ['JFK'], []
    while st:
        while g[st[-1]]:
            st.append(g[st[-1]].pop())     # walk until stuck
        out.append(st.pop())               # stuck here -> this node is final
    return out[::-1]
```

**Exists when:** undirected — 0 or 2 odd-degree vertices. Directed — one vertex
with `out−in=1`, one with `in−out=1`, rest balanced.
**Gotcha:** record a node **only when it has no edges left** (on the way back up).
Append on the way down and a greedy dead-end strands you.
**Use when:** "use every ticket exactly once". Contrast with Hamiltonian (every
*vertex* once), which is NP-hard — saying that distinction is the point of the question.
**Cost:** O(E log E) (the sort).

---

## Six questions

1. Weights are all 0 or 1 — which algorithm, and what does it save?
2. Why does Dijkstra need non-negative weights?
3. LC 787 says "at most k stops" — how many Bellman-Ford rounds, and why?
4. Which loop is outermost in Floyd-Warshall, and what does `k` mean?
5. What's the one line that makes Kruskal correct?
6. Bridge vs articulation point — what changes in the test?

**Answers:** 1 — 0-1 BFS with a deque; drops the heap's log, O(V+E). 2 — it
settles a node the moment it's popped, assuming nothing later can be cheaper; a
negative edge breaks that. 3 — k+1, because k stops means k+1 edges and each
round adds one edge. 4 — `k`, meaning "intermediates allowed so far"; the whole
table must finish one level before using the next. 5 — `sorted(edges)`.
6 — `low[v] > disc[u]` for a bridge, `>=` for an articulation point.

---

## Appendix — five things that surprised me when I actually ran these

Skip unless curious. Each was measured, not recalled.

1. **"Dijkstra breaks on negative edges" is half true.** The lazy version above
   returns the *right* answer; only the variant with a `settled` set is wrong.
   But the lazy one quietly becomes SPFA and loses its complexity bound
   (measured up to 75× the expansions), and it never terminates on a negative
   cycle. So the advice stands — just for a different reason.
2. **A\* on an open grid saves nothing at all** (1.00×), because every cell lies
   on *some* shortest corner-to-corner path, so there's nothing to prune.
3. **Floyd's loop-order bug doesn't show up on a chain** `0→1→2→3` — that passes
   either way. The smallest real failure is `0→1, 1→3, 3→2`.
4. **LC 787's bug is reading your own writes**, not the missing copy — 7% of
   random cases, and 400-instead-of-700 on the sample.
5. **Unsorted Kruskal is wrong 40% of the time** on random graphs.

---

**Exit criterion for Stage 1B:** 5/6 on the questions, and `dijkstra`, `bfs01`,
`find_cheapest_price`, `kruskal` written in `gwarmups.py`. Then `gblock0.py`.
