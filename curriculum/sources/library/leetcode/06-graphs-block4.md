# Block 4 — Reverse the direction, seed from the border · 90 min

**One idea, three problems.** Learn it once. This is the block where a `O((mn)²)` solution becomes
`O(mn)` by asking the question backwards.

| LC | Problem | Freq | |
|---|---|---|---|
| **130** | **Surrounded Regions** | **46.9 ★** | which regions touch the border? |
| **417** | **Pacific Atlantic Water Flow** | **45.6 ★** | which cells reach both oceans? |
| 1020 | Number of Enclaves | 5.0 | same idea, counting |

---

## The idea, in one sentence

> **"Which cells can reach the border?" is the same question as "which cells can the border reach?"
> — so start at the border instead.**

Both problems ask *"for each cell, can it reach some special place?"* The obvious approach runs a
traversal **from every cell**: `mn` traversals, each `O(mn)`, so `O((mn)²)`. At 200×200 that's
1.6×10⁹ — dead.

**The fix is to run the traversal once, from the destination, backwards.** The set of cells that can
reach the border equals the set of cells reachable *from* the border. One pass, `O(mn)`.

### Why it's allowed

For **130** the moves are symmetric — the grid is undirected, so "x reaches the border" and "the
border reaches x" are literally the same statement. Nothing to reverse.

For **417** the moves are *not* symmetric: water flows **downhill or level** (`height[next] <=
height[cur]`). So you must actually reverse the edge direction: start at the ocean and walk
**uphill** (`height[next] >= height[cur]`). That's one comparison flipped.

> **The general rule, worth memorising:**
> `{ u : u can reach some t in T }` = `{ u : u is reachable from T in the REVERSED graph }`.
> Undirected graphs get the reversal for free. Directed ones need you to flip the comparison.

**This is Stage 1A F5 being useful:** reversing edges preserves reachability structure — it just
turns "can get to" into "can be got to from."

---

## 130 Surrounded Regions

*"Flip every `'O'` region that is completely surrounded by `'X'`."*

A region survives **iff it touches the border**. So: seed the border `'O'`s, mark everything they
reach as safe, then flip whatever wasn't marked.

```python
def solve(self, board):
    if not board or not board[0]:
        return
    m, n = len(board), len(board[0])
    q = deque()

    for r in range(m):                       # left and right columns
        for c in (0, n - 1):
            if board[r][c] == 'O':
                board[r][c] = 'S'; q.append((r, c))
    for c in range(n):                       # top and bottom rows
        for r in (0, m - 1):
            if board[r][c] == 'O':
                board[r][c] = 'S'; q.append((r, c))

    while q:
        r, c = q.popleft()
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < m and 0 <= nc < n and board[nr][nc] == 'O':
                board[nr][nc] = 'S'
                q.append((nr, nc))

    for r in range(m):                       # 'S' survived; every other 'O' is captured
        for c in range(n):
            board[r][c] = 'O' if board[r][c] == 'S' else 'X'
```

**Three passes: seed, spread, sweep.** That structure is the block.

