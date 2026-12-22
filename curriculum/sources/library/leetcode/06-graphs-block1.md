# Block 1 — Grid flood fill · 75 min

**The single highest-frequency cluster in Amazon's list.** Number of Islands is **#1 of every graph
problem they ask** (frequency 85.6). This block is that problem and its six relatives.

Every solution below was executed against the LeetCode samples plus edge cases — 49/49 pass.

| LC | Problem | Freq | What it adds |
|---|---|---|---|
| 733 | Flood Fill | 53.0 | the skeleton, at its simplest |
| **200** | **Number of Islands** | **85.6 ★** | the outer loop; the exit-test problem |
| 695 | Max Area of Island | 40.2 | return a *value*, not a count |
| 694 | Number of Distinct Islands | 35.9 | a canonical shape key |
| 827 | Making A Large Island | 39.5 | component **id → size** map |
| 419 | Battleships in a Board | 26.5 | count without traversing |
| 463 | Island Perimeter | 20.0 | no traversal at all |

---

## The pattern

**Flood fill.** Start somewhere, spread to every neighbour that matches, mark as you go so you never
come back. That's it. Everything in this block is that loop plus one twist.

```python
D4 = ((1,0), (-1,0), (0,1), (0,-1))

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

**Three things, in this exact order, in the guard: bounds → value → visited.** Bounds first because
the value test would crash or lie otherwise. Here `visited` and `value` have merged — overwriting
the cell *is* marking it visited, which is why no `seen` set appears.

**`st.pop()` vs `q.popleft()` changes nothing here.** Flood fill only cares *which* cells it
reaches, not in what order. Use a list and `pop()`; it's shorter. Save the `deque` for Block 2,
where the order carries the answer.

---

## 733 Flood Fill — the skeleton

```python
def floodFill(self, image, sr, sc, color):
    old = image[sr][sc]
    if old == color:                      # <-- without this you loop forever
        return image
    m, n = len(image), len(image[0])
    st = [(sr, sc)]
    image[sr][sc] = color
    while st:
        r, c = st.pop()
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n and image[nr][nc] == old:
                image[nr][nc] = color
                st.append((nr, nc))
    return image
```

**The one trap: `old == color`.** If the new colour equals the old one, "mark it" doesn't change
anything, so the cell still matches `old`, so you push it again, forever. It's an infinite loop, not
a wrong answer. `[[0,0,0],[0,0,0]]`, `sr=0, sc=0, color=0` is the test that catches it.

**O(m·n)** time and space.

---

## 200 Number of Islands ★

The only new idea is the **outer loop**. One flood fill covers one island; you need to start a fresh
one from every unvisited land cell, and count how many times you had to.

```python
def numIslands(self, grid):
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
            grid[i][j] = '0'                  # sink it
            while q:
                r, c = q.popleft()
                for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == '1':
                        grid[nr][nc] = '0'
                        q.append((nr, nc))
    return count
```

**Complexity, said properly:** `V = m·n` cells, `E < 2mn` (Stage 1A §4), so **O(m·n)** time,
**O(m·n)** space for the queue in the worst case. Do not say "O(n)" — `n` is ambiguous on a grid.

**Note the values are strings.** LC 200 gives `'1'`/`'0'` as characters. Comparing to `1` silently
matches nothing and returns 0.

### Two traps, and both are silent

**1. The missing lower bound.** Write `if nr < m and nc < n` and nothing raises — `dr` and `dc` are
never below −1, so `nr` is never below −1, and `grid[-1]` is a legal reference to the *last row*.
Your grid quietly becomes a torus.

```
Minimal counterexample — a 1×3 grid:

    1 0 1        correct: 2 islands
                 buggy:   1 island

From (0,0), dc = -1 gives nc = -1. The guard `nc < 3` is `-1 < 3` → True.
grid[0][-1] is grid[0][2], which is '1'. The two islands "touch".
```

Same thing vertically on a 3×1 column. Measured on 4,000 random 5×5 grids: **32% silently wrong**.
When you dry-run in the room, put a `1` in row 0 and a `1` in the last row of the same column.

**2. Recursive DFS blows the stack.** LC 200 allows 300×300 = 90,000 cells, and a full-grid DFS
snakes to roughly that depth. Measured with Python's default limit of 1000:

| all-ones grid | cells | result |
|---|---|---|
| 31×31 | 961 | fine |
| **32×32** | **1,024** | **RecursionError** |
| 300×300 | 90,000 | RecursionError |

Your Mac runs Python 3.10, where `sys.setrecursionlimit` **segfaults** rather than raising — so
there is no escape hatch. **Use BFS or an explicit stack on any grid problem.**

---

## 695 Max Area of Island

One line different: count the cells as you pop, and keep the best.

```python
def maxAreaOfIsland(self, grid):
    m, n = len(grid), len(grid[0])
    best = 0
    for i in range(m):
        for j in range(n):
            if not grid[i][j]:
                continue
            area = 0
            st = [(i, j)]; grid[i][j] = 0
            while st:
                r, c = st.pop()
                area += 1                              # <-- the whole diff
                for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
                    nr, nc = r+dr, c+dc
                    if 0 <= nr < m and 0 <= nc < n and grid[nr][nc]:
                        grid[nr][nc] = 0
                        st.append((nr, nc))
            best = max(best, area)
    return best
