# 1786. Number of Restricted Paths From First to Last Node: solutions

[LeetCode 1786](https://leetcode.com/problems/number-of-restricted-paths-from-first-to-last-node/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Floyd-Warshall, then DFS along decreasing distance.

**Complexity.** Time O(n³ + paths), space O(n²) [Certain].

```python
class Solution:
    def countRestrictedPaths(self, n: int, edges: List[List[int]]) -> int:
        INF = float("inf")
        d = [[INF] * (n + 1) for _ in range(n + 1)]
        for i in range(n + 1):
            d[i][i] = 0
        adj = [[] for _ in range(n + 1)]
        for a, b, w in edges:
            d[a][b] = d[b][a] = min(d[a][b], w)
            adj[a].append(b)
            adj[b].append(a)
        for k in range(1, n + 1):
            for i in range(1, n + 1):
                for j in range(1, n + 1):
                    if d[i][k] + d[k][j] < d[i][j]:
                        d[i][j] = d[i][k] + d[k][j]
        dist = [d[i][n] for i in range(n + 1)]

        def count(u):
            if u == n:
                return 1
            return sum(count(v) for v in adj[u] if dist[v] < dist[u])

        return count(1) % (10 ** 9 + 7)
```

## Approach 1: Dijkstra from n, then DP in distance order
**Idea.** Distances define a DAG. Dijkstra is Day 25; path counting on Day 39.

**Why it works.** Edges used by restricted paths go from larger to smaller distance, so they form a DAG ordered by distance; counting in increasing distance order is a valid topological DP [Certain].

**Complexity.** Time O(E log V), space O(V + E) [Certain].

```python
import heapq

class Solution:
    def countRestrictedPaths(self, n: int, edges: List[List[int]]) -> int:
        MOD = 10 ** 9 + 7
        adj = [[] for _ in range(n + 1)]
        for a, b, w in edges:
            adj[a].append((b, w))
            adj[b].append((a, w))
        INF = float("inf")
        dist = [INF] * (n + 1)
        dist[n] = 0
        heap = [(0, n)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, w in adj[u]:
                if d + w < dist[v]:
                    dist[v] = d + w
                    heapq.heappush(heap, (dist[v], v))
        ways = [0] * (n + 1)
        ways[n] = 1
        for u in sorted(range(1, n + 1), key=dist.__getitem__):
            if u == n:
                continue
            ways[u] = sum(ways[v] for v, _ in adj[u] if dist[v] < dist[u]) % MOD
        return ways[1]
```

## Interview choice
Approach 1 [Likely].
