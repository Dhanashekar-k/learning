# Bellman ford algorithm: solutions

[Distance from the Source (Bellman-Ford Algorithm) (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/distance-from-the-source-bellman-ford-algorithm/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Floyd-Warshall with reachability.

**Complexity.** Time O(V³), space O(V²) [Certain].

```python
class Solution:
    def bellmanFord(self, V: int, edges: List[List[int]], src: int) -> List[int]:
        INF = float("inf")
        d = [[INF] * V for _ in range(V)]
        for i in range(V):
            d[i][i] = 0
        for u, v, w in edges:
            d[u][v] = min(d[u][v], w)
        for k in range(V):
            for i in range(V):
                if d[i][k] == INF:
                    continue
                for j in range(V):
                    if d[i][k] + d[k][j] < d[i][j]:
                        d[i][j] = d[i][k] + d[k][j]
        if any(d[src][k] < INF and d[k][k] < 0 for k in range(V)):
            return [-1]
        return [x if x < INF else 10 ** 8 for x in d[src]]
```

## Approach 1: Bellman-Ford with early exit
**Idea.** V − 1 rounds, then a detection round. Taught on Day 39.

**Why it works.** A shortest path has at most V − 1 edges, so V − 1 rounds settle it; a further improvement is only possible along a reachable negative cycle [Certain].

**Complexity.** Time O(V · E), space O(V) [Certain].

```python
class Solution:
    def bellmanFord(self, V: int, edges: List[List[int]], src: int) -> List[int]:
        INF = 10 ** 8
        dist = [INF] * V
        dist[src] = 0
        for _ in range(V - 1):
            changed = False
            for u, v, w in edges:
                if dist[u] != INF and dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
            if not changed:
                break
        for u, v, w in edges:
            if dist[u] != INF and dist[u] + w < dist[v]:
                return [-1]
        return dist
```

## Approach 2: Queue-based relaxation (SPFA)
**Idea.** Only re-relax vertices whose distance just dropped. A Bellman-Ford variant from Day 39.

**Why it works.** A vertex's edges need relaxing only after its distance improves; if a shortest-path tree path ever reaches V edges, it contains a cycle, which must be negative [Certain].

**Complexity.** Time O(V · E) worst case, often much faster; space O(V + E) [Certain].

```python
from collections import deque

class Solution:
    def bellmanFord(self, V: int, edges: List[List[int]], src: int) -> List[int]:
        INF = 10 ** 8
        adj = [[] for _ in range(V)]
        for u, v, w in edges:
            adj[u].append((v, w))
        dist = [INF] * V
        dist[src] = 0
        plen = [0] * V
        inq = [False] * V
        q = deque([src])
        inq[src] = True
        while q:
            u = q.popleft()
            inq[u] = False
            for v, w in adj[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    plen[v] = plen[u] + 1
                    if plen[v] >= V:
                        return [-1]
                    if not inq[v]:
                        inq[v] = True
                        q.append(v)
        return dist
```

## Interview choice
Approach 1 [Likely].