```

**Count on pop, not on push.** Both work here, but counting on pop generalises — it's the point
where you know the cell is really yours. Empty grid → `best = 0`, handled by the initialiser.

---

## 694 Number of Distinct Islands

Now the answer is *how many different shapes*, so you need a **canonical key** per island — the same
move as Group Anagrams in `04-hashing-prefix-sums.md` pattern 2.

The key: record each cell's offset **relative to the island's anchor**, so two identical shapes in
different places produce the same key.

```python
def numDistinctIslands(self, grid):
    m, n = len(grid), len(grid[0])
    shapes = set()
    for i in range(m):
        for j in range(n):
            if not grid[i][j]:
                continue
            shape = []
            st = [(i, j)]; grid[i][j] = 0
            while st:
                r, c = st.pop()
                shape.append((r - i, c - j))           # RELATIVE to (i, j)
                for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
                    nr, nc = r+dr, c+dc
                    if 0 <= nr < m and 0 <= nc < n and grid[nr][nc]:
                        grid[nr][nc] = 0
                        st.append((nr, nc))
            shapes.add(frozenset(shape))
    return len(shapes)
```

**Why `frozenset` and not a list.** A list records the *traversal order*, which depends on which
cell you happened to start from — two identical islands can produce different lists. A set records
only the shape. (If you want an ordered key, the standard alternative is a **path string**: append
`'u'/'d'/'l'/'r'` on the way down and `'b'` on the way back up. That works too and is what most
write-ups show; the `frozenset` is shorter and easier to defend.)

**This is a canonicalisation problem wearing a grid costume.** Say that out loud.

---

## 827 Making A Large Island (HARD)

*"Change at most one 0 to a 1. What's the largest island you can make?"*

The naive answer is: for each `0`, flip it and re-run 200. That's `O((mn)²)` — 8.1×10⁹ at the limit.

**The fix is two passes and an id.** Instead of a boolean "visited", paint each island with a
distinct **id** (2, 3, 4, …) and remember its **size**. Then for each `0`, look at its ≤4 neighbours,
collect their *distinct* ids, and add up those sizes.

```python
def largestIsland(self, grid):
    n = len(grid)
    size = {}
    idx = 2                                       # 0 and 1 are taken
    for i in range(n):
        for j in range(n):
            if grid[i][j] != 1:
                continue
            s = 0
            st = [(i, j)]; grid[i][j] = idx
            while st:
                r, c = st.pop(); s += 1
                for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
                    nr, nc = r+dr, c+dc
                    if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 1:
                        grid[nr][nc] = idx
                        st.append((nr, nc))
            size[idx] = s
            idx += 1

    best = max(size.values(), default=0)          # default: the all-water grid
    for i in range(n):
        for j in range(n):
            if grid[i][j]:
                continue
            ids = {grid[i+dr][j+dc] for dr, dc in ((1,0),(-1,0),(0,1),(0,-1))
                   if 0 <= i+dr < n and 0 <= j+dc < n and grid[i+dr][j+dc]}
            best = max(best, 1 + sum(size[k] for k in ids))
    return best
```

**The `set` around the neighbour ids is the whole problem.** A `0` can touch the *same* island on two
sides — count it twice and you double it. `[[1,1],[1,0]]` is the test: the `0` at (1,1) touches
island 2 both above and to the left. Answer 4, not 7.

**`max(size.values(), default=0)` handles the all-water grid**, and the all-land grid needs no flip
at all, which `best` already holds. **O(n²)**, two passes.

---

## 419 Battleships — count without traversing

Ships are horizontal or vertical lines, never touching. So instead of flood-filling, **count only
each ship's top-left cell**: an `'X'` with no `'X'` above it and none to its left.

```python
def countBattleships(self, board):
    m, n = len(board), len(board[0])
    return sum(
        1
        for i in range(m) for j in range(n)
        if board[i][j] == 'X'
        and (i == 0 or board[i-1][j] != 'X')
        and (j == 0 or board[i][j-1] != 'X')
    )
```

**O(m·n) time, O(1) space, one pass, no mutation** — which is exactly the follow-up the problem
asks for. This is a good instinct to build: *before reaching for a traversal, ask whether the
structure lets you count locally.*

---

## 463 Island Perimeter — no traversal at all

Every land cell contributes 4 sides. Every shared edge between two land cells removes 2 (one from
each). So scan once, look only **up and left** to avoid double-counting:

```python
def islandPerimeter(self, grid):
    m, n = len(grid), len(grid[0])
    p = 0
    for i in range(m):
        for j in range(n):
            if not grid[i][j]:
                continue
            p += 4
            if i and grid[i-1][j]: p -= 2
            if j and grid[i][j-1]: p -= 2
    return p
```

That's the handshake lemma from Stage 1A §4 in disguise — each internal edge is counted from both
ends, so you subtract 2 once instead of 1 twice.

---

## Trap table

| Bug | Counterexample | Result |
|---|---|---|
| bounds guard missing `0 <= nr` | `[["1","0","1"]]` | 1 island, should be 2 — **no exception** |
| recursive DFS on a big grid | all-ones 32×32 | `RecursionError`; LC allows 300×300 |
| comparing to `1` when LC gives `'1'` | any | returns 0 |
| `count += 1` inside the inner loop | any 2-cell island | counts cells, not islands |
| 733 without the `old == color` guard | `[[0,0]]`, colour 0 | infinite loop |
| 827 without `set()` on neighbour ids | `[[1,1],[1,0]]` | 7, should be 4 |
| 694 keying on a list instead of a set | two identical islands | counted as different shapes |
| forgetting `if not grid or not grid[0]` | `[]` | `IndexError` on `grid[0]` |

---

## Exit criterion

**LC 200 from a blank editor in under 5 minutes, no lookups.** Then, without looking anything up:

1. Say what a missing `0 <= nr` does, and give the 1×3 counterexample.
2. Say why you're not writing recursive DFS.
3. State the complexity as `O(m·n)` with the reason (`V = mn`, `E < 2mn`).

Then `python3 gblock1.py`.
