# Block 8 — Weighted graphs · 75 min

Stage 1B gave you the algorithms. This block is where they meet real problems — and the first
question in every one of them is **"look at the weights."**

| LC | Problem | Freq | Algorithm |
|---|---|---|---|
| **399** | **Evaluate Division** | **50.0 ★** | DFS carrying a **product** — *not* Dijkstra |
| **787** | **Cheapest Flights Within K Stops** | **44.1 ★** | Bellman-Ford, `k+1` rounds |
| 1192 | Critical Connections | 40.2 | Tarjan bridges |
| 332 | Reconstruct Itinerary | 33.3 | Hierholzer |
| 1584 | Min Cost to Connect All Points | 29.1 | MST (Prim) |
| 778 | Swim in Rising Water | 29.1 | Dijkstra on a **max**, not a sum |
| 743 | Network Delay Time | 26.5 | textbook Dijkstra |
| 1631 | Path With Minimum Effort | 25.1 | same shape as 778 |
| 329 | Longest Increasing Path in a Matrix | 25.1 | DFS + memo on an implicit DAG |

All 61 checks pass with Block 7.

---

## First: read the weights

| The weights are… | Use | Cost |
|---|---|---|
| all equal | **BFS** (Block 2) | O(V+E) |
| 0 or 1 | **0-1 BFS**, a deque | O(V+E) |
| non-negative, differing | **Dijkstra**, a min-heap | O((V+E) log V) |
| any, no negative cycle | **Bellman-Ford** | O(V·E) |
| any + **"at most k edges"** | **Bellman-Ford, k+1 rounds** | O(k·E) |
| all pairs, V small | **Floyd-Warshall** | O(V³) |
| there's no cost to minimise at all | **plain DFS/BFS** | O(V+E) |

**That last row catches more people than any other.** LC 399 has numbers on the edges and is not a
shortest-path problem.

---

## 399 Evaluate Division ★ — weighted, but not Dijkstra

*"Given `a/b = 2.0`, `b/c = 3.0`, answer queries like `a/c`."*

**There is nothing to minimise.** Every path from `a` to `c` gives the *same* product — that's what
consistency of ratios means. So you just need *a* path, and plain DFS carrying a running product
does it.

```python
def calcEquation(self, equations, values, queries):
    adj = defaultdict(list)
    for (a, b), v in zip(equations, values):
        adj[a].append((b, v))
        adj[b].append((a, 1.0 / v))          # THE RECIPROCAL EDGE — half the problem

    def solve(src, dst):
        if src not in adj or dst not in adj:
            return -1.0                       # unknown variable
        if src == dst:
            return 1.0                        # but only because it IS in the graph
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

### The three traps, and they're all about the same line

```python
["a","a"]  where a IS in the graph      ->  1.0
["x","x"]  where x is NOT in the graph  ->  -1.0      <-- the one everybody misses
["a","e"]  where e is not in the graph  ->  -1.0
```

`x / x` is 1.0 **only if `x` is a known variable.** An unknown divided by itself is still unknown.
That's why the `src not in adj` check must come *before* the `src == dst` check.

**The reciprocal edge is the other half.** `a/b = 2.0` also tells you `b/a = 0.5`. Store both
directions or half your queries fail.

> **Say out loud:** *"There's no cost to minimise here — every path gives the same product — so this
> is plain traversal, not Dijkstra. Reaching for a heap would be a tell that I'd misread it."*

**Complexity:** `O(V + E)` per query, `O(Q · (V+E))` total. With `V ≤ 40` that's nothing. The
follow-up if queries are many: precompute all pairs with Floyd-Warshall, `O(V³)` once then `O(1)`
per query.

---

## 787 Cheapest Flights Within K Stops ★ — the round count *is* the constraint

*"Cheapest `src → dst` using at most `k` stops."*

**Why not Dijkstra:** Dijkstra settles a city the moment it pops it, assuming nothing cheaper can
arrive later. Here a *dearer* route may be the only one that fits the stop budget — so settling on
price alone is wrong.

**Bellman-Ford's invariant does the work for free:** after round `i`, `dist[v]` is the cheapest route
using **at most `i` edges**. And `k` stops = `k+1` edges. So run exactly `k+1` rounds.

```python
def findCheapestPrice(self, n, flights, src, dst, k):
    dist = [float('inf')] * n
    dist[src] = 0
    for _ in range(k + 1):
        prev = dist[:]                       # read from LAST round only
        nxt = dist[:]
        for u, v, w in flights:
            if prev[u] + w < nxt[v]:
                nxt[v] = prev[u] + w
        dist = nxt
    return -1 if dist[dst] == float('inf') else dist[dst]
