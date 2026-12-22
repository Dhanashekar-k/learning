# Block 3 — DFS on general graphs · 60 min

Blocks 1–2 were grids, where the graph is implicit and the neighbours are arithmetic. Now the graph
arrives as an **adjacency list, a matrix, or an edge list**, and three new things appear:
disconnected pieces, cycles, and directed edges.

| LC | Problem | Freq | What it adds |
|---|---|---|---|
| 547 | Number of Provinces | 50.7 | matrix input → forced O(V²) |
| 323 | Connected Components | 34.2 | edge list → build the adjacency list |
| 1971 | Find if Path Exists | 30.2 | plain reachability |
| 841 | Keys and Rooms | 29.1 | reachability from a fixed start |
| 133 | Clone Graph | 39.5 | the old→new map that doubles as visited |
| 785 | Is Graph Bipartite | 34.2 | carry a **colour**; colour *is* visited |
| 886 | Possible Bipartition | 18.0 | 785 in different clothes |
| 802 | Find Eventual Safe States | 35.1 | **three colours** — the real one |
| 2316 | Count Unreachable Pairs | 27.8 | component **sizes**, then arithmetic |
| 997 | Find the Town Judge | 18.0 | degree counting, no traversal |
| 261 | Graph Valid Tree | 7.2 | F1 — count edges before you traverse |

All 48 checks pass.

---

## The pattern

```python
adj = {i: [] for i in range(n)}        # every node a key, even lonely ones
for u, v in edges:
    adj[u].append(v)
    adj[v].append(u)                   # drop for directed

seen = set()
for s in range(n):                     # THE OUTER LOOP — the graph may be in pieces
    if s in seen:
        continue
    # ... a new component starts here ...
    st = [s]; seen.add(s)
    while st:
        u = st.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                st.append(v)
```

**Two things this block is really about:**

1. **The outer loop.** One traversal reaches one component. If the answer is "how many pieces", the
   `count += 1` goes in the *outer* loop.
2. **`{i: [] for i in range(n)}`, not a bare `defaultdict`.** A node in no edge never becomes a key,
   so it's never visited and never counted. `count_components(4, [])` must return **4**.

---

## 547 Number of Provinces — the input picks the representation

You're handed an `n × n` matrix, so finding one node's neighbours means scanning a whole row.

```python
def findCircleNum(self, isConnected):
    n = len(isConnected)
    seen = set(); count = 0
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

**Complexity: O(V²), and it is not your fault.** At `n = 200` that's 40,000 matrix reads *even if
the graph has no edges at all*. Say it out loud: *"the input is an adjacency matrix, so the
traversal is O(n²) — that's the input format, not my algorithm."* Converting to an adjacency list
first also costs O(n²) and buys nothing.

This is the single most useful sentence in the block, and your own note on 547 gets it right.

---

## 323 · 1971 · 841 — reachability, three dressings

**323 Connected Components** is the template verbatim, with `count += 1` in the outer loop.
`count_components(4, [])` → **4**.

**1971 Find if Path Exists** — one traversal from `source`, stop early at `destination`. Guard
`source == destination` first: `n=1, edges=[]` must return `True`.

**841 Keys and Rooms** — the "edges" are the key lists. Start at room 0, collect keys, and the
answer is `len(seen) == len(rooms)`.

```python
def canVisitAllRooms(self, rooms):
    seen = {0}; st = [0]
    while st:
        for k in rooms[st.pop()]:
            if k not in seen:
                seen.add(k); st.append(k)
    return len(seen) == len(rooms)
```

No outer loop here — the question is specifically "can I reach everything **from room 0**", which is
one traversal by definition.

---

## 133 Clone Graph — the map *is* the visited set

You need a copy of every node with the same edges and no shared objects. The trick: a dict from
**old node → new node**. It answers "have I cloned this?" and "what did I clone it to?" at once.

```python
def cloneGraph(self, node, old2new=None):
    if node is None:
        return None
    if old2new is None:
        old2new = {}
    if node in old2new:
        return old2new[node]

    copy = Node(node.val)
    old2new[node] = copy                          # REGISTER BEFORE RECURSING
    copy.neighbors = [self.cloneGraph(n, old2new) for n in node.neighbors]
    return copy
