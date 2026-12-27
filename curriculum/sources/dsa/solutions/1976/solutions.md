# 1976. Number of Ways to Arrive at Destination: solutions

[LeetCode 1976](https://leetcode.com/problems/number-of-ways-to-arrive-at-destination/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every simple path from 0 to n − 1.

**Complexity.** Time exponential, space O(n) [Certain].

```python
class Solution:
    def countPaths(self, n: int, roads: List[List[int]]) -> int:
        adj = [[] for _ in range(n)]
        for u, v, t in roads:
            adj[u].append((v, t))
            adj[v].append((u, t))
        best, count = float("inf"), 0
        seen = [False] * n

        def dfs(u, d):
            nonlocal best, count
            if d > best:
                return
            if u == n - 1:
                if d < best:
                    best, count = d, 1
                else:
                    count += 1
                return
            seen[u] = True
            for v, t in adj[u]:
                if not seen[v]:
                    dfs(v, d + t)
            seen[u] = False

        dfs(0, 0)
        return count % (10 ** 9 + 7)
```

## Approach 1: Dijkstra that carries path counts
**Idea.** Update counts together with distances. Taught on Day 39.

**Why it works.** Shortest paths to v end with a tight edge (u, v) where d[u] + w = d[v]. Weights are positive, so every such u is popped before v with its final count; the two relaxation rules sum exactly those counts [Certain].

**Complexity.** Time O(E log n), space O(n + E) [Certain].

```python
import heapq

class Solution:
    def countPaths(self, n: int, roads: List[List[int]]) -> int:
        M = 10 ** 9 + 7
        adj = [[] for _ in range(n)]
        for u, v, t in roads:
            adj[u].append((v, t))
            adj[v].append((u, t))
        dist = [float("inf")] * n
        ways = [0] * n
        dist[0], ways[0] = 0, 1
        heap = [(0, 0)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, t in adj[u]:
                nd = d + t
                if nd < dist[v]:
                    dist[v], ways[v] = nd, ways[u]
                    heapq.heappush(heap, (nd, v))
                elif nd == dist[v]:
                    ways[v] = (ways[v] + ways[u]) % M
        return ways[n - 1] % M
```

## Approach 2: Dijkstra for distances, then DP over the tight-edge DAG
**Idea.** First compute distances; then process nodes in increasing distance, adding counts along tight edges.

**Why it works.** Tight edges form a DAG ordered by distance (positive weights); the number of shortest paths into v is the sum over tight predecessors, which are processed first [Certain].

**Complexity.** Time O(E log n + n log n), space O(n + E) [Certain].

```python
import heapq

class Solution:
    def countPaths(self, n: int, roads: List[List[int]]) -> int:
        M = 10 ** 9 + 7
        adj = [[] for _ in range(n)]
        for u, v, t in roads:
            adj[u].append((v, t))
            adj[v].append((u, t))
        dist = [float("inf")] * n
        dist[0] = 0
        heap = [(0, 0)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, t in adj[u]:
                if d + t < dist[v]:
                    dist[v] = d + t
                    heapq.heappush(heap, (d + t, v))
        ways = [0] * n
        ways[0] = 1
        for u in sorted(range(n), key=dist.__getitem__):
            for v, t in adj[u]:
                if dist[u] + t == dist[v]:
                    ways[v] = (ways[v] + ways[u]) % M
        return ways[n - 1]
```

## Interview choice
Approach 1 [Likely]; explain why stale entries must be skipped.
