# 1334. Find the City With the Smallest Number of Neighbors at a Threshold Distance: solutions

[LeetCode 1334](https://leetcode.com/problems/find-the-city-with-the-smallest-number-of-neighbors-at-a-threshold-distance/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Bellman-Ford from every city.

**Complexity.** Time O(n^2 · E), space O(n) [Certain].

```python
class Solution:
    def findTheCity(self, n: int, edges: List[List[int]], distanceThreshold: int) -> int:
        INF = float("inf")
        best_city, best_count = -1, INF
        for s in range(n):
            d = [INF] * n
            d[s] = 0
            for _ in range(n - 1):
                for u, v, w in edges:
                    if d[u] + w < d[v]:
                        d[v] = d[u] + w
                    if d[v] + w < d[u]:
                        d[u] = d[v] + w
            cnt = sum(1 for t in range(n) if t != s and d[t] <= distanceThreshold)
            if cnt <= best_count:
                best_city, best_count = s, cnt
        return best_city
```

## Approach 1: Floyd-Warshall
**Idea.** All-pairs shortest paths, then count. Taught on Day 39.

**Why it works.** Induction on k: a shortest path from i to j using intermediates among 0..k either avoids k (already in d) or passes through k once, splitting into two paths using only 0..k − 1 [Certain].

**Complexity.** Time O(n^3), space O(n^2) [Certain].

```python
class Solution:
    def findTheCity(self, n: int, edges: List[List[int]], distanceThreshold: int) -> int:
        INF = float("inf")
        d = [[INF] * n for _ in range(n)]
        for i in range(n):
            d[i][i] = 0
        for u, v, w in edges:
            d[u][v] = d[v][u] = min(d[u][v], w)
        for k in range(n):
            dk = d[k]
            for i in range(n):
                dik = d[i][k]
                if dik == INF:
                    continue
                di = d[i]
                for j in range(n):
                    if dik + dk[j] < di[j]:
                        di[j] = dik + dk[j]
        best_city, best_count = -1, INF
        for i in range(n):
            cnt = sum(1 for j in range(n) if j != i and d[i][j] <= distanceThreshold)
            if cnt <= best_count:
                best_city, best_count = i, cnt
        return best_city
```

## Approach 2: Dijkstra from every city, pruned at the threshold
**Idea.** Run Dijkstra from each city, never pushing a distance above the threshold. Dijkstra is taught on Day 25.

**Why it works.** Dijkstra's settled distances are exact; distances above the threshold are irrelevant, and any path to a city within the threshold has all its prefixes within it, so pruning loses nothing [Certain].

**Complexity.** Time O(n · E log n), space O(n + E) [Certain].

```python
import heapq

class Solution:
    def findTheCity(self, n: int, edges: List[List[int]], distanceThreshold: int) -> int:
        adj = [[] for _ in range(n)]
        for u, v, w in edges:
            adj[u].append((v, w))
            adj[v].append((u, w))
        best_city, best_count = -1, float("inf")
        for s in range(n):
            dist = {s: 0}
            heap = [(0, s)]
            while heap:
                d, u = heapq.heappop(heap)
                if d > dist[u]:
                    continue
                for v, w in adj[u]:
                    nd = d + w
                    if nd <= distanceThreshold and nd < dist.get(v, float("inf")):
                        dist[v] = nd
                        heapq.heappush(heap, (nd, v))
            cnt = len(dist) - 1
            if cnt <= best_count:
                best_city, best_count = s, cnt
        return best_city
```

## Interview choice
Approach 1 [Likely]: n ≤ 100 makes the cubic method the simplest correct one.
