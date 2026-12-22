# Block 7 — Implicit graphs and state spaces · 75 min

In every block so far the graph was handed to you — as a grid, a matrix, an edge list. Here **the
graph is never built**. Neighbours are *computed on demand* from the node itself, and the whole
skill is deciding what a node is.

**Word Ladder is #5 of every graph problem Amazon asks (68.3).** This block also holds the two
widened-state problems, which are the ones Block 0's Trap A was training you for.

| LC | Problem | Freq | The node is |
|---|---|---|---|
| **127** | **Word Ladder** | **68.3 ★** | a word — with the bucket trick |
| 433 | Minimum Genetic Mutation | 25.1 | a gene string — the *same* algorithm |
| 752 | Open the Lock | 41.4 | a 4-digit state; deadends pre-seeded |
| 909 | Snakes and Ladders | 41.4 | one integer — flatten the board |
| 815 | Bus Routes | 36.7 | a **route**, not a stop |
| 1129 | Alternating Colors | 26.5 | **(node, colour of last edge)** |
| 1293 | Obstacle Elimination | 27.8 | **(r, c, obstacles used)** |
| 1197 | Minimum Knight Moves | 15.7 | a square on an infinite board |
| 126 | Word Ladder II | 44.1 | a word + a parent map |

All 61 checks pass with Block 8.

---

## The pattern

Same BFS as Block 2. Only the neighbour function changes:

```python
seen = {start}
q = deque([(start, 0)])
while q:
    state, d = q.popleft()
    if state == goal:
        return d
    for nxt in neighbours(state):        # COMPUTED, not looked up
        if nxt not in seen:
            seen.add(nxt)
            q.append((nxt, d + 1))
```

**Two things are different from a grid, and both cost you if you miss them:**

1. **You have to compute `V` and `E` yourself.** Nobody tells you the state space is 10⁴ (LC 752) or
   5,001 (LC 127). Work it out before you claim a complexity.
2. **The neighbour function has its own cost, and it multiplies in.** On a grid it's four additions.
   Here it can be `O(V·L)` — and that, not the traversal, is what times out.

---

## 127 Word Ladder ★ — the bucket is the algorithm

*"Shortest transformation from `beginWord` to `endWord`, changing one letter at a time, every
intermediate in the word list."*

**The naive neighbour test is what kills you.** For each word, compare against every other word:
`O(V² · L)` = 5000² × 10 = **2.5×10⁸ character comparisons**. That's the TLE.

**The fix: wildcard buckets.** Two words are neighbours iff they share a pattern with one position
blanked. So precompute `"h*t" → [hot, hat, hit]` once:

```python
def ladderLength(self, beginWord, endWord, wordList):
    ws = set(wordList)
    if endWord not in ws:
        return 0

    buckets = defaultdict(list)
    for w in ws | {beginWord}:
        for i in range(len(w)):
            buckets[w[:i] + '*' + w[i+1:]].append(w)

    seen = {beginWord}
    q = deque([(beginWord, 1)])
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

**Complexity, said properly:** building is `O(V · L²)` (each of `V` words makes `L` patterns, each
`L` long). Lookups are `O(1)`. So the whole thing is `O(V · L²)` ≈ 5×10⁵ — instant.

**Quote the total, not just the traversal.** "It's O(V+E)" is the answer that gets you a follow-up
question, because it hides the construction cost that *is* the problem.

**The length starts at 1** — LC counts words in the sequence, not transformations.
**Check `endWord in wordList` first**, or you BFS the entire space and return 0 the slow way.

### On bidirectional BFS: name it, don't write it

The theory is real — `b^d` becomes `2·b^(d/2)`. But at LC 127's actual constraints
(`wordList ≤ 5000`, `L ≤ 10`) plain BFS with buckets runs in **0.046 seconds**. Bidirectional
doubles the code and adds two failure modes (forgetting to always expand the smaller frontier;
checking membership in the wrong order) for zero benefit.

> **Say:** *"Bidirectional BFS would take this from b^d to 2·b^(d/2). At n ≤ 5000 the buckets
> already make it instant, so I'll write the simple one and mention bidirectional as the follow-up."*

Naming it and declining it scores better than writing it and getting the frontier swap wrong.

---

## 433 Minimum Genetic Mutation — the same problem, free

Eight characters, alphabet `ACGT`. The state space is so small you can generate neighbours directly
instead of bucketing:

```python
for i in range(len(g)):
    for ch in "ACGT":
        nxt = g[:i] + ch + g[i+1:]
        if nxt in bank_set and nxt not in seen:
            ...