```

### The killing bug: reading your own writes

Relax in place and one round chains several edges, spending more stops than you allowed:

```python
for _ in range(k + 1):
    for u, v, w in flights:
        dist[v] = min(dist[v], dist[u] + w)      # WRONG
```

**On LC 787's own example 1** — `n=4`, `flights=[[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]]`,
`src=0, dst=3, k=1`:

| | result |
|---|---|
| snapshot version | **700** ✓ |
| in-place version | **400** ✗ — it took `0→1→2→3`, which is *two* stops |

Measured across 2,789 random instances: snapshot **0 wrong**, in-place **191 wrong (7%)**. Seven
percent survives your hand tests and dies on the judge.

**`O(k · E)`.** State it that way — the constraint is literally the loop bound.

---

## 743 · 1631 · 778 — Dijkstra, three shapes

**743 Network Delay Time** is textbook: shortest path from `k` to everywhere, answer is the maximum.

```python
dist = {k: 0}; pq = [(0, k)]
while pq:
    d, u = heapq.heappop(pq)
    if d > dist.get(u, INF): continue        # stale entry
    for v, w in adj[u]:
        if d + w < dist.get(v, INF):
            dist[v] = d + w
            heapq.heappush(pq, (d + w, v))
return max(dist.values()) if len(dist) == n else -1
```

**`len(dist) == n` is the "some node unreachable" check.** Without it you return a number when the
answer is −1.

### The variation worth internalising: Dijkstra on a MAX

**1631 Path With Minimum Effort** — *"minimise the largest single step on the path."*
**778 Swim in Rising Water** — *"minimise the largest cell on the path."*

Same algorithm, one line changed. Instead of accumulating a **sum**, you accumulate a **max**:

```python
ne = max(e, abs(heights[nr][nc] - heights[r][c]))     # 1631
nt = max(t, grid[nr][nc])                             # 778
```

**Why Dijkstra still works:** its correctness needs the path cost to be **non-decreasing as you
extend the path**. `max` satisfies that just as `sum` does — adding an edge can never lower the
maximum. Say that; it's the whole justification, and it's the reason "minimise the maximum" problems
are a Dijkstra family and not something new.

(Both also solve by binary search on the answer + a reachability check — `O(mn log(range))`. Name it
as the alternative.)

---

## 1584 Min Cost to Connect All Points — MST

*"Cheapest set of edges connecting every point"* — the word is **connect**, not *reach*. Reaching is
shortest path; connecting is a spanning tree.

The graph is **complete** (`n²/2` edges, all Manhattan distances), so Prim beats Kruskal here: you
never materialise or sort the edge list.

```python
def minCostConnectPoints(self, points):
    n = len(points)
    seen = set()
    pq = [(0, 0)]
    total = 0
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

**`O(V² log V)`.** With `n ≤ 1000` that's fine. **Kruskal is the alternative** — sort all `n²/2`
edges, then union-find — and it's your Block 6 DSU plus `sorted()`, so you *can* write it. Prim is
just better on a dense graph.

**The invariant (the cut property):** for any split of the nodes into two sides, the cheapest edge
crossing that split is in some MST. Both algorithms are greedy applications of it.

---

## 1192 Critical Connections (HARD) — Tarjan bridges

*"Which edges, if removed, disconnect the network?"*

`disc[u]` = when DFS found `u`. `low[u]` = the earliest `disc` reachable from `u`'s subtree using at
most one back edge. Then `(u, v)` is a bridge iff **`low[v] > disc[u]`** — nothing in `v`'s subtree
can get back to `u` or above except through that edge.

```python
def criticalConnections(self, n, connections):
    adj = defaultdict(list)
    for i, (u, v) in enumerate(connections):
        adj[u].append((v, i))
        adj[v].append((u, i))                # carry the EDGE ID
    disc = [-1] * n; low = [0] * n; out = []; timer = [0]

    def dfs(u, pe):                          # pe = the edge we arrived on
        disc[u] = low[u] = timer[0]; timer[0] += 1
        for v, i in adj[u]:
            if i == pe:
                continue                     # skip the EDGE, not the vertex
            if disc[v] == -1:
                dfs(v, i)
                low[u] = min(low[u], low[v])
                if low[v] > disc[u]:
                    out.append([u, v])
            else:
                low[u] = min(low[u], disc[v])

    for s in range(n):
        if disc[s] == -1:
            dfs(s, -1)
    return out
```

**Skip the parent EDGE, not the parent VERTEX.** With two parallel edges between `u` and `v`,
skipping by vertex hides the second one — and two parallel edges mean *neither* is a bridge.
Carrying the edge id costs one `enumerate` and removes the whole bug class.