**Why a third marker (`'S'`).** You can't reuse `'O'` (that's what you're testing for) or `'X'`
(that's the answer). So you need a temporary. The final sweep translates it back.

**Marking before appending** is what makes the overlapping corner seeds harmless — the corner cells
appear in both the row scan and the column scan, and the second sighting is a no-op because the cell
is already `'S'`.

**Thin grids matter.** On a 1×n or m×1 board **every cell is on the border**, so nothing is ever
captured. `[["O","X","O"]]` comes back unchanged. The row and column scans overlap completely there,
which is exactly the case the mark-before-append handles.

---

## 417 Pacific Atlantic Water Flow ★

*"Which cells can flow to **both** oceans?"* Pacific is the top row and left column; Atlantic is the
bottom row and right column.

### Why forward is O((mn)²) and reverse is O(mn)

**Forward:** for each cell, run a traversal downhill and see whether it hits both oceans.
`mn` starting cells × `O(mn)` per traversal = **O((mn)²)**. And the traversals are not merely
similar — they're **nested**: the search from a cell repeats the entire search from its downhill
neighbour, and nothing is shared.

**Reverse:** one multi-source traversal from the Pacific border walking uphill, one from the
Atlantic, then intersect. **2 × O(mn) + O(mn) = O(mn).** At 200×200 that's 1.6×10⁹ → 4×10⁴, five
orders of magnitude.

```python
def pacificAtlantic(self, heights):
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
                    seen.add((nr, nc))
                    q.append((nr, nc))
        return seen

    pac = reachable([(0, c) for c in range(n)] + [(r, 0) for r in range(m)])
    atl = reachable([(m-1, c) for c in range(n)] + [(r, n-1) for r in range(m)])
    return [list(x) for x in pac & atl]
```

**`>=` not `>`.** Water flows to a neighbour of *equal or lower* height, so walking backwards you
climb to *equal or higher*. Use strict `>` and you drop every plateau. On LC's own sample that
silently loses `[1,4]` and nothing else — one missing cell, easy to miss in a hand test.

**The intersection is a set operation, not a third traversal.** `pac & atl`.

**Corners.** `(0, n-1)` is top row *and* right column, so it's on both oceans. `(0,0)` is Pacific
twice and Atlantic never — it appears in both seed lists for Pacific and in neither for Atlantic,
which is correct and needs no special case.

**1×n grids:** every cell is on the top row *and* the bottom row, so every cell touches both oceans
and the answer is the whole grid. `[[1,2,3]]` → all three cells.

---

## 1020 Number of Enclaves

*"Count land cells you cannot walk off the border from."* Identical to 130 with a count instead of
an overwrite: sink everything reachable from the border, then sum what's left.

```python
for r in range(m):
    for c in range(n):
        if grid[r][c] and (r in (0, m-1) or c in (0, n-1)):
            grid[r][c] = 0; q.append((r, c))
# ... spread, sinking as you go ...
return sum(map(sum, grid))
```

Note the tidier seeding: one double loop with a border test, instead of 130's two scans. Either is
fine; this one is shorter and has no overlap to worry about.

---

## How to recognise it in an unseen problem

The tell is a question of the form:

> *"For every cell/node, can it reach [some special set]?"*

with the special set being small and identifiable — a border, an ocean, a set of sources, a target
node. When you see it, ask: **can I start from the special set instead?**

- Undirected/symmetric moves → just start there.
- Directed moves → reverse the edge condition, then start there.

Problems this unlocks beyond the three above: 1254 Closed Islands, 1905 Count Sub Islands, 802 Find
Eventual Safe States (Kahn on the reversed graph), 2192 All Ancestors of a Node in a DAG.

---

## Trap table

| Bug | Counterexample | Result |
|---|---|---|
| running the traversal from every cell | 200×200 | O((mn)²) — TLE |
| 417 using `>` instead of `>=` | LC sample 1 | silently loses `[1,4]` |
| 417 forgetting to reverse — walking downhill from the border | any sloped grid | wrong set |
| 130 reusing `'O'` or `'X'` as the temporary marker | any | can't tell safe from captured |
| 130 appending before marking | any board with an `'O'` corner | duplicate work (not wrong, just wasteful) |
| assuming a 1-row board captures something | `[["O","X","O"]]` | every cell is on the border — nothing is captured |
| intersecting with a third traversal | — | unnecessary; `pac & atl` is O(mn) |
| recursive DFS here | 200×200 all-`'O'` | `RecursionError` |

---

## Exit criterion

**State the idea in one sentence, unprompted**, then write both 130 and 417 cold.

1. *"Which cells reach the border" is the same as "which cells the border reaches" — so seed the
   border and, if the moves are directed, flip the comparison."*
2. Say why forward is `O((mn)²)` and reverse is `O(mn)`, with the nesting argument.
3. Say what `>` instead of `>=` costs on LC 417's sample.

Then `python3 gblock4.py`.
