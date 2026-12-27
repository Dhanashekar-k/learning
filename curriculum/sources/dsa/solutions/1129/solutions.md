# 1129. Shortest Path with Alternating Colors: solutions

[LeetCode 1129](https://leetcode.com/problems/shortest-path-with-alternating-colors/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Explore every alternating walk up to length 2n with DFS.

**Complexity.** Time exponential in the worst case, space O(n) [Certain].

```python
class Solution:
    def shortestAlternatingPaths(self, n: int, redEdges: List[List[int]], blueEdges: List[List[int]]) -> List[int]:
        adj = [[[] for _ in range(n)] for _ in range(2)]
        for a, b in redEdges:
            adj[0][a].append(b)
        for a, b in blueEdges:
            adj[1][a].append(b)
        best = [float("inf")] * n
        best[0] = 0
        seen_at = {}                          # (node, last colour) -> shortest depth explored so far

        def dfs(u, last, d):
            if d >= 2 * n or seen_at.get((u, last), float("inf")) <= d:
                return
            seen_at[(u, last)] = d
            best[u] = min(best[u], d)
            for c in (0, 1):
                if c != last:
                    for v in adj[c][u]:
                        dfs(v, c, d + 1)

        dfs(0, -1, 0)
        return [x if x < float("inf") else -1 for x in best]
```

## Approach 1: BFS over (node, last colour)
**Idea.** Two copies of each node, one per arriving colour. BFS is taught on Day 23.

**Why it works.** An alternating walk is a path in the state graph whose edges go from (u, c) to (v, c') with c' ≠ c along an edge of colour c'. BFS on this unweighted graph gives shortest distances to each state, and the shortest alternating path to x ends in one of its two states [Certain].

**Complexity.** Time O(n + E), space O(n + E) [Certain].

```python
from collections import deque

class Solution:
    def shortestAlternatingPaths(self, n: int, redEdges: List[List[int]], blueEdges: List[List[int]]) -> List[int]:
        adj = [[[] for _ in range(n)] for _ in range(2)]
        for a, b in redEdges:
            adj[0][a].append(b)
        for a, b in blueEdges:
            adj[1][a].append(b)
        dist = [[-1] * n for _ in range(2)]        # dist[c][u]: arrived at u by an edge of colour c
        dist[0][0] = dist[1][0] = 0
        q = deque([(0, 0), (0, 1)])
        while q:
            u, c = q.popleft()
            nc = 1 - c
            for v in adj[nc][u]:
                if dist[nc][v] < 0:
                    dist[nc][v] = dist[c][u] + 1
                    q.append((v, nc))
        out = []
        for u in range(n):
            a, b = dist[0][u], dist[1][u]
            out.append(min(x for x in (a, b) if x >= 0) if max(a, b) >= 0 else -1)
        return out
```

## Interview choice
Approach 1 [Likely].