```

`8 positions × 4 letters = 32` neighbours per node, max 10 nodes. **Recognise it as Word Ladder and
you've already solved it.** The only differences: distance starts at 0 (mutations, not words), and
"unreachable" is `-1` not `0`.

---

## 752 Open the Lock — seed the blockers into `visited`

State space is exactly **10⁴**. Each state has 8 neighbours (4 wheels × 2 directions, wrapping).

**The trick worth keeping: put the deadends straight into `seen` before the loop.** One line, and it
removes a branch from inside the loop:

```python
dead = set(deadends)
if "0000" in dead: return -1              # the start itself can be blocked
if target == "0000": return 0             # and you may already be there
seen = set(dead) | {"0000"}
```

**Both guards are needed** and both are separate LC test cases. Wrapping is `(int(s[i]) + delta) % 10`
— `%` handles 9→0 and 0→9 in one expression.

---

## 909 Snakes and Ladders — flatten to one integer

The board is 2D but **a node is a single square number `1..n²`**. Carrying `(r, c)` makes the
`+1..+6` moves painful; carrying the number makes them trivial.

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

**You follow at most ONE jump.** Landing on a ladder that delivers you onto a snake does not chain —
the problem says so explicitly, and chaining is the classic wrong answer.

---

## 815 Bus Routes — the node is a route

*"Fewest buses from `source` to `target`."* Everything in the statement is about **stops**, but
**the answer counts buses**, so one BFS level must equal one bus. That forces the node to be a
route.

```python
def numBusesToDestination(self, routes, source, target):
    if source == target:
        return 0
    stop2routes = defaultdict(list)
    for i, r in enumerate(routes):
        for s in r:
            stop2routes[s].append(i)
    if source not in stop2routes or target not in stop2routes:
        return -1

    seen_routes, seen_stops = set(), {source}
    q = deque([(source, 0)])
    while q:
        stop, buses = q.popleft()
        for ri in stop2routes[stop]:
            if ri in seen_routes:
                continue
            seen_routes.add(ri)                   # a route is boarded at most once
            for s in routes[ri]:
                if s == target:
                    return buses + 1
                if s not in seen_stops:
                    seen_stops.add(s)
                    q.append((s, buses + 1))
    return -1
```

**The `stop → routes` index is the equivalent of the wildcard bucket.** Without it you'd build
route-to-route adjacency by comparing every pair of routes for a shared stop: `O(R² · L)` — the TLE.

**Two visited sets, and both are needed:** routes (so you never board a bus twice) and stops (so you
never enqueue a stop twice). **`source == target` returns 0** — you take no bus at all.

---

## 1129 and 1293 — the widened state

**This is Block 0's Trap A, and it's what these two are testing.**

### 1129 Shortest Path with Alternating Colors

Arriving at node `v` on a **red** edge and arriving on a **blue** edge are different situations —
different edges are legal next. So the node is `(v, colour of the edge I arrived on)`, and `V`
doubles.

```python
adj = {0: defaultdict(list), 1: defaultdict(list)}      # 0 = red, 1 = blue
for u, v in redEdges:  adj[0][u].append(v)
for u, v in blueEdges: adj[1][u].append(v)

ans = [-1] * n
seen = {(0, 0), (0, 1)}                                 # start, "arrived by either colour"
q = deque([(0, 0, 0), (0, 1, 0)])
while q:
    u, col, d = q.popleft()
    if ans[u] == -1:
        ans[u] = d                                      # first time we reach u, by ANY colour
    nxt = 1 - col                                       # must alternate
    for v in adj[nxt][u]:
        if (v, nxt) not in seen:
            seen.add((v, nxt))
            q.append((v, nxt, d + 1))
```

**Two seeds**, because from node 0 you may leave on either colour. **`seen` holds pairs.** And
`ans[u]` is written only on the first arrival, which by BFS order is the shortest.

### 1293 Shortest Path in a Grid with Obstacles Elimination

*"You may remove at most `k` obstacles."* Arriving at a cell with 2 removals spent versus 4 spent are
different situations. Node = `(r, c, used)`.

```python
if k >= m + n - 2:
    return m + n - 2                     # enough budget to walk the straight line

