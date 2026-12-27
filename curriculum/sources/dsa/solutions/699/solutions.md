# 699. Falling Squares: solutions

[LeetCode 699](https://leetcode.com/problems/falling-squares/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Heights per compressed elementary segment, updated by scanning.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def fallingSquares(self, positions: List[List[int]]) -> List[int]:
        xs = sorted({x for l, s in positions for x in (l, l + s)})
        idx = {x: i for i, x in enumerate(xs)}
        h = [0] * len(xs)
        out, best = [], 0
        for l, s in positions:
            a, b = idx[l], idx[l + s]
            top = max(h[a:b]) + s
            for i in range(a, b):
                h[i] = top
            best = max(best, top)
            out.append(best)
        return out
```

## Approach 1: Lazy segment tree with range assignment
**Idea.** Range max query and range assignment over compressed segments. Segment trees are taught on Day 41.

**Why it works.** Each node's value is the max over its range given all assignments applied; a pending assignment on a node means its whole range has that height, so pushing it to children before descending keeps every node consistent [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def fallingSquares(self, positions: List[List[int]]) -> List[int]:
        xs = sorted({x for l, s in positions for x in (l, l + s)})
        idx = {x: i for i, x in enumerate(xs)}
        m = len(xs)
        mx = [0] * (4 * m)
        lazy = [None] * (4 * m)

        def push(node):
            if lazy[node] is not None:
                for c in (2 * node, 2 * node + 1):
                    mx[c] = lazy[node]
                    lazy[c] = lazy[node]
                lazy[node] = None

        def query(node, lo, hi, a, b):
            if b <= lo or hi <= a:
                return 0
            if a <= lo and hi <= b:
                return mx[node]
            push(node)
            mid = (lo + hi) // 2
            return max(query(2 * node, lo, mid, a, b), query(2 * node + 1, mid, hi, a, b))

        def assign(node, lo, hi, a, b, v):
            if b <= lo or hi <= a:
                return
            if a <= lo and hi <= b:
                mx[node] = v
                lazy[node] = v
                return
            push(node)
            mid = (lo + hi) // 2
            assign(2 * node, lo, mid, a, b, v)
            assign(2 * node + 1, mid, hi, a, b, v)
            mx[node] = max(mx[2 * node], mx[2 * node + 1])

        out, best = [], 0
        for l, s in positions:
            a, b = idx[l], idx[l + s]
            top = query(1, 0, m, a, b) + s
            assign(1, 0, m, a, b, top)
            best = max(best, top)
            out.append(best)
        return out
```

## Approach 2: Pairwise comparison with earlier squares
**Idea.** A square's landing height is its side plus the largest final height among earlier squares that overlap it horizontally.

**Why it works.** Overlapping squares stack; a square's top equals its base plus side, and its base is the highest top below it, which comes from some overlapping earlier square [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def fallingSquares(self, positions: List[List[int]]) -> List[int]:
        tops, out, best = [], [], 0
        for i, (l, s) in enumerate(positions):
            r = l + s
            base = 0
            for (l2, s2), t in zip(positions[:i], tops):
                if l < l2 + s2 and l2 < r:
                    base = max(base, t)
            tops.append(base + s)
            best = max(best, base + s)
            out.append(best)
        return out
```

## Interview choice
Approach 2 is enough for n ≤ 1000 and easy to justify [Likely]; Approach 1 is the follow-up for larger n.
