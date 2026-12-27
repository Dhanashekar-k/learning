# 2203. Minimum Weighted Subgraph With the Required Paths: solutions

[LeetCode 2203](https://leetcode.com/problems/minimum-weighted-subgraph-with-the-required-paths/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Floyd-Warshall and a meeting vertex.

**Complexity.** Time O(n³), space O(n²) [Certain].

```python
class Solution:
    def minimumWeight(self, n: int, edges: List[List[int]], src1: int, src2: int, dest: int) -> int:
        INF = float("inf")
        d = [[INF] * n for _ in range(n)]
        for i in range(n):
            d[i][i] = 0
        for a, b, w in edges:
            d[a][b] = min(d[a][b], w)
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if d[i][k] + d[k][j] < d[i][j]:
                        d[i][j] = d[i][k] + d[k][j]
        best = min(d[src1][v] + d[src2][v] + d[v][dest] for v in range(n))
        return -1 if best == INF else best
```

## Approach 1: Three Dijkstras and a meeting vertex
**Idea.** Two forward runs and one on the reversed graph. Taught on Day 39.

**Why it works.** Any feasible subgraph contains paths src1 → dest and src2 → dest that share a common suffix from some v; replacing each part by a shortest path cannot cost more [Certain].

**Complexity.** Time O(E log V), space O(V + E) [Certain].

```python
import heapq

class Solution:
    def minimumWeight(self, n: int, edges: List[List[int]], src1: int, src2: int, dest: int) -> int:
        fwd = [[] for _ in range(n)]
        rev = [[] for _ in range(n)]
        for a, b, w in edges:
            fwd[a].append((b, w))
            rev[b].append((a, w))
        INF = float("inf")

        def dijkstra(adj, s):
            dist = [INF] * n
            dist[s] = 0
            heap = [(0, s)]
            while heap:
                d, u = heapq.heappop(heap)
                if d > dist[u]:
                    continue
                for v, w in adj[u]:
                    if d + w < dist[v]:
                        dist[v] = d + w
                        heapq.heappush(heap, (dist[v], v))
            return dist

        d1, d2, d3 = dijkstra(fwd, src1), dijkstra(fwd, src2), dijkstra(rev, dest)
        best = min(a + b + c for a, b, c in zip(d1, d2, d3))
        return -1 if best == INF else best
```

## Interview choice
Approach 1 [Likely].
