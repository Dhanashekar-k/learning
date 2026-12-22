# Block 2 — Grid BFS: shortest path and multi-source · 75 min

Block 1 didn't care what order it visited cells. **This block does.** The moment the answer is a
*distance*, the container stops being interchangeable: it must be a FIFO queue, and you must mark
cells at push time.

| LC | Problem | Freq | What it adds |
|---|---|---|---|
| 1091 | Shortest Path in Binary Matrix | 38.2 | 8-directional; distance in the tuple |
| **994** | **Rotting Oranges** | **73.9 ★** | multi-source; the `-1` case |
| 542 | 01 Matrix | 40.2 | multi-source, and *reversing the question* |
| 286 | Walls and Gates | 23.6 | multi-source, in place |
| 1162 | As Far from Land as Possible | 18.0 | multi-source **max** |
| 934 | Shortest Bridge | 25.1 | **two phases**: DFS then BFS |
| 1926 | Nearest Exit from Entrance | 20.0 | the goal is a *condition*, not a cell |
| 529 | Minesweeper | 25.1 | flood fill with a stopping rule |

All executed: 49/49 pass with Block 1.

---

## The pattern

**BFS gives you the shortest path in an unweighted graph, and nothing else does.** The reason is one
sentence:

> The queue holds nodes in non-decreasing distance order and spans at most two distinct distances at
> a time. So the first time you pop a cell, its recorded distance is the smallest possible.

Every edge costs 1, so FIFO order *is* distance order — the queue is a sorted-by-distance list you
get for free. That is why BFS needs no heap, and exactly what breaks when weights differ (Block 8).

```python
q = deque([(sr, sc, 0)])          # carry the distance in the tuple
seen = {(sr, sc)}
while q:
    r, c, d = q.popleft()         # popLEFT. pop() turns this into DFS and the answer is wrong.
    for dr, dc in D4:
        nr, nc = r + dr, c + dc
        if 0 <= nr < m and 0 <= nc < n and passable(nr, nc) and (nr, nc) not in seen:
            seen.add((nr, nc))    # mark at PUSH time
            q.append((nr, nc, d + 1))
```

**Two ways to carry the distance,** and knowing both saves you from the off-by-one below:

- **In the tuple** — `(r, c, d)`. Always correct, no counter to get wrong. Prefer this.
- **Level by level** — `for _ in range(len(q))`, incrementing a counter each round. Needed when you
  want to do something per level. `len(q)` is evaluated exactly once, when `range` is built.

---

## 1091 Shortest Path in Binary Matrix

Same skeleton, three changes: **8 directions**, distance counts *cells* not steps (so it starts at
1), and both endpoints must be open.

```python
D8 = tuple((a, b) for a in (-1,0,1) for b in (-1,0,1) if (a, b) != (0,0))

def shortestPathBinaryMatrix(self, grid):
    n = len(grid)
    if grid[0][0] or grid[n-1][n-1]:            # either end blocked -> impossible
        return -1
    q = deque([(0, 0, 1)])                      # starts at 1: the path INCLUDES the start cell
    seen = {(0, 0)}
    while q:
        r, c, d = q.popleft()
        if r == n-1 and c == n-1:
            return d
        for dr, dc in D8:
            nr, nc = r+dr, c+dc
            if 0 <= nr < n and 0 <= nc < n and not grid[nr][nc] and (nr, nc) not in seen:
                seen.add((nr, nc))
                q.append((nr, nc, d+1))
    return -1
```

**Why 8 directions matters.** `[[0,1],[1,0]]` is the minimal grid where it changes the answer:
4-directional returns **−1**, 8-directional returns **2**. If you paste your Block 1 `D4` here you
get a wrong answer on the very first sample.

**`[[0]]` returns 1**, not 0 — the start cell counts. The early return handles it because the
dequeue check fires immediately.

---

## 994 Rotting Oranges ★ — multi-source

**The whole idea: seed every source at distance 0 before the loop starts.** Then the single-source
proof applies unchanged to a virtual "super source" joined to all of them by free edges — so the
first time a cell is popped, its distance is the minimum over *all* sources.

Without this you'd BFS from each rotten orange separately: `O(k · mn)`. With it, one pass, `O(mn)`.

```python
def orangesRotting(self, grid):
    m, n = len(grid), len(grid[0])
    q = deque((r, c, 0) for r in range(m) for c in range(n) if grid[r][c] == 2)
    fresh = sum(row.count(1) for row in grid)
    t = 0
    while q:
        r, c, t = q.popleft()
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == 1:
                grid[nr][nc] = 2
                fresh -= 1
                q.append((nr, nc, t + 1))
    return -1 if fresh else t
```

**Why the last popped `t` is the answer:** pops happen in non-decreasing distance order, so the
final one is the maximum. No counter, so no off-by-one is possible.

### The off-by-one, and why I'm showing you the version that can't have it

The common write-up counts levels:

```python
while q:                      # <-- WRONG
    minutes += 1
    for _ in range(len(q)):
        ...
```

The number of levels is `max_distance + 1` — the last pass processes the deepest cells and produces
nothing, but still increments. Measured:

| input | correct | `while q:` |
|---|---|---|
| `[[2]]` | 0 | **1** |
| `[[0,2]]` | 0 | **1** |
| `[[2,1,1],[1,1,0],[0,1,1]]` | 4 | **5** |

**`while q and fresh:` fixes it** — it stops the moment nothing is left to rot. But `minutes - 1`
does **not**: on `[[2]]` that returns −1, which collides with the "impossible" sentinel.

**Four cases to dry-run every time:** `[[2]]` → 0 · `[[0]]` → 0 · `[[1]]` → −1 · `[[0,2]]` → 0.