```

**The ordering is the entire problem.** Register the copy in the map *before* you recurse into the
neighbours. Do it after, and on any cycle — say `1—2—3—4—1` — you recurse forever and get a
`RecursionError`. Verified: register-before terminates and produces an identical graph;
register-after does not terminate.

**`node is None` must be handled** — LC passes an empty graph. And a single node with no neighbours
must come back with an empty list, not a reference to the original's.

---

## 785 / 886 Bipartite — the colour is the visited marker

*"Split the nodes into two groups so every edge crosses between them."*

From Stage 1A F6: **bipartite ⟺ no odd cycle**. Walking a cycle flips your colour each step, so
coming back to your start with the same colour needs an even number of steps.

```python
def isBipartite(self, graph):
    color = {}
    for s in range(len(graph)):                    # DISCONNECTED — loop over all
        if s in color:
            continue
        color[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for v in graph[u]:
                if v not in color:
                    color[v] = color[u] ^ 1        # ^1 flips 0<->1
                    q.append(v)
                elif color[v] == color[u]:
                    return False                   # same colour on an edge -> odd cycle
    return True
```

**One dict, not a set plus a dict.** `color` answers both "seen it?" and "which side?" — so they
can't disagree. That's decision 3 of Block 0 done right.

**886 Possible Bipartition** is the same code with the graph built from `dislikes` and nodes numbered
`1..n`. The recognition is the point: *"two groups, and these pairs can't share one"* is bipartite.

---

## 802 Find Eventual Safe States — the real three-colour problem

*"A node is safe if every path from it ends at a terminal node."* Equivalently: **safe = cannot
reach a cycle.**

This is the one place in the block where a plain `visited` set genuinely cannot work, because you
need to distinguish two different kinds of "I've seen this":

| Colour | Means |
|---|---|
| `WHITE` | untouched |
| `GREY` | **on the current path right now** |
| `BLACK` | finished, and proven safe |

```python
WHITE, GREY, BLACK = 0, 1, 2

def eventualSafeNodes(self, graph):
    n = len(graph)
    color = [WHITE] * n

    def dfs(u):
        if color[u] != WHITE:
            return color[u] == BLACK        # GREY -> we looped -> unsafe
        color[u] = GREY
        for v in graph[u]:
            if not dfs(v):
                return False
        color[u] = BLACK
        return True

    return [i for i in range(n) if dfs(i)]
```

**Why a `seen` set gives a false positive.** The minimal case is a **diamond**:

```
0 → 1 → 3
0 → 2 → 3          four nodes, four edges, obviously acyclic
```

A `seen`-only check visits `0, 1, 3`, backs up to `2`, finds `3` already seen, and reports a cycle.
`GREY` is what tells you "already visited" from "currently being visited."

**Self-loop `0 → 0` is a cycle** and comes out unsafe — worth checking, it's the smallest case.

The equivalent solution is Kahn's on the **reversed** graph: peel nodes with out-degree 0. Both are
O(V+E); the three-colour version is fewer lines.

---

## 2316 Count Unreachable Pairs — sizes, then arithmetic

Find each component's size, then count cross-component pairs. The neat way avoids `n²`:

```python
ans = 0; done = 0
for each component of size sz:
    ans += sz * done          # pair this one with everything counted so far
    done += sz
```

Each unordered cross pair is counted exactly once, at the moment the later component is found.
`n = 2, edges = []` → 1.

**The pattern to keep: run the traversal to get component *sizes*, then do arithmetic.** Several
problems are shaped like this (947 in Block 6 is another).

---

## 997 Find the Town Judge — no traversal at all

The judge trusts nobody and everybody trusts them: **out-degree 0, in-degree n−1.** One counter:

```python
def findJudge(self, n, trust):
    score = [0] * (n + 1)
    for a, b in trust:
        score[a] -= 1                # a trusts someone
        score[b] += 1                # someone trusts b
    for i in range(1, n + 1):
        if score[i] == n - 1:
            return i
    return -1
```

`n=1, trust=[]` → **1**. The `score[i] == n-1` test can only be satisfied by out-degree 0 *and*
in-degree n−1, since every trust relation moves the score by exactly ±1.

**Reach for degree counting before a traversal when the question is about in/out counts.**

---

## 261 Graph Valid Tree — Stage 1A F1, and nothing else

A tree is connected **and** acyclic **and** has exactly `n−1` edges — and any two of those imply the
third. So take the two that are cheapest:

```python
def validTree(self, n, edges):
    if len(edges) != n - 1:              # one comparison, no traversal
        return False
    adj = {i: [] for i in range(n)}
    for u, v in edges:
        adj[u].append(v); adj[v].append(u)
    seen = {0}; st = [0]
    while st:
        u = st.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v); st.append(v)
    return len(seen) == n
```

**You never need a cycle detector here.** The edge count rules cycles out for you.

**The case that kills "just check `E == n-1`":** `n = 4, edges = [[0,1],[1,2],[2,0]]`. Three edges,
four nodes — the count passes — but it's a triangle plus an orphan. The traversal from 0 reaches 3
nodes, not 4. **False.**

---

## Trap table

| Bug | Counterexample | Result |
|---|---|---|
| `defaultdict` built only from edges | `n=4, edges=[]` | 0 components, should be 4 |
| `count += 1` in the inner loop | any component with ≥2 nodes | counts nodes, not components |
| no outer loop | disconnected graph | only the first component |
| 785 without the outer loop | one bipartite piece + one triangle | `True`, should be `False` |
| 802 with a plain `visited` set | diamond `0→1→3`, `0→2→3` | reports a cycle on a DAG |
| 133 registering the copy **after** recursing | any cycle | `RecursionError` |
| 133 not handling `None` | `[]` | crash |
| 261 checking only `E == n-1` | `n=4, [[0,1],[1,2],[2,0]]` | `True`, should be `False` |
| undirected cycle check with no `parent` | one edge `0—1` | `True`, should be `False` |
| 547 claiming "O(V+E), fast for sparse" | any | it's O(V²) — the input is a matrix |

---

## Exit criterion

**Write the three-colour directed cycle check cold**, then answer without looking:

1. Draw the minimal DAG on which a plain `visited` set falsely reports a cycle.
2. Say why LC 547 is O(V²) and whether you can do better.
3. Say what `count_components(4, [])` returns and why a `defaultdict` gets it wrong.

Then `python3 gblock3.py`.
