# 847. Shortest Path Visiting All Nodes: solutions

[LeetCode 847](https://leetcode.com/problems/shortest-path-visiting-all-nodes/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** All-pairs distances, then every visiting order.

**Complexity.** Time O(n! · n), space O(n^2) [Certain].

```python
from collections import deque
from itertools import permutations

class Solution:
    def shortestPathLength(self, graph: List[List[int]]) -> int:
        n = len(graph)
        dist = []
        for s in range(n):
            d = [-1] * n
            d[s] = 0
            q = deque([s])
            while q:
                u = q.popleft()
                for v in graph[u]:
                    if d[v] < 0:
                        d[v] = d[u] + 1
                        q.append(v)
            dist.append(d)
        return min(sum(dist[a][b] for a, b in zip(order, order[1:])) for order in permutations(range(n)))
```

## Approach 1: BFS over (node, visited mask)
**Idea.** Multi-source BFS on states. BFS is taught on Day 23, bitmask states on Day 43.

**Why it works.** A walk corresponds to a path in the state graph; every move costs 1, so BFS from all starting states reaches each state at its minimum walk length, and the first full-mask state is the shortest covering walk [Certain].

**Complexity.** Time O(n^2 · 2^n) (each state scans its neighbours), space O(n · 2^n) [Certain].

```python
from collections import deque

class Solution:
    def shortestPathLength(self, graph: List[List[int]]) -> int:
        n = len(graph)
        if n == 1:
            return 0
        full = (1 << n) - 1
        seen = [[False] * (1 << n) for _ in range(n)]
        q = deque()
        for i in range(n):
            seen[i][1 << i] = True
            q.append((i, 1 << i, 0))
        while q:
            u, mask, d = q.popleft()
            for v in graph[u]:
                nm = mask | (1 << v)
                if nm == full:
                    return d + 1
                if not seen[v][nm]:
                    seen[v][nm] = True
                    q.append((v, nm, d + 1))
        return 0
```

## Approach 2: Distances plus DP over subsets (path TSP)
**Idea.** dp[mask][v] = shortest walk visiting exactly the nodes in mask (at least) ending at v, using all-pairs distances; the answer is the min over v of dp[full][v]. Bitmask DP is taught on Day 43.

**Why it works.** A shortest covering walk visits nodes for the first time in some order; between consecutive first visits it takes a shortest path, so the walk length is a sum of pairwise distances along an order, which the subset DP minimises [Certain].

**Complexity.** Time O(n^2 · 2^n), space O(n · 2^n) [Certain].

```python
from collections import deque

class Solution:
    def shortestPathLength(self, graph: List[List[int]]) -> int:
        n = len(graph)
        dist = []
        for s in range(n):
            d = [-1] * n
            d[s] = 0
            q = deque([s])
            while q:
                u = q.popleft()
                for v in graph[u]:
                    if d[v] < 0:
                        d[v] = d[u] + 1
                        q.append(v)
            dist.append(d)
        INF = float("inf")
        dp = [[INF] * n for _ in range(1 << n)]
        for v in range(n):
            dp[1 << v][v] = 0
        for mask in range(1 << n):
            row = dp[mask]
            for v in range(n):
                if row[v] == INF:
                    continue
                for w in range(n):
                    if not mask >> w & 1:
                        nm = mask | (1 << w)
                        if row[v] + dist[v][w] < dp[nm][w]:
                            dp[nm][w] = row[v] + dist[v][w]
        return min(dp[(1 << n) - 1])
```

## Interview choice
Approach 1 [Likely]; name the state (node, mask) first.
