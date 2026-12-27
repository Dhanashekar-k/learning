# 778. Swim in Rising Water: solutions

[LeetCode 778](https://leetcode.com/problems/swim-in-rising-water/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Increase t until a BFS through cells of elevation ≤ t reaches the end.

**Complexity.** Time O(n^4), space O(n^2) [Certain].

```python
from collections import deque

class Solution:
    def swimInWater(self, grid: List[List[int]]) -> int:
        n = len(grid)
        t = max(grid[0][0], grid[n - 1][n - 1])
        while True:
            seen, q = {(0, 0)}, deque([(0, 0)])
            while q:
                r, c = q.popleft()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen and grid[nr][nc] <= t:
                        seen.add((nr, nc))
                        q.append((nr, nc))
            if (n - 1, n - 1) in seen:
                return t
            t += 1
```

## Approach 1: Dijkstra with a minimax cost
**Idea.** Path cost = highest elevation on the path; settle cells by that cost. Taught on Day 25.

**Why it works.** Extending a path never lowers its maximum, so Dijkstra's greedy settle order is valid; the first pop of the end cell carries the smallest achievable maximum [Certain].

**Complexity.** Time O(n^2 log n), space O(n^2) [Certain].

```python
import heapq

class Solution:
    def swimInWater(self, grid: List[List[int]]) -> int:
        n = len(grid)
        seen = {(0, 0)}
        heap = [(grid[0][0], 0, 0)]
        while heap:
            t, r, c = heapq.heappop(heap)
            if (r, c) == (n - 1, n - 1):
                return t
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    heapq.heappush(heap, (max(t, grid[nr][nc]), nr, nc))
        return -1
```

## Approach 2: Binary search on t with BFS
**Idea.** Feasibility of t is monotone; binary-search t over `[max(start, end), n^2 − 1]`. Binary search on the answer is taught on Day 11.

**Why it works.** A larger t opens a superset of cells [Certain].

**Complexity.** Time O(n^2 log n), space O(n^2) [Certain].

```python
from collections import deque

class Solution:
    def swimInWater(self, grid: List[List[int]]) -> int:
        n = len(grid)

        def ok(t):
            seen = [[False] * n for _ in range(n)]
            seen[0][0] = True
            q = deque([(0, 0)])
            while q:
                r, c = q.popleft()
                if (r, c) == (n - 1, n - 1):
                    return True
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < n and 0 <= nc < n and not seen[nr][nc] and grid[nr][nc] <= t:
                        seen[nr][nc] = True
                        q.append((nr, nc))
            return False

        lo, hi = max(grid[0][0], grid[n - 1][n - 1]), n * n - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if ok(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Approach 3: Union-find in order of elevation
**Idea.** Because elevations are a permutation, open cells one at a time in increasing elevation, union each with its open neighbours, and stop when the corners connect; the current elevation is the answer.

**Why it works.** After opening all cells of elevation ≤ t, the corners are connected exactly when time t suffices; the first such t is the answer [Certain].

**Complexity.** Time O(n^2 α(n^2)), space O(n^2) [Certain].

```python
class Solution:
    def swimInWater(self, grid: List[List[int]]) -> int:
        n = len(grid)
        where = [0] * (n * n)
        for r in range(n):
            for c in range(n):
                where[grid[r][c]] = (r, c)
        parent = list(range(n * n))
        open_ = [[False] * n for _ in range(n)]

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for t in range(n * n):
            r, c = where[t]
            open_[r][c] = True
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < n and 0 <= nc < n and open_[nr][nc]:
                    parent[find(r * n + c)] = find(nr * n + nc)
            if open_[0][0] and open_[n - 1][n - 1] and find(0) == find(n * n - 1):
                return t
        return n * n - 1
```

## Interview choice
Approach 1 [Likely]; Approach 3 is a nice observation that uses the permutation guarantee.
