# 743. Network Delay Time: solutions

[LeetCode 743](https://leetcode.com/problems/network-delay-time/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Bellman-Ford: relax all edges n − 1 times.

**Complexity.** Time O(V·E), space O(V) [Certain].

```python
class Solution:
    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:
        INF = float("inf")
        dist = [INF] * (n + 1)
        dist[k] = 0
        for _ in range(n - 1):
            for u, v, w in times:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
        best = max(dist[1:])
        return best if best < INF else -1
```

## Approach 1: Dijkstra with a heap
**Idea.** Settle nodes in order of distance. Taught on Day 25.

**Why it works.** With non-negative weights, when the smallest tentative distance is popped, no other path can be shorter (any other path passes through a node with a distance at least as large). So each node's first pop is final [Certain].

**Complexity.** Time O(E log V), space O(V + E) [Certain].

```python
import heapq

class Solution:
    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:
        adj = [[] for _ in range(n + 1)]
        for u, v, w in times:
            adj[u].append((v, w))
        dist = {}
        heap = [(0, k)]
        while heap:
            d, u = heapq.heappop(heap)
            if u in dist:
                continue
            dist[u] = d
            for v, w in adj[u]:
                if v not in dist:
                    heapq.heappush(heap, (d + w, v))
        return max(dist.values()) if len(dist) == n else -1
```

## Approach 2: Dijkstra with an array (dense graphs)
**Idea.** Without a heap: n times, pick the unsettled node with the smallest distance by a linear scan, settle it, relax its edges.

**Why it works.** Same greedy argument [Certain].

**Complexity.** Time O(V^2 + E), space O(V + E) [Certain]. Better than the heap when E is close to V^2.

```python
class Solution:
    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:
        INF = float("inf")
        adj = [[] for _ in range(n + 1)]
        for u, v, w in times:
            adj[u].append((v, w))
        dist = [INF] * (n + 1)
        dist[k] = 0
        done = [False] * (n + 1)
        for _ in range(n):
            u = min((x for x in range(1, n + 1) if not done[x]), key=lambda x: dist[x])
            if dist[u] == INF:
                return -1
            done[u] = True
            for v, w in adj[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
        return max(dist[1:])
```

## Interview choice
Approach 1 [Likely]; mention why weights must be non-negative and that Bellman-Ford is the fallback otherwise.
