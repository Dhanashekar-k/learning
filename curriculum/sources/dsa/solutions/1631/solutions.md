# 1631. Path With Minimum Effort: solutions

[LeetCode 1631](https://leetcode.com/problems/path-with-minimum-effort/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try thresholds in increasing order; BFS with edges up to the threshold.

**Complexity.** Time O(E · (V + E)), space O(V + E) [Certain].

```python
from collections import deque

class Solution:
    def minimumEffortPath(self, heights: List[List[int]]) -> int:
        m, n = len(heights), len(heights[0])
        diffs = {0}
        for r in range(m):
            for c in range(n):
                if r + 1 < m:
                    diffs.add(abs(heights[r][c] - heights[r + 1][c]))
                if c + 1 < n:
                    diffs.add(abs(heights[r][c] - heights[r][c + 1]))
        for t in sorted(diffs):
            seen = {(0, 0)}
            q = deque([(0, 0)])
            while q:
                r, c = q.popleft()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < m and 0 <= nc < n and (nr, nc) not in seen and abs(heights[nr][nc] - heights[r][c]) <= t:
                        seen.add((nr, nc))
                        q.append((nr, nc))
            if (m - 1, n - 1) in seen:
                return t
        return -1
```

## Approach 1: Dijkstra with a minimax cost
**Idea.** The cost of a path is its largest step; settle cells by that cost. Taught on Day 25.

**Why it works.** Extending a path never lowers its cost (max is monotone), which is the property Dijkstra's proof needs; so the first pop of each cell carries its optimal effort [Certain].

**Complexity.** Time O(E log V), space O(V) [Certain].

```python
import heapq

class Solution:
    def minimumEffortPath(self, heights: List[List[int]]) -> int:
        m, n = len(heights), len(heights[0])
        best = [[float("inf")] * n for _ in range(m)]
        best[0][0] = 0
        heap = [(0, 0, 0)]
        while heap:
            e, r, c = heapq.heappop(heap)
            if (r, c) == (m - 1, n - 1):
                return e
            if e > best[r][c]:
                continue
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n:
                    ne = max(e, abs(heights[nr][nc] - heights[r][c]))
                    if ne < best[nr][nc]:
                        best[nr][nc] = ne
                        heapq.heappush(heap, (ne, nr, nc))
        return 0
```

## Approach 2: Binary search on the effort with BFS
**Idea.** "Can we finish with effort at most t" is monotone in t; binary-search t over `[0, 10^6]` with a BFS check. Binary search on the answer is taught on Day 11.

**Why it works.** Allowing larger steps never removes a path [Certain].

**Complexity.** Time O(E log H), H = 10^6, space O(V) [Certain].

```python
from collections import deque

class Solution:
    def minimumEffortPath(self, heights: List[List[int]]) -> int:
        m, n = len(heights), len(heights[0])

        def ok(t):
            seen = [[False] * n for _ in range(m)]
            seen[0][0] = True
            q = deque([(0, 0)])
            while q:
                r, c = q.popleft()
                if (r, c) == (m - 1, n - 1):
                    return True
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < m and 0 <= nc < n and not seen[nr][nc] and abs(heights[nr][nc] - heights[r][c]) <= t:
                        seen[nr][nc] = True
                        q.append((nr, nc))
            return False

        lo, hi = 0, 10 ** 6
        while lo < hi:
            mid = (lo + hi) // 2
            if ok(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Approach 3: Union-find over edges sorted by difference
**Idea.** Add edges in increasing order of difference (Kruskal style) until the start and end cells are connected; the last added difference is the answer.

**Why it works.** The first moment the two corners are connected, every edge used is at most the current difference, and no smaller threshold connected them [Certain].

**Complexity.** Time O(E log E), space O(V + E) [Certain].

```python
class Solution:
    def minimumEffortPath(self, heights: List[List[int]]) -> int:
        m, n = len(heights), len(heights[0])
        if m * n == 1:
            return 0
        edges = []
        for r in range(m):
            for c in range(n):
                if r + 1 < m:
                    edges.append((abs(heights[r][c] - heights[r + 1][c]), r * n + c, (r + 1) * n + c))
                if c + 1 < n:
                    edges.append((abs(heights[r][c] - heights[r][c + 1]), r * n + c, r * n + c + 1))
        edges.sort()
        parent = list(range(m * n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for d, a, b in edges:
            parent[find(a)] = find(b)
            if find(0) == find(m * n - 1):
                return d
        return 0
```

## Interview choice
Approach 1 [Likely]; Approaches 2 and 3 are good to mention because they show the same minimax structure from two other angles.
