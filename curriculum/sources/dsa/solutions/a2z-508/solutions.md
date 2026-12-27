# Shortest path in undirected graph with unit weights: solutions

[Shortest path in undirected graph with unit weights (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/shortest-path-in-undirected-graph-with-unit-weights?category=hard-problems&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Bellman-Ford relaxation.

**Complexity.** Time O(n · m), space O(n) [Certain].

```python
class Solution:
    def shortestPath(self, n: int, edges: List[List[int]], src: int) -> List[int]:
        INF = float("inf")
        dist = [INF] * n
        dist[src] = 0
        for _ in range(n - 1):
            changed = False
            for u, v in edges:
                if dist[u] + 1 < dist[v]:
                    dist[v] = dist[u] + 1
                    changed = True
                if dist[v] + 1 < dist[u]:
                    dist[u] = dist[v] + 1
                    changed = True
            if not changed:
                break
        return [d if d != INF else -1 for d in dist]
```

## Approach 1: BFS
**Idea.** Unit weights make BFS a shortest-path algorithm. Taught on Day 23.

**Why it works.** By induction on distance, all vertices at distance d are dequeued before any at distance d + 1, so each vertex's first discovery comes along a shortest path [Certain].

**Complexity.** Time O(n + m), space O(n + m) [Certain].

```python
from collections import deque

class Solution:
    def shortestPath(self, n: int, edges: List[List[int]], src: int) -> List[int]:
        adj = [[] for _ in range(n)]
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)
        dist = [-1] * n
        dist[src] = 0
        q = deque([src])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if dist[v] < 0:
                    dist[v] = dist[u] + 1
                    q.append(v)
        return dist
```

## Interview choice
Approach 1 [Likely].
