# Block 3 — BFS and levels

**60 min.** Condensed. Everything below was executed before it was written down.

**File:** `~/Desktop/leetcode/block3.py` (6 stubs).
**Backlog:** block0 (6) · block1 (8) · block2 (4) · block3 (6) = **24 functions outstanding.**

---

## The template — one shape, six problems

**Invariant.** At the top of each `while` iteration the queue holds **exactly** the nodes of one
level, left to right, and nothing else. The inner loop drains that level completely while appending
only the next level's nodes — which re-establishes the invariant.

```python
from collections import deque

def level_order(root):
    if not root: return []
    res, q = [], deque([root])
    while q:
        level = []
        for _ in range(len(q)):          # <-- the level boundary
            node = q.popleft()
            level.append(node.val)
            if node.left:  q.append(node.left)
            if node.right: q.append(node.right)
        res.append(level)                # <-- the ONLY line that changes
    return res
```

**Six problems, one template.** Everything below differs only in the last line:

| LC | want | change |
|---|---|---|
| 102 | `[[3],[9,20],[15,7]]` | `res.append(level)` |
| 107 | bottom-up | `return res[::-1]` |
| 103 | zigzag | `res.append(level if ltr else level[::-1])` |
| 199 | right side view | `res.append(level[-1])` |
| 515 | largest per level | `res.append(max(level))` |
| 637 | average per level | `res.append(sum(level)/len(level))` |

**O(n) time. O(w) space**, where w is the widest level — see the last section, it is *not* O(h).

---

## Why `range(len(q))` is evaluated exactly once

Python's `for` evaluates its **iterator expression once**, before the first pass. `len(q)` is part of
that expression, and `range(k)` is immutable with `stop` frozen at construction. Appends inside the
body cannot touch it. Measured:

```
>>> q = deque([1,2]);  it = range(len(q))
range(0, 2)                it.stop == 2
>>> q.append(3); q.append(4)
len(q) == 4                list(it) == [0, 1]      # unchanged
```

That snapshot **is** the level-boundary mechanism. No counter to maintain, no sentinel node to push,
no `(node, depth)` tuple to carry. It is the single most useful line in the topic.

---

## The four bugs

**① No boundary at all.** Drop the inner loop and you get correct node order with no levels:

```python
while q:
    node = q.popleft(); res.append(node.val)     # -> [3,9,20,15,7]
```

Right for problems that don't need levels (grid BFS in topic 11, LC 993). Wrong for all six above.

**② Re-reading `len(q)` inside the body.** Written `while i < len(q)`, the bound grows as you append,
so each level eats into the next. Measured:

| tree | correct | `while i < len(q)` |
|---|---|---|
| `[3,9,20,null,null,15,7]` | `[[3],[9,20],[15,7]]` | `[[3,9],[20,15],[7]]` |
| `[1,2,3,4,5,6,7]` | `[[1],[2,3],[4,5,6,7]]` | `[[1,2,3,4],[5,6],[7]]` |
| 15-node perfect | `[[1],[2,3],[4,5,6,7],[8..15]]` | `[[1..8],[9,10,11,12],[13,14],[15]]` |

Note the shape of the failure: **plausible levels of the wrong sizes**, right node count, right order,
all boundaries wrong. Nothing throws.

**③ Iterating the deque directly.** `for node in q:` while appending →
`RuntimeError: deque mutated during iteration`. Loud, at least.

**④ `list` with `pop(0)` instead of `deque.popleft`.** `pop(0)` shifts every remaining element, so
it's O(len(q)) per dequeue. Measured, min of 5 runs, GC off:

| n | deque ms | growth | `pop(0)` ms | growth | ratio |
|---|---|---|---|---|---|
| 4,095 | 0.71 | — | 1.16 | — | 2× |
| 8,191 | 0.65 | 0.9 | 2.01 | 1.7 | 3× |
| 16,383 | 1.35 | 2.1 | 9.82 | 4.9 | 7× |
| 32,767 | 2.70 | 2.0 | 39.81 | 4.1 | 15× |
| 65,535 | 5.43 | 2.0 | 154.04 | 3.9 | **28×** |

**2× per doubling versus 4×** — linear versus quadratic, measured. `from collections import deque`
is the first line you type on any BFS.

---

## LC 103 — zigzag, and the bug that looks right

Reverse the **level list**, never the queue:

```python
res.append(level if ltr else level[::-1])
ltr = not ltr
```

**The bug: `q.reverse()` instead.** Reversing the queue changes the order in which the *next* level
gets built, not the current one. Measured on `[1,2,3,4,5,6,7]`:

