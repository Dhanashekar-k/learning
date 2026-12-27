# 1584. Min Cost to Connect All Points: solutions

[LeetCode 1584](https://leetcode.com/problems/min-cost-to-connect-all-points/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Kruskal's algorithm over every pair of points.

**Complexity.** Time O(n^2 log n), space O(n^2) [Certain].

```python
class Solution:
    def minCostConnectPoints(self, points: List[List[int]]) -> int:
        n = len(points)
        edges = sorted((abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1]), i, j)
                       for i in range(n) for j in range(i + 1, n))
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        total = used = 0
        for w, i, j in edges:
            a, b = find(i), find(j)
            if a != b:
                parent[a] = b
                total += w
                used += 1
                if used == n - 1:
                    break
        return total
```

## Approach 1: Prim's algorithm with an array
**Idea.** Grow one tree; keep each outside point's cheapest edge to it. MSTs are taught on Day 25.

**Why it works.** Cut property: the cheapest edge crossing the cut between the tree and the rest belongs to some minimum spanning tree, so adding it keeps the partial tree extendable to an optimum [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def minCostConnectPoints(self, points: List[List[int]]) -> int:
        n = len(points)
        INF = float("inf")
        dist, done = [INF] * n, [False] * n
        dist[0] = 0
        total = 0
        for _ in range(n):
            u = min((i for i in range(n) if not done[i]), key=dist.__getitem__)
            done[u] = True
            total += dist[u]
            ux, uy = points[u]
            for v in range(n):
                if not done[v]:
                    d = abs(ux - points[v][0]) + abs(uy - points[v][1])
                    if d < dist[v]:
                        dist[v] = d
        return total
```

## Approach 2: Prim's algorithm with a heap
**Idea.** Push the edges of each newly added point into a heap; pop the cheapest edge leading to a point not yet in the tree. Heaps are taught on Day 18.

**Why it works.** Same cut property; stale heap entries (to points already in the tree) are skipped [Certain].

**Complexity.** Time O(n^2 log n), space O(n^2) worst case [Certain]. Better suited to sparse graphs than to this complete one.

```python
import heapq

class Solution:
    def minCostConnectPoints(self, points: List[List[int]]) -> int:
        n = len(points)
        done = [False] * n
        heap = [(0, 0)]
        total = count = 0
        while count < n:
            w, u = heapq.heappop(heap)
            if done[u]:
                continue
            done[u] = True
            total += w
            count += 1
            ux, uy = points[u]
            for v in range(n):
                if not done[v]:
                    heapq.heappush(heap, (abs(ux - points[v][0]) + abs(uy - points[v][1]), v))
        return total
```

## Interview choice
Approach 1 [Likely] for a complete graph; mention Kruskal (the brute force here) as the right tool for sparse graphs.
