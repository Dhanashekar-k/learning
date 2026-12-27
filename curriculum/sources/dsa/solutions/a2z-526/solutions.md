# Print Shortest Path: solutions

[Print Shortest Path (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/shortest-path-in-undirected-graph-having-unit-distance/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

Any shortest path is accepted; the checker validates the weight and every step.

## Brute force
**Idea.** DFS over simple paths.

**Complexity.** Time exponential, space O(n) [Certain].

```python
class Solution:
    def shortestPath(self, n: int, edges: List[List[int]]) -> List[int]:
        w = {}
        for a, b, c in edges:
            for x, y in ((a, b), (b, a)):
                w[(x, y)] = min(w.get((x, y), c), c)
        best = [None]
        path = [1]

        def go(u, cost):
            if u == n:
                if best[0] is None or cost < best[0][0]:
                    best[0] = (cost, path[:])
                return
            for v in range(1, n + 1):
                if v not in path and (u, v) in w:
                    path.append(v)
                    go(v, cost + w[(u, v)])
                    path.pop()

        go(1, 0)
        return [-1] if best[0] is None else [best[0][0]] + best[0][1]
```

## Approach 1: Dijkstra with parent pointers
**Idea.** Record the predecessor on every improvement. Taught on Day 25.

**Why it works.** The final improvement of dist[v] came from a settled u with dist[u] + w(u, v) = dist[v]; by induction the par chain from u is a shortest path to u, so the chain from v is a shortest path to v [Certain].

**Complexity.** Time O((n + m) log n), space O(n + m) [Certain].

```python
import heapq

class Solution:
    def shortestPath(self, n: int, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(n + 1)]
        for a, b, c in edges:
            adj[a].append((b, c))
            adj[b].append((a, c))
        INF = float("inf")
        dist = [INF] * (n + 1)
        par = [0] * (n + 1)
        dist[1] = 0
        heap = [(0, 1)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, c in adj[u]:
                if d + c < dist[v]:
                    dist[v] = d + c
                    par[v] = u
                    heapq.heappush(heap, (dist[v], v))
        if dist[n] == INF:
            return [-1]
        path = [n]
        while path[-1] != 1:
            path.append(par[path[-1]])
        return [dist[n]] + path[::-1]
```

## Interview choice
Approach 1 [Likely].
