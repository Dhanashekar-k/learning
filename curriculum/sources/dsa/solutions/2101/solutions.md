# 2101. Detonate the Maximum Bombs: solutions

[LeetCode 2101](https://leetcode.com/problems/detonate-the-maximum-bombs/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Transitive closure of the reach relation; the largest row.

**Complexity.** Time O(n^3), space O(n^2) [Certain].

```python
class Solution:
    def maximumDetonation(self, bombs: List[List[int]]) -> int:
        n = len(bombs)
        reach = [[(xi - xj) ** 2 + (yi - yj) ** 2 <= ri * ri for xj, yj, _ in bombs] for xi, yi, ri in bombs]
        for k in range(n):
            for i in range(n):
                if reach[i][k]:
                    for j in range(n):
                        if reach[k][j]:
                            reach[i][j] = True
        return max(sum(row) for row in reach)
```

## Approach 1: Directed graph plus BFS from every bomb
**Idea.** Build edges with integer distances; count reachable bombs from each start. Graph traversal is taught on Day 24.

**Why it works.** Detonations follow directed edges, so the bombs set off by i are exactly those reachable from i [Certain].

**Complexity.** Time O(n^2 + n·(n + E)) = O(n^3) worst case, space O(n^2) [Certain].

```python
from collections import deque

class Solution:
    def maximumDetonation(self, bombs: List[List[int]]) -> int:
        n = len(bombs)
        adj = [[] for _ in range(n)]
        for i, (xi, yi, ri) in enumerate(bombs):
            for j, (xj, yj, _) in enumerate(bombs):
                if i != j and (xi - xj) ** 2 + (yi - yj) ** 2 <= ri * ri:
                    adj[i].append(j)
        best = 0
        for s in range(n):
            seen = [False] * n
            seen[s] = True
            q, count = deque([s]), 1
            while q:
                u = q.popleft()
                for v in adj[u]:
                    if not seen[v]:
                        seen[v] = True
                        count += 1
                        q.append(v)
            best = max(best, count)
        return best
```

## Interview choice
Approach 1 [Likely]; point out the directed edges and the integer arithmetic before coding.