| | output |
|---|---|
| correct | `[[1],[3,2],[4,5,6,7]]` |
| `q.reverse()` | `[[1],[2,3],[7,6,5,4]]` |

It corrupts the level *after* the one you meant to flip. Level 1 comes out unreversed and level 2
comes out reversed — the error is displaced by one, which makes it maddening to find by staring.

---

## LC 199 — the one worth doing both ways

**BFS:** take the last node of each level.

```python
for i in range(n):
    node = q.popleft()
    if i == n - 1: res.append(node.val)
```

**DFS:** visit **right before left**, and record the first node you meet at each new depth.

```python
def right_side_view_dfs(root):
    res = []
    def go(node, depth):
        if not node: return
        if depth == len(res):        # first node ever seen at this depth
            res.append(node.val)
        go(node.right, depth + 1)    # RIGHT first
        go(node.left,  depth + 1)
    go(root, 0)
    return res
```

`depth == len(res)` is the whole trick: `res` has one entry per depth seen so far, so the test is
"am I the first at a new depth?" — and because you went right first, the first is the rightmost.

**The bug: going left first.** Measured on `[1,2,3,null,5,null,4]` → returns `[1,2,5]` (the *left*
side view) instead of `[1,3,4]`.

**Why both matter:** they have different space. BFS is O(w) — on a complete tree that's n/2. DFS is
O(h) — on a balanced tree that's log n. **Say that trade out loud;** it's most of the point of the
problem, and it's the natural follow-up.

---

## LC 515 — the identity element, again

```python
res.append(max(level))          # or track a running best per level
```

If you track a running best, **the seed is `float('-inf')`, not `0`.** Measured on `[-1,-2,-3]`:
seeding with `0` returns `[0, 0]`; correct is `[-1, -2]`. Block 1's identity rule, third appearance.

---

## Space — the answer to give in the room

| | space | balanced tree | degenerate tree |
|---|---|---|---|
| **DFS** (stack) | **O(h)** | O(log n) | **O(n)** |
| **BFS** (queue) | **O(w)** | **O(n)** — bottom level is n/2 | O(1) |

Measured peaks:

| shape | n | h | DFS peak stack | BFS peak queue |
|---|---|---|---|---|
| perfect h=4 | 31 | 5 | 5 | 16 |
| perfect h=10 | 2,047 | 11 | 11 | 1,024 |
| perfect h=14 | 32,767 | 15 | 15 | **16,384** |
| chain | 900 | 900 | **900** | 1 |

**Never say BFS is O(h) space.** It is the most common wrong space answer on tree problems, and it's
wrong in the direction that flatters your solution. The correct sentence: *"O(w) where w is the
widest level; for a complete tree that's about n/2, so O(n)."*

DFS and BFS have **opposite** worst cases. That's the trade, and "if both work, pick on the space
argument" is a good thing to say.

---

## Recognition

**BFS when the problem says:** level · depth · row · "closest" · shortest number of steps · left-most
or right-most at some depth · the width of a level.

**Not BFS when:** the answer is about a path or a subtree property — that's DFS, and forcing a queue
onto it costs you the recursion's natural structure.

**Both work** for LC 199 and LC 104. Say so, then pick on space.

---

## Your problems · 40 min

```
cd ~/Desktop/leetcode && python3 block3.py
```

| # | LC | Function |
|---|---|---|
| 1 | 102 | `level_order` |
| 2 | 107 | `level_order_bottom` |
| 3 | 103 | `zigzag` |
| 4 | 199 | `right_side_view` (BFS) |
| 5 | 199 | `right_side_view_dfs` (DFS, O(h) space) |
| 6 | 515 | `largest_values` |

Verified the checker catches all four classic bugs:

| bug | caught by |
|---|---|
| no level boundary | `[[3],[9,20],[15,7]]` → `[3,9,20,15,7]` |
| `q.reverse()` in zigzag | `[[3],[9,20],[7,15]]`, want `[[3],[20,9],[15,7]]` |
| DFS goes left first | `[1,2,5]`, want `[1,3,4]` |
| `0` as the max identity | `[-1,-2,-3]` → `[0,0]`, want `[-1,-2]` |

**Exit criterion:** LC 102 cold in under 4 minutes, and LC 199 written both ways with the one-line
space argument for which you'd ship.

---

**Next: Block 4 — BSTs.** In-order is sorted, search is O(h), the bounds argument, and
`[3,null,4,2]` — half your exit test lives there.
