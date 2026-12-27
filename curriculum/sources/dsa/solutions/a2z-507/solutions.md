# Shortest path in DAG: solutions

[Shortest path in Directed Acyclic Graph (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/shortest-path-in-directed-acyclic-graph/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Bellman-Ford.

**Complexity.** Time O(V · E), space O(V) [Certain].

```python
class Solution:
    def shortestPath(self, V: int, E: int, edges: List[List[int]]) -> List[int]:
        INF = float("inf")
        dist = [INF] * V
        dist[0] = 0
        for _ in range(V - 1):
            changed = False
            for u, v, w in edges:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
            if not changed:
                break
        return [d if d != INF else -1 for d in dist]
```

## Approach 1: Relax in topological order
**Idea.** Kahn order, then one relaxation pass. Taught on Day 24.

**Why it works.** Every path into u uses only vertices earlier in topological order, all of which were final when their edges into u were relaxed, so dist[u] is final when u is processed [Certain].

**Complexity.** Time O(V + E), space O(V + E) [Certain].

```python
from collections import deque

class Solution:
    def shortestPath(self, V: int, E: int, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(V)]
        indeg = [0] * V
        for u, v, w in edges:
            adj[u].append((v, w))
            indeg[v] += 1
        q = deque(u for u in range(V) if indeg[u] == 0)
        order = []
        while q:
            u = q.popleft()
            order.append(u)
            for v, _ in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        INF = float("inf")
        dist = [INF] * V
        dist[0] = 0
        for u in order:
            if dist[u] == INF:
                continue
            for v, w in adj[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
        return [d if d != INF else -1 for d in dist]
```

## Interview choice
Approach 1 [Likely].