---

## 542 · 286 · 1162 — the same algorithm three times

Once you have multi-source BFS, these are free. The only skill is **noticing which cells are the
sources**, and it's often the *opposite* of what the question names.

### 542 01 Matrix — reverse the question

*"For each cell, the distance to the nearest 0."* The naive read: BFS from every `1`. That's
`O((mn)²)`.

**Flip it: seed every `0` and let them spread.** Instead of "how far is the nearest 0 from me", ask
"how far have the 0s travelled". Same answer, one pass.

```python
def updateMatrix(self, mat):
    m, n = len(mat), len(mat[0])
    dist = [[-1]*n for _ in range(m)]
    q = deque()
    for r in range(m):
        for c in range(n):
            if mat[r][c] == 0:
                dist[r][c] = 0
                q.append((r, c))
    while q:
        r, c = q.popleft()
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < m and 0 <= nc < n and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                q.append((nr, nc))
    return dist
```

`dist == -1` doubles as the visited marker — one structure, so the two can't disagree.

### 286 Walls and Gates — identical, mutated in place

Seed every gate (`0`), spread into every `INF` (`2**31 - 1`), skip walls (`-1`). Same six lines.

### 1162 As Far from Land as Possible — the max, not the min

Seed all land, spread over water, and the answer is the **last level reached**. Two guards worth
having:

```python
if len(q) == 0 or len(q) == n * n:
    return -1               # all water, or all land
```

Here counting levels is natural, and starting `d = -1` before the loop makes it come out right
(the first round processes the sources themselves, which are at distance 0).

---

## 934 Shortest Bridge — two phases

*"Two islands. Flip the fewest 0s to connect them."*

**Phase 1 is DFS, phase 2 is BFS, and mixing them up is the problem.** You need to *find* one island
(order irrelevant → DFS) and then measure the *distance* from all of it (order is the answer → BFS).

```python
def shortestBridge(self, grid):
    n = len(grid)
    sr = sc = 0
    for r in range(n):
        for c in range(n):
            if grid[r][c]:
                sr, sc = r, c; break
        else:
            continue
        break

    q = deque()
    st = [(sr, sc)]; grid[sr][sc] = 2
    while st:                                    # PHASE 1: paint island A, collect its cells
        r, c = st.pop()
        q.append((r, c))
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 1:
                grid[nr][nc] = 2
                st.append((nr, nc))

    d = 0
    while q:                                     # PHASE 2: multi-source BFS out of ALL of A
        for _ in range(len(q)):
            r, c = q.popleft()
            for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
                nr, nc = r+dr, c+dc
                if 0 <= nr < n and 0 <= nc < n:
                    if grid[nr][nc] == 1:        # reached island B
                        return d
                    if grid[nr][nc] == 0:
                        grid[nr][nc] = 2
                        q.append((nr, nc))
        d += 1
    return -1
```

**Every cell of island A is a source.** BFS from one cell of A would measure from the wrong place.
And note phase 1 fills the queue that phase 2 consumes — the two phases share one container.

---

## 1926 Nearest Exit — the goal is a condition

The target isn't a specific cell; it's *"any empty border cell that isn't the entrance"*. So you
test the condition when you **generate** a neighbour, not when you pop it:

```python
if 0 <= nr < m and 0 <= nc < n and maze[nr][nc] == '.':
    if nr in (0, m-1) or nc in (0, n-1):
        return d + 1                     # it's an exit — return immediately
    maze[nr][nc] = '+'
    q.append((nr, nc, d + 1))
```

**The entrance never counts, even though it's usually on the border.** Mark it `'+'` before the loop
and never test it. On `[["."],["+"]]`-style inputs where the only empty cell *is* the entrance, the
answer is **−1**.

---

## 529 Minesweeper — flood fill that knows when to stop

Flood fill, but a cell that touches a mine gets a **digit and stops spreading**. Only blank cells
(`'B'`) keep the flood going.

```python
if mines:
    board[r][c] = str(len(mines))        # a number: STOP, do not expand
else:
    board[r][c] = 'B'
    for dr, dc in D8:                    # blank: keep spreading
        ...
```

Clicking a mine → `'X'`, return immediately. 8 directions, both for counting mines and for
spreading. The `if board[r][c] != 'E': continue` guard at the top of the pop handles duplicates in
the stack.

---

## Trap table

| Bug | Counterexample | Result |
|---|---|---|
| `q.pop()` instead of `q.popleft()` | any shortest-path grid | DFS order — distances are wrong |
| `list.pop(0)` as the queue | large grid | O(n) per pop; measured 28× slower on trees |
| level counter with plain `while q:` | `[[2]]` | 1, should be 0 |
| "fixing" it with `minutes - 1` | `[[2]]` | −1, collides with the impossible case |
| `D4` on LC 1091 | `[[0,1],[1,0]]` | −1, should be 2 |
| 1091 starting the distance at 0 | `[[0]]` | 0, should be 1 |
| 542 BFS from every `1` | 300×300 | `O((mn)²)` — TLE |
| 934 BFS from one cell of island A | any 2-island grid | measures from the wrong place |
| marking visited on **dequeue** | a grid | correct, but ~2× the pushes |
| unguarded `dist[v] = dist[u] + 1` on dequeue | 1×3 open grid | all distances wrong |
| 1926 treating the entrance as an exit | `[["."]]` | 0, should be −1 |

---

## Exit criterion

**LC 994 cold, using the distance-in-the-tuple version**, then answer without looking:

1. Why does the last popped `t` equal the answer?
2. What does `while q:` alone return on `[[2]]`, and why?
3. Why is BFS required here and DFS actively wrong?

Then `python3 gblock2.py`.