**`>` vs `>=` is two different problems:** `low[v] > disc[u]` finds bridges (cut *edges*);
`low[v] >= disc[u]` finds articulation points (cut *vertices*, with the root needing ≥2 children).

**Sanity anchors:** path `0—1—2` → both edges are bridges. Triangle → none, because every edge is on
a cycle. **O(V+E).**

*(At `n = 10⁵` the recursive version risks the stack. Mention it; an iterative Tarjan is a lot of
code for an interview and "I'd convert this to an explicit stack" is an acceptable answer.)*

---

## 332 Reconstruct Itinerary (HARD) — Hierholzer

*"Use every ticket exactly once, lexicographically smallest."*

**The greedy walk strands you.** From JFK you might take the alphabetically-first ticket into a
dead end while unused tickets remain elsewhere. Hierholzer fixes it by **recording a node only when
it has no unused edges left**:

```python
def findItinerary(self, tickets):
    g = defaultdict(list)
    for a, b in sorted(tickets, reverse=True):
        g[a].append(b)                       # reverse-sorted so pop() gives the smallest
    st, out = ['JFK'], []
    while st:
        while g[st[-1]]:
            st.append(g[st[-1]].pop())       # walk until stuck
        out.append(st.pop())                 # stuck here: this node is final
    return out[::-1]
```

**The case that proves it:** `[["JFK","KUL"],["JFK","NRT"],["NRT","JFK"]]`. Greedy takes JFK→KUL
first (K < N) and strands. Hierholzer produces `JFK NRT JFK KUL` — the dead end lands at the end of
the output and the loop gets spliced in front of it.

**Existence conditions** (the actual interview answer): a directed Eulerian *path* needs one vertex
with `out−in = 1` (start), one with `in−out = 1` (end), the rest balanced, and all edges in one
component.

**Contrast with Hamiltonian** — every *vertex* once, which is NP-hard. Saying that distinction is
the point of the question. **O(E log E)** (the sort).

---

## 329 Longest Increasing Path in a Matrix (HARD) — memo on an implicit DAG

Move only to strictly larger neighbours. **Strictly increasing means no cycles** — so the grid is
implicitly a DAG, and DFS + memo is safe with no `visited` set at all.

```python
def longestIncreasingPath(self, matrix):
    if not matrix or not matrix[0]:
        return 0
    m, n = len(matrix), len(matrix[0])
    memo = {}
    def dfs(r, c):
        if (r, c) in memo:
            return memo[(r, c)]
        best = 1
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < m and 0 <= nc < n and matrix[nr][nc] > matrix[r][c]:
                best = max(best, 1 + dfs(nr, nc))
        memo[(r, c)] = best
        return best
    return max(dfs(r, c) for r in range(m) for c in range(n))
```

**Why no `visited` set:** you can only move to strictly larger values, so you can never return to a
cell on the current path. The `memo` handles repetition *across* paths; acyclicity handles it
*within* one.

**`> ` not `>=`.** Equal neighbours would create a cycle and the whole argument collapses.

**O(m·n)** — each cell computed once. Without the memo it's exponential.

---

## Trap table

| Bug | Counterexample | Result |
|---|---|---|
| 399 reaching for Dijkstra | any | over-engineered; there's no cost to minimise |
| 399 missing the reciprocal edge | `a/b=2, query b/a` | −1.0, should be 0.5 |
| 399 `x/x` for an unknown `x` | `["x","x"]` | 1.0, should be −1.0 |
| 787 relaxing in place | LC sample 1 | 400, should be 700 (7% of cases) |
| 787 using Dijkstra on the bare city | any with a stop limit | wrong under the budget |
| 743 missing `len(dist) == n` | unreachable node | a number, should be −1 |
| Dijkstra with a `settled` set on a negative edge | `0→1(−1), 0→2(−2), 1→2(−2)` | −2, should be −3 |
| 1631/778 accumulating a sum | any | answers a different question |
| 1192 skipping the parent **vertex** | parallel edge | reports a bridge that isn't one |
| 1192 `>=` instead of `>` | path `0—1—2` | finds cut vertices, not cut edges |
| 332 appending on the way **down** | `JFK→KUL, JFK→NRT, NRT→JFK` | strands at KUL |
| 329 using `>=` | any plateau | infinite recursion |
| 329 without the memo | 200×200 | exponential |

---

## Exit criterion

**LC 399 cold**, then without looking:

1. Say why it isn't Dijkstra.
2. Say what `["x","x"]` returns for an unknown `x`, and why the checks must be in that order.
3. For 787, say why the round count is `k+1` and what relaxing in place returns on sample 1.

Then `python3 gblock8.py`.