seen = {(0, 0, 0)}
q = deque([(0, 0, 0, 0)])                # r, c, used, dist
while q:
    r, c, used, d = q.popleft()
    if r == m-1 and c == n-1:
        return d
    for dr, dc in D4:
        nr, nc = r+dr, c+dc
        if 0 <= nr < m and 0 <= nc < n:
            nu = used + grid[nr][nc]     # stepping on a wall spends one
            if nu <= k and (nr, nc, nu) not in seen:
                seen.add((nr, nc, nu))
                q.append((nr, nc, nu, d + 1))
```

**Key `seen` on the triple.** Key it on `(r, c)` alone and you discard the route that arrived with
budget to spare — a wrong answer with no error. State space `m · n · (k+1)`.

**The `k >= m+n-2` short-circuit** isn't just an optimisation: it caps the state space so the general
case stays small.

---

## 1197 Minimum Knight Moves — an infinite board

There are no bounds, so **you** have to supply them or BFS runs forever.

**Two moves make it tractable:**

1. **Symmetry:** `x, y = abs(x), abs(y)`. The knight graph is symmetric in all four quadrants, so
   solving the first quadrant solves all of them.
2. **A generous box:** allow coordinates in `[-2, x+2] × [-2, y+2]`. The slack matters — the optimal
   path genuinely dips slightly negative near the origin, so clamping at 0 gives a wrong answer.

`(0,0)` → 0, `(1,1)` → 2 (not 1 — no single knight move covers it), `(2,1)` → 1.

---

## 126 Word Ladder II (HARD) — BFS, then rebuild

*"Return **all** shortest sequences."* Two phases, and merging them is the mistake.

**Phase 1: BFS level by level**, recording for each word the set of words it can be reached from **at
the shortest distance**. Stop at the end of the level where `endWord` first appears.

**Phase 2: walk the parent map backwards** from `endWord` to `beginWord`, collecting every path.

```python
parents = defaultdict(set)
cur, seen, found = {beginWord}, {beginWord}, False
while cur and not found:
    nxt = set()
    for w in cur:
        for i in range(len(w)):
            for nb in buckets[w[:i]+'*'+w[i+1:]]:
                if nb in seen:
                    continue                     # already at an equal-or-shorter distance
                parents[nb].add(w)
                nxt.add(nb)
                if nb == endWord:
                    found = True
    seen |= nxt                                  # mark the WHOLE LEVEL at once
    cur = nxt
```

**`seen |= nxt` after the level, not inside it.** Marking a word visited mid-level would hide *other*
equally-short parents, and you'd return only some of the paths. That is the bug in this problem.

---

## Trap table

| Bug | Counterexample | Result |
|---|---|---|
| 127 comparing every word pair | 5,000 words | `O(V²·L)` = 2.5×10⁸ — TLE |
| 127 not checking `endWord in wordList` first | `["hot","dog"]` | full BFS, then 0 |
| 127 starting the count at 0 | any | off by one |
| 752 not checking `"0000" in deadends` | `deadends=["0000"]` | wrong answer |
| 752 not checking `target == "0000"` | `target="0000"` | wrong answer |
| 909 chaining jumps | ladder onto a snake | wrong answer |
| 909 carrying `(r,c)` instead of the number | — | the +1..+6 moves get painful |
| 815 BFS over stops | any | counts stops, not buses |
| 815 building route-to-route adjacency | `R = 500` | `O(R²·L)` — TLE |
| 815 missing `source == target` | same stop | 1, should be 0 |
| 1129 `seen` on the bare node | any alternating input | prunes the path you needed |
| 1293 `seen` on `(r, c)` | any with obstacles | discards the route with budget left |
| 1197 clamping coordinates at 0 | `(1,1)` | wrong — the path dips negative |
| 126 marking visited mid-level | `hit→cog` | returns only some shortest paths |

---

## Exit criterion

**LC 127 cold with the wildcard buckets**, then without looking:

1. Say what the buckets replace and what the naive version costs.
2. Say whether bidirectional BFS is worth writing here, and why.
3. For 1293, say what the node is and what breaks if you key `seen` on `(r, c)`.

Then `python3 gblock7.py`.
