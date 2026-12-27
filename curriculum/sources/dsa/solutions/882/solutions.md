# 882. Reachable Nodes In Subdivided Graph: solutions

[LeetCode 882](https://leetcode.com/problems/reachable-nodes-in-subdivided-graph/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Materialise and BFS.

**Complexity.** Time O(V + Σ cnt), space the same [Certain].

```python
from collections import deque

class Solution:
    def reachableNodes(self, edges: List[List[int]], maxMoves: int, n: int) -> int:
        adj = {i: [] for i in range(n)}
        nxt = n
        for u, v, c in edges:
            prev = u
            for _ in range(c):
                adj[nxt] = []
                adj[prev].append(nxt)
                adj[nxt].append(prev)
                prev = nxt
                nxt += 1
            adj[prev].append(v)
            adj[v].append(prev)
        dist = {0: 0}
        q = deque([0])
        while q:
            x = q.popleft()
            if dist[x] == maxMoves:
                continue
            for y in adj[x]:
                if y not in dist:
                    dist[y] = dist[x] + 1
                    q.append(y)
        return len(dist)
```

## Approach 1: Dijkstra on the original graph
**Idea.** Weights cnt + 1; count stretches per edge. Dijkstra is Day 25.

**Why it works.** A new node on edge (u, v) at position k from u is reached iff d[u] + k ≤ M or d[v] + (cnt + 1 − k) ≤ M, which are a prefix and a suffix of the edge; their union has size min(cnt, reach_u + reach_v) [Certain].

**Complexity.** Time O(E log V), space O(V + E) [Certain].

```python
import heapq

class Solution:
    def reachableNodes(self, edges: List[List[int]], maxMoves: int, n: int) -> int:
        adj = [[] for _ in range(n)]
        for u, v, c in edges:
            adj[u].append((v, c + 1))
            adj[v].append((u, c + 1))
        INF = float("inf")
        d = [INF] * n
        d[0] = 0
        heap = [(0, 0)]
        while heap:
            du, u = heapq.heappop(heap)
            if du > d[u]:
                continue
            for v, w in adj[u]:
                if du + w < d[v]:
                    d[v] = du + w
                    heapq.heappush(heap, (d[v], v))
        total = sum(1 for x in d if x <= maxMoves)
        for u, v, c in edges:
            a = max(0, maxMoves - d[u]) if d[u] != INF else 0
            b = max(0, maxMoves - d[v]) if d[v] != INF else 0
            total += min(c, a + b)
        return total
```

## Interview choice
Approach 1 [Likely].
