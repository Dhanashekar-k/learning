# Dijkstra's algorithm: solutions

[Implementing Dijkstra (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/implementing-dijkstra-set-1-adjacency-matrix/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Bellman-Ford.

**Complexity.** Time O(V · E), space O(V) [Certain].

```python
class Solution:
    def dijkstra(self, V: int, edges: List[List[int]], src: int) -> List[int]:
        INF = float("inf")
        dist = [INF] * V
        dist[src] = 0
        for _ in range(V - 1):
            changed = False
            for u, v, w in edges:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
                if dist[v] + w < dist[u]:
                    dist[u] = dist[v] + w
                    changed = True
            if not changed:
                break
        return [d if d != INF else -1 for d in dist]
```

## Approach 1: Binary-heap Dijkstra with lazy deletion
**Idea.** Pop the closest vertex, relax its edges, push improvements. Taught on Day 25.

**Why it works.** Non-negative weights mean the popped minimum cannot be improved through any unsettled vertex, so each vertex is settled once with its true distance; stale entries are skipped [Certain].

**Complexity.** Time O((V + E) log V), space O(V + E) [Certain].

```python
import heapq

class Solution:
    def dijkstra(self, V: int, edges: List[List[int]], src: int) -> List[int]:
        adj = [[] for _ in range(V)]
        for u, v, w in edges:
            adj[u].append((v, w))
            adj[v].append((u, w))
        INF = float("inf")
        dist = [INF] * V
        dist[src] = 0
        heap = [(0, src)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, w in adj[u]:
                if d + w < dist[v]:
                    dist[v] = d + w
                    heapq.heappush(heap, (dist[v], v))
        return [d if d != INF else -1 for d in dist]
```

## Approach 2: Array Dijkstra for dense graphs
**Idea.** Scan for the closest unsettled vertex instead of using a heap. Taught on Day 25.

**Why it works.** Same settling argument; the linear scan finds the minimum in O(V), which beats a heap when E is close to V² [Certain].

**Complexity.** Time O(V² + E), space O(V + E) [Certain].

```python
class Solution:
    def dijkstra(self, V: int, edges: List[List[int]], src: int) -> List[int]:
        adj = [[] for _ in range(V)]
        for u, v, w in edges:
            adj[u].append((v, w))
            adj[v].append((u, w))
        INF = float("inf")
        dist = [INF] * V
        dist[src] = 0
        done = [False] * V
        for _ in range(V):
            u, best = -1, INF
            for x in range(V):
                if not done[x] and dist[x] < best:
                    u, best = x, dist[x]
            if u < 0:
                break
            done[u] = True
            for v, w in adj[u]:
                if best + w < dist[v]:
                    dist[v] = best + w
        return [d if d != INF else -1 for d in dist]
```

## Interview choice
Approach 1 [Likely]; name Approach 2 when the graph is dense.
